package com.chaoxi.autotrans;

import android.Manifest;
import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.media.projection.MediaProjectionConfig;
import android.media.projection.MediaProjectionManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.provider.Settings;
import android.view.Gravity;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import com.google.mlkit.common.model.DownloadConditions;
import com.google.mlkit.nl.translate.TranslateLanguage;
import com.google.mlkit.nl.translate.Translation;
import com.google.mlkit.nl.translate.Translator;
import com.google.mlkit.nl.translate.TranslatorOptions;

public class MainActivity extends Activity {
    private static final int REQ_CAP = 11, REQ_NOTI = 12;
    private TextView status, btn;
    private boolean working;
    private long backAt;
    private final Handler h = new Handler(Looper.getMainLooper());

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        float dp = getResources().getDisplayMetrics().density;
        int p = (int) (20 * dp);
        ScrollView sv = new ScrollView(this);
        sv.setFitsSystemWindows(true);
        LinearLayout col = new LinearLayout(this);
        col.setOrientation(LinearLayout.VERTICAL);
        col.setPadding(p, p, p, p);
        sv.addView(col);

        TextView title = text("自動翻", 28, 0xFF0B5E54, true);
        col.addView(title);
        col.addView(text("開著之後，畫面上的英文會自己變成中文。", 16, 0xFF333333, false), gap(dp, 6));

        btn = text("開始自動翻譯", 20, Color.WHITE, true);
        btn.setGravity(Gravity.CENTER);
        btn.setPadding(p, (int) (18 * dp), p, (int) (18 * dp));
        btn.setOnClickListener(v -> onButton());
        col.addView(btn, gap(dp, 22));

        status = text("", 15, 0xFF555555, false);
        col.addView(status, gap(dp, 12));

        col.addView(text("怎麼用", 18, 0xFF0B5E54, true), gap(dp, 26));
        col.addView(text(
                "1. 按上面的按鈕。第一次會問兩個權限：「顯示在其他應用程式上層」和「擷取螢幕」，都要允許。\n"
                        + "2. 第一次要下載中文翻譯資料（大約 30MB），之後不用網路也能翻。\n"
                        + "3. 開好之後畫面邊邊會有一顆綠色小球，這時去開你的遊戲就好。\n"
                        + "4. 小球：點一下＝先不翻／繼續；按住拖＝搬位置；長按放開＝關掉。",
                15, 0xFF333333, false), gap(dp, 8));

        col.addView(text("先知道", 18, 0xFF0B5E54, true), gap(dp, 22));
        col.addView(text(
                "• 中文是蓋在英文上面的，會有一點點透（系統規定，不然手指點不到下面的按鈕）。\n"
                        + "• 花俏的美術字常常認不出來，整齊的字最準。\n"
                        + "• 畫面一直在動的時候，中文會閃、會慢半拍。\n"
                        + "• 目前只翻英文。畫面只在你的手機裡處理，不會傳出去。",
                15, 0xFF333333, false), gap(dp, 8));
        setContentView(sv);
    }

    private TextView text(String s, int sp, int color, boolean bold) {
        TextView t = new TextView(this);
        t.setText(s);
        t.setTextSize(sp);
        t.setTextColor(color);
        t.setLineSpacing(0, 1.25f);
        if (bold) t.setTypeface(Typeface.DEFAULT_BOLD);
        return t;
    }

    private LinearLayout.LayoutParams gap(float dp, int top) {
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        lp.topMargin = (int) (top * dp);
        return lp;
    }

    @Override
    protected void onResume() {
        super.onResume();
        refresh();
        h.postDelayed(this::refresh, 800);
    }

    private void refresh() {
        boolean on = TransService.running;
        float dp = getResources().getDisplayMetrics().density;
        GradientDrawable g = new GradientDrawable();
        g.setCornerRadius(14 * dp);
        g.setColor(on ? 0xFFB0483A : 0xFF0E8F7E);
        btn.setBackground(g);
        btn.setText(on ? "關掉自動翻譯" : (working ? "準備中…" : "開始自動翻譯"));
        if (!working) {
            if (on) status.setText("現在開著。去開遊戲就會自動翻。");
            else if (!TransService.lastError.isEmpty()) status.setText("上次的問題：" + TransService.lastError);
            else status.setText("");
        }
    }

    private void onButton() {
        if (working) return;
        if (TransService.running) {
            startService(new Intent(this, TransService.class).setAction(TransService.ACT_STOP));
            h.postDelayed(this::refresh, 400);
            return;
        }
        if (!Settings.canDrawOverlays(this)) {
            Toast.makeText(this, "先把「自動翻」的開關打開，再按返回", Toast.LENGTH_LONG).show();
            try {
                startActivity(new Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:" + getPackageName())));
            } catch (Exception e) {
                startActivity(new Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION));
            }
            return;
        }
        if (Build.VERSION.SDK_INT >= 33
                && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED
                && !asked) {
            asked = true;
            requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, REQ_NOTI);
            return;
        }
        prepareModel();
    }

    private boolean asked;

    @Override
    public void onRequestPermissionsResult(int code, String[] perms, int[] res) {
        super.onRequestPermissionsResult(code, perms, res);
        if (code == REQ_NOTI) prepareModel();   // 不給通知也能用，只是少了通知列的「停止」
    }

    /** 確定中文翻譯資料在手機裡，沒有就下載。 */
    private void prepareModel() {
        working = true;
        status.setText("正在準備中文翻譯資料（第一次要下載約 30MB，請等一下）…");
        refresh();
        Translator t = Translation.getClient(new TranslatorOptions.Builder()
                .setSourceLanguage(TranslateLanguage.ENGLISH)
                .setTargetLanguage(TranslateLanguage.CHINESE).build());
        t.downloadModelIfNeeded(new DownloadConditions.Builder().build())
                .addOnSuccessListener(v -> {
                    t.close();
                    working = false;
                    status.setText("");
                    refresh();
                    askCapture();
                })
                .addOnFailureListener(e -> {
                    t.close();
                    working = false;
                    status.setText("翻譯資料下載失敗，請確認有網路再按一次。（" + e.getMessage() + "）");
                    refresh();
                });
    }

    private void askCapture() {
        MediaProjectionManager m = (MediaProjectionManager) getSystemService(Context.MEDIA_PROJECTION_SERVICE);
        Intent i = Build.VERSION.SDK_INT >= 34
                ? m.createScreenCaptureIntent(MediaProjectionConfig.createConfigForDefaultDisplay())
                : m.createScreenCaptureIntent();
        startActivityForResult(i, REQ_CAP);
    }

    @Override
    protected void onActivityResult(int req, int res, Intent data) {
        super.onActivityResult(req, res, data);
        if (req != REQ_CAP) return;
        if (res != RESULT_OK || data == null) {
            status.setText("沒有允許擷取螢幕，所以沒辦法翻。再按一次按鈕，選「開始」或「允許」。");
            return;
        }
        Intent s = new Intent(this, TransService.class).putExtra("code", res).putExtra("data", data);
        startForegroundService(s);
        status.setText("開好了。現在去開遊戲。");
        h.postDelayed(this::refresh, 900);
    }

    @Override
    public void onBackPressed() {
        long now = System.currentTimeMillis();
        if (now - backAt < 2000) { super.onBackPressed(); return; }
        backAt = now;
        Toast.makeText(this, "再按一次離開" + (TransService.running ? "（翻譯會繼續開著）" : ""), Toast.LENGTH_SHORT).show();
    }
}
