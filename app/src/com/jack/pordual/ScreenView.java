package com.jack.pordual;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Rect;
import android.graphics.RectF;
import android.view.MotionEvent;
import android.view.View;

import java.nio.IntBuffer;

/** One DS screen drawn as large as fits, in its own shape (no stretch), on black.
 *  The play screen may be wide (256 + 2*extra); touches on its middle 256 go to the DS. */
final class ScreenView extends View {
    interface Touch { void touch(boolean down, int x, int y); }

    private Bitmap bmp;
    private int srcW, srcH = 192;
    private final Paint paint = new Paint();
    private final Rect src = new Rect();
    private final RectF dst = new RectF();
    Touch touch;
    /** Extra pixels each side in the picture (the middle 256 are the DS screen). */
    int extra;
    /** At a room's end the picture is drawn from a view moved this far right:
     *  picture column x is DS screen column x - extra + shift. */
    int shift;
    boolean smooth;

    ScreenView(Context c) {
        super(c);
        setBackgroundColor(0xFF000000);
        paint.setFilterBitmap(false);
        setDefaultFocusHighlightEnabled(false);
    }

    /** Copies w*192 RGBA pixels (0xAABBGGRR) in. UI thread. */
    void set(int[] px, int w) {
        if (bmp == null || srcW != w) {
            bmp = Bitmap.createBitmap(w, 192, Bitmap.Config.ARGB_8888);
            srcW = w;
            requestLayout();
        }
        bmp.copyPixelsFromBuffer(IntBuffer.wrap(px, 0, w * 192));
        invalidate();
    }

    private void place() {
        int vw = getWidth(), vh = getHeight();
        if (srcW == 0 || vw == 0 || vh == 0) return;
        float s = Math.min(vw / (float) srcW, vh / (float) srcH);
        float w = srcW * s, h = srcH * s;
        dst.set((vw - w) / 2f, (vh - h) / 2f, (vw + w) / 2f, (vh + h) / 2f);
        src.set(0, 0, srcW, srcH);
    }

    @Override protected void onDraw(Canvas c) {
        if (bmp == null) return;
        place();
        paint.setFilterBitmap(smooth);
        c.drawBitmap(bmp, src, dst, paint);
    }

    @Override public boolean onTouchEvent(MotionEvent e) {
        if (touch == null || srcW == 0) return false;
        place();
        float sy = (e.getY() - dst.top) / dst.height() * srcH;
        // the room moves at a room's end, the HUD (its top rows) doesn't
        float sx = (e.getX() - dst.left) / dst.width() * srcW - extra + (sy < 32 ? 0 : shift);
        int a = e.getActionMasked();
        boolean inside = sx >= 0 && sx < 256 && sy >= 0 && sy < 192;
        if (a == MotionEvent.ACTION_DOWN && !inside) return false;
        boolean down = a == MotionEvent.ACTION_DOWN || a == MotionEvent.ACTION_MOVE;
        touch.touch(down, Math.max(0, Math.min(255, (int) sx)), Math.max(0, Math.min(191, (int) sy)));
        return true;
    }
}
