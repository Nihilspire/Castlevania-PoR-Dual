package com.jack.pordual;

import android.graphics.Bitmap;
import android.graphics.PixelFormat;
import android.hardware.HardwareBuffer;
import android.media.Image;
import android.media.ImageReader;
import android.opengl.EGL14;
import android.opengl.EGLConfig;
import android.opengl.EGLContext;
import android.opengl.EGLDisplay;
import android.opengl.EGLSurface;
import android.os.Build;
import android.os.Handler;
import android.util.Log;

import java.util.concurrent.ConcurrentLinkedQueue;

/** The GRAPHICS modes (0.66: SHARP 3D and HD-2D LIGHT; SMOOTH ART until 0.68) and SCREEN LOOK (LCD grid, CRT). A thread with an OpenGL
 *  ES 3 context draws a DS screen into an ImageReader's surface: the play screen from the layers the core hands over
 *  (native/gfx/por_gl.c) when a mode is on, either screen's finished pixels when only a look is, the look over both
 *  (native/gfx/look.c). Each finished picture goes to its ScreenView as a hardware bitmap, which draws it where its own
 *  would be, with the boss bars, the pin and the rest on top as ever. Only runs while something is on; if anything
 *  fails, the views keep drawing the core's own picture. Android 10 on (Bitmap.wrapHardwareBuffer). */
final class Gfx extends Thread {
    static final int SHARP = 1, LIGHT = 2;
    static final int MAX_H = 1080, IMAGES = 6;
    static final int GAME = 0, MAP = 1;

    interface Out {
        /** UI thread. A finished picture for that screen (null: draw the core's own); done with the last but one. */
        void picture(int which, Shot s);
        /** UI thread. The modes can't run (the look goes on), or nothing can: why. */
        void failed(String why, boolean all);
    }
    static final class Shot {
        Bitmap bmp; Image img; HardwareBuffer buf; int pw, look;
        void close() {
            try { img.close(); } catch (RuntimeException e) { /* its reader went first */ }
            buf.close();
            bmp.recycle();          // 60 a second: don't leave them to the collector
        }
    }

    static boolean can() { return Build.VERSION.SDK_INT >= 29; }

    /** One DS screen: what's asked for (under Gfx's lock), and its surface (this thread's). */
    private static final class Screen {
        int modes, look, pw, vw, vh, px[] = new int[0];
        boolean smooth, kick, again;
        int[] mine = new int[0];
        EGLSurface surf = EGL14.EGL_NO_SURFACE;
        ImageReader reader;
        int sw, sh;
        long last;
        boolean shown;
    }
    private final Screen[] screens = { new Screen(), new Screen() };

    private final Handler ui;
    private final Out out;
    private final ConcurrentLinkedQueue<Shot> back = new ConcurrentLinkedQueue<Shot>();
    private boolean stop;               // under this

    private EGLDisplay dpy = EGL14.EGL_NO_DISPLAY;
    private EGLContext ctx = EGL14.EGL_NO_CONTEXT;
    private EGLConfig cfg;
    private boolean inited, modesTried, modesOk;

    Gfx(Handler ui, Out out) { super("gfx"); this.ui = ui; this.out = out; }

    /** A screen's new frame: the modes, the look, SMOOTH PICTURE; its pixels (pw x 192, copied here, only read for a
     *  look), the picture's size on screen. UI thread. The same frame again (a pause, a page) isn't drawn again. */
    synchronized void frame(int which, int modes, int look, boolean smooth, int[] px, int pw, int vw, int vh) {
        Screen s = screens[which];
        boolean same = modes == s.modes && look == s.look && smooth == s.smooth && pw == s.pw && vw == s.vw && vh == s.vh;
        if (look != 0) {
            int n = pw * 192;
            if (s.px.length != n) { s.px = new int[n]; same = false; }
            if (same && modes == 0) {
                int i = 0;
                while (i < n && s.px[i] == px[i]) i++;
                if (i == n) return;
            }
            System.arraycopy(px, 0, s.px, 0, n);
        }
        if (!same) s.again = true;
        s.modes = modes; s.look = look; s.smooth = smooth; s.pw = pw; s.vw = vw; s.vh = vh;
        s.kick = true;
        notify();
    }
    /** That screen draws its own picture again: the next frame is new whatever it holds. UI thread. */
    synchronized void forget(int which) { Screen s = screens[which]; s.pw = 0; s.kick = false; }
    /** The view is done with it. */
    void give(Shot s) { back.add(s); }
    synchronized void finish() { stop = true; notify(); }

