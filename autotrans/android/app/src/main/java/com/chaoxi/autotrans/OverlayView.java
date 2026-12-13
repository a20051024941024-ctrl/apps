package com.chaoxi.autotrans;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.text.Layout;
import android.text.StaticLayout;
import android.text.TextPaint;
import android.view.View;

import java.util.ArrayList;
import java.util.List;

/** 蓋在整個螢幕上的透明層，把翻好的中文畫在原本英文的位置。手指點得穿過去。 */
class OverlayView extends View {
    static class Box {
        RectF r;          // 螢幕座標
        String src, text;
        int bg, fg;
        StaticLayout lay;
        float drawH;
    }

    private List<Box> boxes = new ArrayList<>();
    private final Paint bgPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final int[] loc = new int[2];
    private final float dp;
    volatile boolean hidden;

    OverlayView(Context c) {
        super(c);
        dp = c.getResources().getDisplayMetrics().density;
    }

    void setBoxes(List<Box> b) {
        for (Box x : b) if (x.lay == null) layout(x);
        boxes = b;
        invalidate();
    }

    int count() { return boxes.size(); }

    private void layout(Box b) {
        float w = Math.max(b.r.width(), 20 * dp);
        float max = Math.min(b.r.height() * 0.82f, 34 * dp), min = 9 * dp;
        float size = Math.max(max, min);
        StaticLayout l;
        while (true) {
            TextPaint tp = new TextPaint(Paint.ANTI_ALIAS_FLAG);
            tp.setTextSize(size);
            tp.setColor(b.fg);
            tp.setTypeface(Typeface.DEFAULT_BOLD);
            l = StaticLayout.Builder.obtain(b.text, 0, b.text.length(), tp, (int) Math.ceil(w))
                    .setAlignment(Layout.Alignment.ALIGN_CENTER)
                    .setIncludePad(false)
                    .setLineSpacing(0, 1.05f)
                    .build();
            if (l.getHeight() <= b.r.height() + 2 * dp || size <= min) break;
            size = Math.max(min, size * 0.9f);
        }
        b.lay = l;
        b.drawH = Math.max(b.r.height(), l.getHeight());
    }

    @Override
    protected void onDraw(Canvas c) {
        if (hidden) return;
        getLocationOnScreen(loc);
        float pad = 2 * dp;
        for (Box b : boxes) {
            if (b.lay == null) continue;
            float x = b.r.left - loc[0], y = b.r.top - loc[1];
            float w = Math.max(b.r.width(), 20 * dp);
            bgPaint.setColor(b.bg);
            c.drawRoundRect(x - pad, y - pad, x + w + pad, y + b.drawH + pad, 3 * dp, 3 * dp, bgPaint);
            c.save();
            c.translate(x, y + (b.drawH - b.lay.getHeight()) / 2f);
            b.lay.draw(c);
            c.restore();
        }
    }
}
