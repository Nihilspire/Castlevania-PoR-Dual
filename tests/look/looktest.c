/* SCREEN LOOK on the PC's own OpenGL ES (Mesa, no window), as gfxjni.c draws it. tests/look/look.sh
 * looktest H FILE.frm OUTDIR   for each look over the plain picture and over all the graphics modes (OUTDIR/<name>_<look>_<px|gl>.ppm):
 *   light   against the picture without it, in light (0.8 to 1.15 wanted)
 *   lines   how much darker the darkest DS-row edge is than its middle
 *   corner  the picture's corner pixel (black on curved glass only)
 *   window  1 when it's the same turned over for a window (away from ties between two DS pixels)
 *   after   1 when the modes' picture is the same after a look was drawn (no state left behind) */
#include <EGL/egl.h>
#include <EGL/eglext.h>
#include <GLES3/gl3.h>
#include <math.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "por_gl.h"
#include "look.h"
static por_frm F_; static por_cap C_;
static int load(const char *n)
{
    FILE *f = fopen(n, "rb"); if (!f) return 0;
    int ok = fread(&F_, sizeof F_, 1, f) == 1; por_cap *had = F_.cap; F_.cap = NULL;
    if (ok && had) {
        ok = fread(&C_, offsetof(por_cap, poly), 1, f) == 1 && fread(C_.poly, sizeof(cap_poly), (size_t)C_.npoly, f) == (size_t)C_.npoly
          && fread(C_.tex, 1, sizeof C_.tex + sizeof C_.pal, f) == sizeof C_.tex + sizeof C_.pal
          && fread(&C_.margin, sizeof C_ - offsetof(por_cap, margin), 1, f) == 1;
        F_.cap = &C_;
    }
    fclose(f); return ok;
}
static GLuint fbo(int w, int h)
{
    GLuint t, fb; glActiveTexture(GL_TEXTURE0); glGenTextures(1, &t); glBindTexture(GL_TEXTURE_2D, t); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, NULL);
    glGenFramebuffers(1, &fb); glBindFramebuffer(GL_FRAMEBUFFER, fb); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, t, 0); return fb;
}
static void rd(GLuint fb, int w, int h, uint8_t *to) { glBindFramebuffer(GL_FRAMEBUFFER, fb); glPixelStorei(GL_PACK_ALIGNMENT, 1); glReadPixels(0, 0, w, h, GL_RGBA, GL_UNSIGNED_BYTE, to); }
static double light(const uint8_t *p, int n) { double s = 0; for (int i = 0; i < n; i++) for (int k = 0; k < 3; k++) s += (double)p[i * 4 + k] * p[i * 4 + k]; return s; }
int main(int argc, char **argv)
{
    if (argc < 4) return 2;
    PFNEGLGETPLATFORMDISPLAYEXTPROC gp = (PFNEGLGETPLATFORMDISPLAYEXTPROC)eglGetProcAddress("eglGetPlatformDisplayEXT");
    EGLDisplay d = gp(EGL_PLATFORM_SURFACELESS_MESA, EGL_DEFAULT_DISPLAY, NULL); EGLint n; EGLConfig cf;
    eglInitialize(d, NULL, NULL); eglBindAPI(EGL_OPENGL_ES_API);
    EGLint ca[] = { EGL_RENDERABLE_TYPE, EGL_OPENGL_ES3_BIT, EGL_SURFACE_TYPE, 0, EGL_NONE }, xa[] = { EGL_CONTEXT_MAJOR_VERSION, 3, EGL_CONTEXT_MINOR_VERSION, 0, EGL_NONE };
    eglChooseConfig(d, ca, &cf, 1, &n); EGLContext x = eglCreateContext(d, cf, EGL_NO_CONTEXT, xa); eglMakeCurrent(d, EGL_NO_SURFACE, EGL_NO_SURFACE, x);
    void *(*get)(const char *) = (void *(*)(const char *))eglGetProcAddress;
    if (!look_init(get)) { printf("look: %s\n", look_error()); return 1; }
    if (!load(argv[2])) { printf("%s: can't read\n", argv[2]); return 1; }
    int H = atoi(argv[1]), W = (int)((float)F_.w * H / 192.f + .5f), h2 = H > 1080 ? 1080 : H, w2 = H > 1080 ? (int)((float)W * 1080.f / H + .5f) : W, bad = 0;
    size_t N = (size_t)W * H * 4; uint8_t *a = malloc(N), *b = malloc(N), *plain = malloc(N), *m0 = malloc(N);
    const char *nm = strrchr(argv[2], '/'); nm = nm ? nm + 1 : argv[2];
    static uint32_t px[192 * 384]; for (int y = 0; y < 192; y++) memcpy(px + y * F_.w, F_.pic + y * F_.w, (size_t)F_.w * 4);
    /* a look alone first: the modes' shaders aren't there yet, as in the app */
    GLuint fb = fbo(W, H); static const char *const L[] = { "off", "lcd", "crt", "crtflat" };
    for (int gl = 0; gl < 2; gl++) {
        pgl_opts o = { 1, 1, 0 };
        if (gl) {
            if (!pgl_init(get)) { printf("modes: %s\n", pgl_error()); return 1; }
            pgl_draw(&F_, &o, fb, W, H, 0, 10.f); rd(fb, W, H, m0); memcpy(plain, m0, N);
        } else for (int y = 0; y < H; y++) for (int q = 0; q < W; q++) memcpy(plain + ((size_t)y * W + q) * 4, px + (y * 192 / H) * F_.w + q * F_.w / W, 4);
        for (int k = 1; k < 4; k++) for (int flip = 0; flip < 2; flip++) {
            unsigned t;
            if (gl) { unsigned to = look_target(w2, h2, &t); pgl_draw(&F_, &o, to, w2, h2, 0, 0.f); } else t = look_pixels(px, F_.w, 192, 0);
            look_draw(k, t, F_.w, 192, fb, W, H, flip); rd(fb, W, H, flip ? b : a);
            if (!flip) continue;
            int off = 0, same;
            #define TIE(v, n, N) (fabs((v + .5) * n / N - floor((v + .5) * n / N + .5)) < 1e-3)      /* midway between two DS pixels: it may fall either way */
            for (int y = 0; y < H; y++) if (!TIE(y, 192., H)) for (int q = 0; q < W * 4; q++)
                if (!TIE(q / 4, (double)F_.w, W)) off += abs(a[(size_t)y * W * 4 + q] - b[(size_t)(H - 1 - y) * W * 4 + q]) > 1;
            same = off < W * H / 500;
            /* each DS row's rim against its middle, over the middle half of the picture (the curve is small there) */
            double rim = 0, mid = 0; float s = H / 192.f;
            for (int r = 90; r < 102; r++) { int y0 = (int)(r * s + .5f), y1 = (int)((r + .5f) * s); rim += light(a + ((size_t)y0 * W + W / 4) * 4, W / 2); mid += light(a + ((size_t)y1 * W + W / 4) * 4, W / 2); }
            double li = light(a, W * H) / light(plain, W * H); int c = a[0] + a[1] + a[2], after = 1;
            if (gl) { pgl_draw(&F_, &o, fb, W, H, 0, 0.f); rd(fb, W, H, b); after = !memcmp(b, m0, N); }
            int ok = same && after && li > .72 && li < 1.2 && (s < 3 || rim < mid * .8) && (k != 2 || !c);
            printf("%s %-16s %-7s %s light %.2f lines %.2f corner %d window %d after %d\n", ok ? "ok  " : "LOOK", nm, L[k], gl ? "gl" : "px", li, mid > 0 ? rim / mid : 0, c, same, after); bad |= !ok;
            char f[400]; snprintf(f, sizeof f, "%s/%s_%s_%s.ppm", argv[3], nm, L[k], gl ? "gl" : "px"); FILE *q = fopen(f, "wb");
            if (q) { fprintf(q, "P6 %d %d 255\n", W, H); for (int i = 0; i < W * H; i++) fwrite(a + i * 4, 1, 3, q); fclose(q); }
        }
    }
    return bad;
}
