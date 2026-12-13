package com.chaoxi.autotrans;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.content.pm.ServiceInfo;
import android.graphics.Bitmap;
import android.graphics.Color;
import android.graphics.PixelFormat;
import android.graphics.Rect;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.hardware.display.DisplayManager;
import android.hardware.display.VirtualDisplay;
import android.media.Image;
import android.media.ImageReader;
import android.media.projection.MediaProjection;
import android.media.projection.MediaProjectionManager;
import android.os.Build;
import android.os.Handler;
import android.os.HandlerThread;
import android.os.IBinder;
import android.os.Looper;
import android.os.SystemClock;
import android.util.DisplayMetrics;
import android.util.LruCache;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.view.WindowManager;
import android.widget.TextView;
import android.widget.Toast;

import com.google.android.gms.tasks.Tasks;
import com.google.mlkit.nl.translate.TranslateLanguage;
import com.google.mlkit.nl.translate.Translation;
import com.google.mlkit.nl.translate.Translator;
import com.google.mlkit.nl.translate.TranslatorOptions;
import com.google.mlkit.vision.common.InputImage;
import com.google.mlkit.vision.text.Text;
import com.google.mlkit.vision.text.TextRecognition;
import com.google.mlkit.vision.text.TextRecognizer;
import com.google.mlkit.vision.text.latin.TextRecognizerOptions;

import java.nio.ByteBuffer;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.TimeUnit;

/**
 * 背景服務：一直看螢幕 → 認英文 → 翻成繁體中文 → 蓋在原位。
 * 自己蓋上去的中文會擋住下面的英文，所以要重新看的時候先把中文藏起來一瞬間。
 */
public class TransService extends Service {
    static volatile boolean running;
    static volatile String lastError = "";
    static final String ACT_STOP = "com.chaoxi.autotrans.STOP";
    private static final String CH = "autotrans";

    private static final int TICK = 300;        // 多久看一次畫面有沒有變（毫秒）
    private static final int MIN_GAP = 800;     // 兩次認字至少隔多久
    private static final int GW = 48;           // 比對畫面用的格子寬

    private MediaProjection mp;
    private VirtualDisplay vd;
    private ImageReader reader;
    private HandlerThread ht;
    private Handler bg;
    private final Handler ui = new Handler(Looper.getMainLooper());
    private WindowManager wm;
    private OverlayView ov;
    private TextView bubble;
    private WindowManager.LayoutParams bubbleLp;
    private TextRecognizer rec;
    private Translator tr;
    private final LruCache<String, String> cache = new LruCache<>(600);

    private int sw, sh, dpi, cw, ch, gh;
    private float scale;
    private volatile boolean paused;
    private volatile boolean dirty = true;
    private boolean skipCmp;
    private volatile boolean pokeSeen;
    private long lastRun;
    private volatile long pokeAt;
    private int[] lastSig;
    private Bitmap lastBmp;
    private volatile List<Rect> maskRects = new ArrayList<>(); // 擷取圖座標
    private volatile int shown;

    @Override public IBinder onBind(Intent i) { return null; }