    @Override public void run() {
        android.os.Process.setThreadPriority(android.os.Process.THREAD_PRIORITY_DISPLAY);
        try { loop(); } catch (final Throwable e) {
            Log.e("PorDual", "graphics stopped", e);
            fail(e.getMessage() == null ? e.toString() : e.getMessage(), true);
        }
        try { end(); } catch (Throwable e) { Log.e("PorDual", "graphics' end", e); }
    }
    private void fail(final String why, final boolean all) { ui.post(new Runnable() { public void run() { out.failed(why, all); } }); }

    private void loop() {
        context();
        for (;;) {
            synchronized (this) {
                while (!screens[0].kick && !screens[1].kick && !stop) try { wait(); } catch (InterruptedException e) { return; }
                if (stop) return;
            }
            for (Shot s; (s = back.poll()) != null; ) s.close();
            for (int i = 0; i < 2; i++) draw(i, screens[i]);
        }
    }

    private void draw(int which, Screen s) {
        int m, k, p, w, h; boolean re, soft;
        synchronized (this) {
            if (!s.kick) return;
            s.kick = false; re = s.again; s.again = false;
            m = s.modes; k = s.look; soft = s.smooth; p = s.pw; w = s.vw; h = s.vh;
            if (k != 0 && p > 0) {
                if (s.mine.length != s.px.length) s.mine = new int[s.px.length];
                System.arraycopy(s.px, 0, s.mine, 0, s.px.length);
            }
        }
        if (w <= 0 || h <= 0 || p <= 0) return;
        // a look's pattern belongs to the screen's own pixels; without one, 1080 rows are enough and are scaled up
        if (k == 0 && h > MAX_H) { w = Math.round(w * (float) MAX_H / h); h = MAX_H; }
        if (size(s, w, h)) re = true;
        if (m != 0 && !modesTried) {
            modesTried = true;
            String why = Native.gfxModes();
            modesOk = why == null;
            if (!modesOk) fail(why, false);
        }
        if (!modesOk) m = 0;
        long now = System.nanoTime();
        float dt = s.last == 0 ? 0.016f : Math.min(0.25f, (now - s.last) / 1e9f);
        int r = m == 0 ? -1 : Native.gfxDraw(m, k, p, w, h, dt, re);
        if (r == 0) {                  // nothing newer yet: what was asked again is still to do
            if (re) synchronized (this) { s.again = true; }
            return;
        }
        if (r < 0 && k != 0) r = Native.gfxLook(k, s.mine, p, soft, w, h) ? 1 : -1;
        s.last = now;
        if (r < 0) {
            if (s.shown) { s.shown = false; post(which, null); }
            return;
        }
        if (!EGL14.eglSwapBuffers(dpy, s.surf)) throw new RuntimeException("eglSwapBuffers " + EGL14.eglGetError());
        Image img = null;
        for (int i = 0; i < 5 && img == null; i++) {
            img = s.reader.acquireLatestImage();
            if (img == null) android.os.SystemClock.sleep(1);
        }
        if (img == null) return;
        Shot t = new Shot();
        t.img = img; t.pw = p; t.look = k;
        t.buf = img.getHardwareBuffer();
        t.bmp = t.buf == null ? null : Bitmap.wrapHardwareBuffer(t.buf, null);
        if (t.bmp == null) throw new RuntimeException("the picture can't be shown");
        s.shown = true;
        post(which, t);
    }

    private void post(final int which, final Shot s) { ui.post(new Runnable() { public void run() { out.picture(which, s); } }); }

    private void context() {
        dpy = EGL14.eglGetDisplay(EGL14.EGL_DEFAULT_DISPLAY);
        int[] v = new int[2];
        if (!EGL14.eglInitialize(dpy, v, 0, v, 1)) throw new RuntimeException("eglInitialize " + EGL14.eglGetError());
        int[] want = { EGL14.EGL_RENDERABLE_TYPE, 0x40 /* EGL_OPENGL_ES3_BIT */, EGL14.EGL_SURFACE_TYPE, EGL14.EGL_WINDOW_BIT,
            EGL14.EGL_RED_SIZE, 8, EGL14.EGL_GREEN_SIZE, 8, EGL14.EGL_BLUE_SIZE, 8, EGL14.EGL_ALPHA_SIZE, 8, EGL14.EGL_NONE };
        EGLConfig[] c = new EGLConfig[1];
        if (!EGL14.eglChooseConfig(dpy, want, 0, c, 0, 1, v, 0) || v[0] < 1) throw new RuntimeException("no OpenGL ES 3 on this device");
        cfg = c[0];
        ctx = EGL14.eglCreateContext(dpy, cfg, EGL14.EGL_NO_CONTEXT, new int[] { EGL14.EGL_CONTEXT_CLIENT_VERSION, 3, EGL14.EGL_NONE }, 0);
        if (ctx == null || ctx.equals(EGL14.EGL_NO_CONTEXT)) throw new RuntimeException("no OpenGL ES 3 context " + EGL14.eglGetError());
    }

    /** That screen's surface at this size, current; true when it's a new one. */
    private boolean size(Screen s, int w, int h) {
        boolean fresh = s.reader == null || s.sw != w || s.sh != h;
        if (fresh) {
            drop(s);
            s.reader = ImageReader.newInstance(w, h, PixelFormat.RGBA_8888, IMAGES,
                HardwareBuffer.USAGE_GPU_SAMPLED_IMAGE | HardwareBuffer.USAGE_GPU_COLOR_OUTPUT);
            s.surf = EGL14.eglCreateWindowSurface(dpy, cfg, s.reader.getSurface(), new int[] { EGL14.EGL_NONE }, 0);
            if (s.surf == null || s.surf.equals(EGL14.EGL_NO_SURFACE)) throw new RuntimeException("eglCreateWindowSurface " + EGL14.eglGetError());
            s.sw = w; s.sh = h;
        }
        if (!EGL14.eglMakeCurrent(dpy, s.surf, s.surf, ctx)) throw new RuntimeException("eglMakeCurrent " + EGL14.eglGetError());
        if (!inited) {
            inited = true;
            String why = Native.gfxInit();
            if (why != null) throw new RuntimeException(why);
        }
        return fresh;
    }

    /** The surface and its reader; a picture still on screen keeps its own buffer. */
    private void drop(Screen s) {
        if (dpy.equals(EGL14.EGL_NO_DISPLAY)) return;
        EGL14.eglMakeCurrent(dpy, EGL14.EGL_NO_SURFACE, EGL14.EGL_NO_SURFACE, EGL14.EGL_NO_CONTEXT);
        if (s.surf != null && !s.surf.equals(EGL14.EGL_NO_SURFACE)) EGL14.eglDestroySurface(dpy, s.surf);
        s.surf = EGL14.EGL_NO_SURFACE;
        if (s.reader != null) s.reader.close();
        s.reader = null;
    }

    private void end() {
        Native.gfxGone();
        for (Screen s : screens) drop(s);
        if (!ctx.equals(EGL14.EGL_NO_CONTEXT)) EGL14.eglDestroyContext(dpy, ctx);
        ctx = EGL14.EGL_NO_CONTEXT;
        for (Shot s; (s = back.poll()) != null; ) s.close();
        EGL14.eglReleaseThread();
    }
}