    @Override
    public int onStartCommand(Intent in, int flags, int startId) {
        if (in == null || ACT_STOP.equals(in.getAction())) { stopSelf(); return START_NOT_STICKY; }
        if (running) return START_NOT_STICKY;
        try {
            startFg();
            int code = in.getIntExtra("code", 0);
            Intent data = in.getParcelableExtra("data");
            MediaProjectionManager mgr = (MediaProjectionManager) getSystemService(Context.MEDIA_PROJECTION_SERVICE);
            mp = mgr.getMediaProjection(code, data);
            if (mp == null) throw new IllegalStateException("拿不到螢幕畫面的權限");
            mp.registerCallback(new MediaProjection.Callback() {
                @Override public void onStop() { ui.post(TransService.this::stopSelf); }
            }, ui);

            wm = (WindowManager) getSystemService(WINDOW_SERVICE);
            S2T.init(this);
            rec = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS);
            tr = Translation.getClient(new TranslatorOptions.Builder()
                    .setSourceLanguage(TranslateLanguage.ENGLISH)
                    .setTargetLanguage(TranslateLanguage.CHINESE).build());

            readScreen();
            reader = ImageReader.newInstance(cw, ch, PixelFormat.RGBA_8888, 2);
            vd = mp.createVirtualDisplay("autotrans", cw, ch, dpi,
                    DisplayManager.VIRTUAL_DISPLAY_FLAG_AUTO_MIRROR, reader.getSurface(), null, null);
            addOverlay();
            addBubble();

            ht = new HandlerThread("autotrans");
            ht.start();
            bg = new Handler(ht.getLooper());
            running = true;
            lastError = "";
            bg.postDelayed(this::tick, 600);
        } catch (Throwable e) {
            lastError = String.valueOf(e.getMessage());
            Toast.makeText(this, "開不起來：" + lastError, Toast.LENGTH_LONG).show();
            stopSelf();
        }
        return START_NOT_STICKY;
    }

    private void startFg() {
        NotificationManager nm = getSystemService(NotificationManager.class);
        nm.createNotificationChannel(new NotificationChannel(CH, "自動翻譯", NotificationManager.IMPORTANCE_LOW));
        PendingIntent open = PendingIntent.getActivity(this, 0, new Intent(this, MainActivity.class),
                PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
        PendingIntent stop = PendingIntent.getService(this, 1, new Intent(this, TransService.class).setAction(ACT_STOP),
                PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
        Notification n = new Notification.Builder(this, CH)
                .setSmallIcon(android.R.drawable.ic_menu_view)
                .setContentTitle("自動翻譯開著")
                .setContentText("畫面上的英文會自動變中文。點「停止」關掉。")
                .setContentIntent(open)
                .setOngoing(true)
                .addAction(new Notification.Action.Builder(null, "停止", stop).build())
                .build();
        if (Build.VERSION.SDK_INT >= 29) startForeground(7, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION);
        else startForeground(7, n);
    }

    @SuppressWarnings("deprecation")
    private boolean readScreen() {
        DisplayMetrics dm = new DisplayMetrics();
        wm.getDefaultDisplay().getRealMetrics(dm);
        if (dm.widthPixels == sw && dm.heightPixels == sh) return false;
        sw = dm.widthPixels;
        sh = dm.heightPixels;
        dpi = dm.densityDpi;
        scale = Math.min(1f, 1600f / Math.max(sw, sh));
        cw = Math.round(sw * scale) & ~1;
        ch = Math.round(sh * scale) & ~1;
        gh = Math.max(8, GW * ch / cw);
        return true;
    }

    private void addOverlay() {
        ov = new OverlayView(this);
        WindowManager.LayoutParams lp = new WindowManager.LayoutParams(
                WindowManager.LayoutParams.MATCH_PARENT, WindowManager.LayoutParams.MATCH_PARENT,
                WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
                WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE | WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE
                        | WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN | WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
                PixelFormat.TRANSLUCENT);
        lp.gravity = Gravity.TOP | Gravity.START;
        // Android 12 以後，蓋在別的 App 上面的東西太不透明的話，手指會點不穿。系統規定最多 0.8。
        if (Build.VERSION.SDK_INT >= 31) {
            android.hardware.input.InputManager im = getSystemService(android.hardware.input.InputManager.class);
            lp.alpha = Math.min(0.8f, im != null ? im.getMaximumObscuringOpacityForTouch() : 0.8f);
        } else lp.alpha = 0.8f;   // 舊版也用 8 成，這樣才看得出中文底下有沒有變
        if (Build.VERSION.SDK_INT >= 30)
            lp.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS;
        else if (Build.VERSION.SDK_INT >= 28)
            lp.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
        wm.addView(ov, lp);
    }

    /** 浮動小球：點一下暫停／繼續，可以拖，長按關掉。也用來知道「手指有碰螢幕」。 */
    private void addBubble() {
        float dp = getResources().getDisplayMetrics().density;
        bubble = new TextView(this);
        bubble.setText("中");
        bubble.setTextColor(Color.WHITE);
        bubble.setTextSize(15);
        bubble.setTypeface(Typeface.DEFAULT_BOLD);
        bubble.setGravity(Gravity.CENTER);
        paintBubble();
        int size = (int) (38 * dp);
        bubbleLp = new WindowManager.LayoutParams(size, size,
                WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
                WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE | WindowManager.LayoutParams.FLAG_WATCH_OUTSIDE_TOUCH
                        | WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
                PixelFormat.TRANSLUCENT);
        bubbleLp.gravity = Gravity.TOP | Gravity.START;
        bubbleLp.x = (int) (6 * dp);
        bubbleLp.y = (int) (Math.min(sw, sh) * 0.3f);
        bubble.setOnTouchListener(new View.OnTouchListener() {
            float dx, dy; int ox, oy; long t0; boolean moved;
            @Override public boolean onTouch(View v, MotionEvent e) {
                switch (e.getActionMasked()) {
                    case MotionEvent.ACTION_OUTSIDE:
                        pokeAt = SystemClock.uptimeMillis();   // 手指碰了別的地方，畫面可能要變了
                        pokeSeen = true;
                        return false;
                    case MotionEvent.ACTION_DOWN:
                        dx = e.getRawX(); dy = e.getRawY(); ox = bubbleLp.x; oy = bubbleLp.y;
                        t0 = SystemClock.uptimeMillis(); moved = false;
                        return true;
                    case MotionEvent.ACTION_MOVE:
                        if (Math.abs(e.getRawX() - dx) > 12 || Math.abs(e.getRawY() - dy) > 12) moved = true;
                        if (moved) {
                            bubbleLp.x = ox + (int) (e.getRawX() - dx);
                            bubbleLp.y = oy + (int) (e.getRawY() - dy);
                            try { wm.updateViewLayout(bubble, bubbleLp); } catch (Exception ignored) { }
                        }
                        return true;
                    case MotionEvent.ACTION_UP:
                        if (moved) return true;
                        if (SystemClock.uptimeMillis() - t0 > 700) {
                            Toast.makeText(TransService.this, "自動翻譯關掉了", Toast.LENGTH_SHORT).show();
                            stopSelf();
                        } else togglePause();
                        return true;
                }
                return false;
            }
        });
        wm.addView(bubble, bubbleLp);
    }

    private void paintBubble() {
        GradientDrawable g = new GradientDrawable();
        g.setShape(GradientDrawable.OVAL);
        g.setColor(paused ? 0xB0707070 : 0xD00E8F7E);
        g.setStroke(3, 0xCCFFFFFF);
        bubble.setBackground(g);
        bubble.setText(paused ? "停" : "中");
    }

    private void togglePause() {
        paused = !paused;
        paintBubble();
        if (bg != null) bg.post(this::clearAll);
        Toast.makeText(this, paused ? "先不翻（再點一下繼續）" : "繼續自動翻譯", Toast.LENGTH_SHORT).show();
    }

    // ───────── 背景迴圈 ─────────
    // 做法：蓋上去的中文是 8 成不透明，所以從擷取到的畫面還是看得出「下面有沒有變」。
    // 每一塊中文各自盯著自己下面：下面變了才把那一塊拿掉重翻，其他塊不動。整個過程不用把中文藏起來，所以不會閃。

    private static class Kept {
        Rect cr;                 // 擷取圖座標
        OverlayView.Box box;
        int[] base;              // 剛蓋上去時，這一塊在擷取圖裡的樣子
        long born;
        int sticky;              // 同一句被拿掉又翻回來幾次（越多次越不容易被拿掉）
    }

    private static class Gone { String src; Rect cr; int sticky; long at; }

    private final List<Kept> cur = new ArrayList<>();
    private final List<Gone> gone = new ArrayList<>();
    private boolean needFresh;
    private long removedAt;

    private void tick() {
        if (!running) return;
        try {
            if (!paused) step();
        } catch (Throwable e) {
            lastError = String.valueOf(e);
        }
        if (running) bg.postDelayed(this::tick, TICK);
    }

    private void clearAll() {
        cur.clear();
        gone.clear();
        publish();
        lastSig = null;
        dirty = true;
    }

    private void publish() {
        List<Rect> m = new ArrayList<>();
        List<OverlayView.Box> bs = new ArrayList<>();
        for (Kept k : cur) { m.add(k.cr); bs.add(k.box); }
        maskRects = m;
        shown = bs.size();
        ui.post(() -> ov.setBoxes(bs));
    }

    private void step() {
        if (readScreen()) {            // 手機轉向了
            rebuildDisplay();
            return;
        }
        long now = SystemClock.uptimeMillis();
        Bitmap b = grab();
        boolean fresh = b != null;
        if (fresh) { setLast(b); needFresh = false; }
        else b = lastBmp;
        if (b == null) return;

        // 1. 每一塊中文看自己下面有沒有變
        boolean removed = false;
        for (int i = cur.size() - 1; i >= 0; i--) {
            Kept k = cur.get(i);
            if (now - k.born < 450) continue;          // 等我們畫的中文真的出現在擷取圖裡
            if (k.base == null) { k.base = boxSig(b, k.cr); continue; }
            if (!fresh) continue;
            if (boxDiffers(boxSig(b, k.cr), k.base, k.sticky)) {
                Gone g = new Gone();
                g.src = k.box.src; g.cr = k.cr; g.sticky = k.sticky; g.at = now;
                gone.add(g);
                cur.remove(i);
                removed = true;
            }
        }
        if (removed) {
            publish();
            removedAt = now;
            needFresh = true;          // 要等一張「中文已經拿掉」的新畫面才能重新認字
            dirty = true;
            lastSig = null;
            skipCmp = true;
            return;
        }

        // 2. 中文以外的地方有沒有變（有沒有新的字跑出來）
        if (fresh) {
            int[] sig = signature(b);
            if (lastSig == null) { if (!skipCmp) dirty = true; }
            else if (differs(sig, lastSig)) dirty = true;
            skipCmp = false;
            lastSig = sig;
        }
        if (pokeAt != 0 && now - pokeAt > 350) { pokeAt = 0; dirty = true; }
        if (!dirty || needFresh || now - lastRun < MIN_GAP || now - removedAt < 250) return;
        dirty = false;
        lastRun = now;
        process(b, now);
    }

    /** 一塊中文底下的樣子：切成 16×6 格記亮度。 */
    private static int[] boxSig(Bitmap bmp, Rect r) {
        final int NX = 16, NY = 6;
        int W = bmp.getWidth(), H = bmp.getHeight();
        int[] s = new int[NX * NY];
        float cw = r.width() / (float) NX, chh = r.height() / (float) NY;
        for (int y = 0; y < NY; y++) for (int x = 0; x < NX; x++) {
            int sum = 0;
            for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) {
                int px = clamp((int) (r.left + (x + 0.25f + 0.5f * i) * cw), 0, W - 1);
                int py = clamp((int) (r.top + (y + 0.25f + 0.5f * j) * chh), 0, H - 1);
                int c = bmp.getPixel(px, py);
                sum += Color.red(c) * 3 + Color.green(c) * 6 + Color.blue(c);
            }
            s[y * NX + x] = sum / 40;
        }
        return s;
    }

    private static boolean boxDiffers(int[] a, int[] b, int sticky) {
        int n = 0;
        for (int i = 0; i < a.length; i++) if (Math.abs(a[i] - b[i]) > 5) n++;
        float need = Math.min(0.45f, 0.15f + 0.1f * sticky);
        return n > a.length * need;
    }

    private void setLast(Bitmap b) {
        if (lastBmp != null && lastBmp != b) lastBmp.recycle();
        lastBmp = b;
    }

    private void rebuildDisplay() {
        ImageReader old = reader;
        reader = ImageReader.newInstance(cw, ch, PixelFormat.RGBA_8888, 2);
        try {
            vd.resize(cw, ch, dpi);
            vd.setSurface(reader.getSurface());
        } catch (Throwable e) {
            lastError = String.valueOf(e);
        }
        if (old != null) old.close();
        setLast(null);
        needFresh = true;
        clearAll();
    }

    private Bitmap grab() {
        Image img = null;
        try {
            img = reader.acquireLatestImage();
            if (img == null) return null;
            Image.Plane p = img.getPlanes()[0];
            ByteBuffer buf = p.getBuffer();
            int rowPx = p.getRowStride() / p.getPixelStride();
            Bitmap full = Bitmap.createBitmap(rowPx, img.getHeight(), Bitmap.Config.ARGB_8888);
            full.copyPixelsFromBuffer(buf);
            if (rowPx == img.getWidth()) return full;
            Bitmap crop = Bitmap.createBitmap(full, 0, 0, img.getWidth(), img.getHeight());
            full.recycle();
            return crop;
        } catch (Throwable e) {
            return null;
        } finally {
            if (img != null) img.close();
        }
    }

    /** 把畫面縮成小格子記亮度；被我們的中文蓋住的格子記 -1（不比）。 */
    private int[] signature(Bitmap b) {
        Bitmap s = Bitmap.createScaledBitmap(b, GW, gh, true);
        int[] px = new int[GW * gh];
        s.getPixels(px, 0, GW, 0, 0, GW, gh);
        s.recycle();
        float fx = (float) GW / b.getWidth(), fy = (float) gh / b.getHeight();
        for (int i = 0; i < px.length; i++) {
            int c = px[i];
            px[i] = (Color.red(c) * 3 + Color.green(c) * 6 + Color.blue(c)) / 10;
        }
        for (Rect r : maskRects) {
            int x0 = Math.max(0, (int) (r.left * fx) - 1), x1 = Math.min(GW - 1, (int) (r.right * fx) + 1);
            int y0 = Math.max(0, (int) (r.top * fy) - 1), y1 = Math.min(gh - 1, (int) (r.bottom * fy) + 1);
            for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) px[y * GW + x] = -1;
        }
        return px;
    }

    private boolean differs(int[] a, int[] b) {
        if (a.length != b.length) return true;
        int n = 0;
        for (int i = 0; i < a.length; i++) {
            if (a[i] < 0 || b[i] < 0) continue;
            if (Math.abs(a[i] - b[i]) > 20 && ++n >= 3) return true;
        }
        return false;
    }

    // ───────── 認字＋翻譯 ─────────

    private static boolean overlaps(Rect a, Rect b) {
        Rect i = new Rect();
        if (!i.setIntersect(a, b)) return false;
        long ia = (long) i.width() * i.height();
        long aa = Math.max(1, (long) a.width() * a.height()), ba = Math.max(1, (long) b.width() * b.height());
        return ia * 5 > aa || ia * 5 > ba;
    }

    /** 只加「還沒蓋中文的地方」新認到的字；已經蓋著的不動。 */
    private void process(Bitmap bmp, long now) {
        Text text;
        try {
            text = Tasks.await(rec.process(InputImage.fromBitmap(bmp, 0)), 4, TimeUnit.SECONDS);
        } catch (Throwable e) {
            lastError = "認字失敗：" + e.getMessage();
            return;
        }
        for (int i = gone.size() - 1; i >= 0; i--) if (now - gone.get(i).at > 6000) gone.remove(i);
        boolean added = false;
        int n = 0;
        for (Text.TextBlock blk : text.getTextBlocks()) {
            Rect r = blk.getBoundingBox();
            if (r == null || r.width() < 8 || r.height() < 8) continue;
            boolean covered = false;
            for (Kept k : cur) if (overlaps(r, k.cr)) { covered = true; break; }
            if (covered) continue;
            String src = blk.getText().replace('\n', ' ').trim();
            if (!worth(src)) continue;
            if (++n > 40 || cur.size() >= 60) break;
            String zh = cache.get(src);
            if (zh == null) {
                try {
                    zh = S2T.conv(Tasks.await(tr.translate(src), 3, TimeUnit.SECONDS));
                } catch (Throwable e) {
                    lastError = "翻譯失敗：" + e.getMessage();
                    continue;
                }
                if (zh == null) continue;
                cache.put(src, zh);
            }
            if (zh.isEmpty() || zh.equalsIgnoreCase(src)) continue;
            Kept k = new Kept();
            k.cr = new Rect(r);
            k.box = new OverlayView.Box();
            k.box.src = src;
            k.box.text = zh;
            k.box.r = new RectF(r.left / scale, r.top / scale, r.right / scale, r.bottom / scale);
            pickColors(bmp, r, k.box);
            for (Gone g : gone) if (g.src.equals(src) && overlaps(g.cr, r)) k.sticky = Math.max(k.sticky, g.sticky + 1);
            cur.add(k);
            added = true;
        }
        if (!added) return;
        long t = SystemClock.uptimeMillis();
        for (Kept k : cur) if (k.born == 0) k.born = t;
        publish();
        lastSig = null;                     // 遮住的格子變了，下次重新記（不算畫面有變）
        skipCmp = true;
    }

    /** 值不值得翻：至少要有一個兩個字母以上的英文字，而且字母要佔一半以上。 */
    private static boolean worth(String s) {
        if (s.length() < 2 || s.length() > 400) return false;
        int letters = 0, run = 0, best = 0, other = 0;
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            boolean l = (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z');
            if (l) { letters++; run++; best = Math.max(best, run); }
            else { run = 0; if (c != ' ') other++; }
        }
        return best >= 2 && letters >= 2 && letters >= other;
    }

    /** 底色用框框邊緣的平均顏色，字的顏色用框裡跟底色差最多的顏色，這樣看起來比較像原本的。 */
    private static void pickColors(Bitmap bmp, Rect r, OverlayView.Box b) {
        int W = bmp.getWidth(), H = bmp.getHeight();
        int l = clamp(r.left, 0, W - 1), t = clamp(r.top, 0, H - 1), rr = clamp(r.right, 0, W - 1), bb = clamp(r.bottom, 0, H - 1);
        long sr = 0, sg = 0, sb = 0; int n = 0;
        for (int i = 0; i <= 10; i++) {
            int x = l + (rr - l) * i / 10, y = t + (bb - t) * i / 10;
            int[] ps = { bmp.getPixel(x, t), bmp.getPixel(x, bb), bmp.getPixel(l, y), bmp.getPixel(rr, y) };
            for (int c : ps) { sr += Color.red(c); sg += Color.green(c); sb += Color.blue(c); n++; }
        }
        int br = (int) (sr / n), bgc = (int) (sg / n), bl = (int) (sb / n);
        b.bg = Color.rgb(br, bgc, bl);
        int best = -1, fg = 0;
        for (int iy = 1; iy <= 5; iy++) for (int ix = 1; ix <= 14; ix++) {
            int c = bmp.getPixel(l + (rr - l) * ix / 15, t + (bb - t) * iy / 6);
            int d = Math.abs(Color.red(c) - br) + Math.abs(Color.green(c) - bgc) + Math.abs(Color.blue(c) - bl);
            if (d > best) { best = d; fg = c; }
        }
        int lum = (br * 3 + bgc * 6 + bl) / 10;
        b.fg = best > 150 ? (fg | 0xFF000000) : (lum > 140 ? Color.BLACK : Color.WHITE);
    }

    private static int clamp(int v, int a, int b) { return Math.max(a, Math.min(b, v)); }

    @Override
    public void onDestroy() {
        running = false;
        try { if (ht != null) ht.quitSafely(); } catch (Throwable ignored) { }
        try { if (ov != null) wm.removeView(ov); } catch (Throwable ignored) { }
        try { if (bubble != null) wm.removeView(bubble); } catch (Throwable ignored) { }
        try { if (vd != null) vd.release(); } catch (Throwable ignored) { }
        try { if (reader != null) reader.close(); } catch (Throwable ignored) { }
        try { if (mp != null) mp.stop(); } catch (Throwable ignored) { }
        try { if (rec != null) rec.close(); } catch (Throwable ignored) { }
        try { if (tr != null) tr.close(); } catch (Throwable ignored) { }
        super.onDestroy();
    }
}
