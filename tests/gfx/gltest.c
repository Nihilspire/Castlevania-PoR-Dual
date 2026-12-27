/* the graphics modes on the PC's own OpenGL ES (Mesa, no window). tests/gfx/build.sh
 * gltest check H FILE.frm...          the flat picture against the game's: percent of pixels off by over 24
 * gltest shot MODES H OUTDIR FILE.frm...   MODES like now,sharp,light,tilt,low,all+tilt; OUTDIR/<file>_<mode>.ppm
 * gltest stat MODES H FILE.frm...    per room and mode: how bright against the game's own picture, how much of it went
 *                                     black where the game's isn't; "LOOK" on the odd ones
 * gltest life MODES H FILE.frm        a lost context, another size and back, turned over for a window: the same picture
 * gltest time MODES H FILE.frm        ms a frame */
#include <EGL/egl.h>
#include <EGL/eglext.h>
#include <GLES3/gl3.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "por_gl.h"
static por_frm F_; static por_cap C_;
static int load(const char *n)
{
    FILE *f = fopen(n, "rb"); if (!f) return 0;
    int ok = fread(&F_, sizeof F_, 1, f) == 1;
    if (ok && F_.cap) ok = fread(&C_, offsetof(por_cap, poly), 1, f) == 1 && fread(C_.poly, sizeof(cap_poly), (size_t)C_.npoly, f) == (size_t)C_.npoly && fread(C_.tex, 1, 0x98000, f) == 0x98000;
    memset(&C_.margin, 0, sizeof C_ - offsetof(por_cap, margin));
    if (ok && F_.cap && fread(&C_.margin, sizeof C_ - offsetof(por_cap, margin), 1, f) != 1) memset(&C_.margin, 0, sizeof C_ - offsetof(por_cap, margin));   /* frames from before it */
    F_.cap = ok && F_.cap ? &C_ : NULL; fclose(f); return ok;
}
static pgl_opts opts(const char *m)
{
    pgl_opts o = {0};
    int all = strstr(m, "all") != NULL;
    o.sharp = all || strstr(m, "sharp"); o.light = all || strstr(m, "light");
    o.view = strstr(m, "tilt") ? 1 : strstr(m, "low") ? 2 : 0; return o;
}
static void ppm(const char *n, const uint8_t *p, int w, int h)
{
    FILE *f = fopen(n, "wb"); if (!f) return;
    fprintf(f, "P6\n%d %d\n255\n", w, h); for (int i = 0; i < w * h; i++) fwrite(p + i * 4, 1, 3, f); fclose(f);
}
static uint8_t px[2560 * 1440 * 4], p2[2560 * 1440 * 4];
static GLuint target(int w, int h)
{
    GLuint t, fb; glGenTextures(1, &t); glBindTexture(GL_TEXTURE_2D, t); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, NULL);
    glGenFramebuffers(1, &fb); glBindFramebuffer(GL_FRAMEBUFFER, fb); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, t, 0); return fb;
}
static void draw(const pgl_opts *o, GLuint fb, int w, int h, int flip, uint8_t *to)
{
    pgl_draw(&F_, o, fb, w, h, flip, 10.f); glBindFramebuffer(GL_FRAMEBUFFER, fb); glPixelStorei(GL_PACK_ALIGNMENT, 1); glReadPixels(0, 0, w, h, GL_RGBA, GL_UNSIGNED_BYTE, to);
}
/* a lost context, a size and back, a flip. Two contexts, the clock put back by the caller's dt: modes with moving light may differ a little */
static int life(EGLDisplay d, EGLConfig cf, const EGLint *xa, const pgl_opts *o, int W, int H, const char *m)
{
    GLuint a = target(W, H), b = target(640, 360); int bad = 0; long df = 0, dg = 0, dc = 0;
    draw(o, a, W, H, 0, px); draw(o, a, W, H, 1, p2);
    for (int y = 0; y < H; y++) for (int x = 0; x < W * 4; x++) df += abs(px[y * W * 4 + x] - p2[(H - 1 - y) * W * 4 + x]) > 40;
    draw(o, b, 640, 360, 0, p2); draw(o, a, W, H, 0, p2);
    for (int i = 0; i < W * H * 4; i++) dg += abs(px[i] - p2[i]) > 40;
    pgl_gone(); EGLContext x = eglCreateContext(d, cf, EGL_NO_CONTEXT, xa); eglMakeCurrent(d, EGL_NO_SURFACE, EGL_NO_SURFACE, x);
    if (!pgl_init((void *(*)(const char *))eglGetProcAddress)) { printf("init again: %s\n", pgl_error()); return 1; }
    a = target(W, H); draw(o, a, W, H, 0, p2);
    for (int i = 0; i < W * H * 4; i++) dc += abs(px[i] - p2[i]) > 40;
    GLenum e = glGetError(); double n = W * H * 4 / 100.; bad = df / n > .5 || dg / n > .5 || dc / n > .5 || e;
    printf("%s %-9s turned over %.2f%%, after another size %.2f%%, after a lost context %.2f%%, GL error %x\n", bad ? "FAIL" : "PASS", m, df / n, dg / n, dc / n, e); return bad;
}
int main(int argc, char **argv)
{
    PFNEGLGETPLATFORMDISPLAYEXTPROC gp = (PFNEGLGETPLATFORMDISPLAYEXTPROC)eglGetProcAddress("eglGetPlatformDisplayEXT");
    EGLDisplay d = gp(EGL_PLATFORM_SURFACELESS_MESA, EGL_DEFAULT_DISPLAY, NULL); EGLint n; EGLConfig cf;
    eglInitialize(d, NULL, NULL); eglBindAPI(EGL_OPENGL_ES_API);
    EGLint ca[] = { EGL_RENDERABLE_TYPE, EGL_OPENGL_ES3_BIT, EGL_SURFACE_TYPE, 0, EGL_NONE }, xa[] = { EGL_CONTEXT_MAJOR_VERSION, 3, EGL_CONTEXT_MINOR_VERSION, 0, EGL_NONE };
    eglChooseConfig(d, ca, &cf, 1, &n); EGLContext x = eglCreateContext(d, cf, EGL_NO_CONTEXT, xa); eglMakeCurrent(d, EGL_NO_SURFACE, EGL_NO_SURFACE, x);
    if (!pgl_init((void *(*)(const char *))eglGetProcAddress)) { printf("init: %s\n", pgl_error()); return 1; }
    int check = !strcmp(argv[1], "check"), shot = !strcmp(argv[1], "shot"), a = check ? 2 : 3, H = atoi(argv[a++]); const char *modes = check ? "now" : argv[2], *out = shot ? argv[a++] : NULL;
    int stat = !strcmp(argv[1], "stat"); GLuint fb, t = 0; glGenFramebuffers(1, &fb); int tw = 0; double worst = 0, sum = 0; int cnt = 0;
    for (; a < argc; a++) {
        if (!load(argv[a])) { printf("%s: can't read\n", argv[a]); continue; }
        int W = H == 192 ? F_.w : F_.w > 256 ? (H * 16 / 9) & ~1 : H * 4 / 3;
        if (tw != W) { if (t) glDeleteTextures(1, &t); glGenTextures(1, &t); glBindTexture(GL_TEXTURE_2D, t); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, W, H, 0, GL_RGBA, GL_UNSIGNED_BYTE, NULL); tw = W;
            glBindFramebuffer(GL_FRAMEBUFFER, fb); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, t, 0); }
        const char *b = strrchr(argv[a], '/'); b = b ? b + 1 : argv[a]; char ms[200]; snprintf(ms, sizeof ms, "%s", modes);
        for (char *m = strtok(ms, ","); m; m = strtok(NULL, ",")) {
            pgl_opts o = opts(m); if (!strcmp(argv[1], "life")) { life(d, cf, xa, &o, W, H, m); fb = target(W, H); continue; }
            int r = pgl_draw(&F_, &o, fb, W, H, 0, 10.f);
            if (argv[1][0] == 't') {
                struct timespec p, q; glFinish(); clock_gettime(CLOCK_MONOTONIC, &p); for (int i = 0; i < 20; i++) { pgl_draw(&F_, &o, fb, W, H, 0, .016f); glFinish(); } clock_gettime(CLOCK_MONOTONIC, &q);
                printf("%-12s %.1f ms\n", m, ((double)(q.tv_sec - p.tv_sec) * 1e3 + (double)(q.tv_nsec - p.tv_nsec) / 1e6) / 20); continue;
            }
            glBindFramebuffer(GL_FRAMEBUFFER, fb); glPixelStorei(GL_PACK_ALIGNMENT, 1); glReadPixels(0, 0, W, H, GL_RGBA, GL_UNSIGNED_BYTE, px);
            GLenum e = glGetError(); if (e) printf("GL error %x\n", e);
            if (stat) {     /* each DS pixel's middle */
                double la = 0, lb = 0; int blk = 0, all = 0; const uint8_t *g = (const uint8_t *)F_.pic;
                for (int y = 0; y < 192; y++) for (int x = 0; x < F_.w; x++) {
                    const uint8_t *q = px + ((int)((y + .5) * H / 192) * W + (int)((x + .5) * W / F_.w)) * 4, *k = g + (y * F_.w + x) * 4;
                    int a1 = q[0] + q[1] + q[2], b1 = k[0] + k[1] + k[2]; la += a1; lb += b1; all++; blk += a1 < 12 && b1 > 90;
                }
                double ra = lb > 0 ? la / lb : 1, bp = 100. * blk / all;
                printf("%s %-22s %-9s r%d light x%.2f black %.1f%%\n", ra < .45 || ra > 2.2 || bp > 6 ? "LOOK" : "ok  ", b, m, r, ra, bp);
            } else if (check) {
                int off = 0; const uint8_t *g = (const uint8_t *)F_.pic;
                for (int i = 0; i < W * H; i++) { int k = 0; for (int c = 0; c < 3; c++) k |= abs(px[i * 4 + c] - g[i * 4 + c]) > 24; off += k; }
                double pc = 100. * off / (W * H); sum += pc; cnt++; if (pc > worst) worst = pc;
                printf("%6.2f%% %-22s %s\n", pc, b, r == 2 ? pgl_about() : pgl_about());
                if (getenv("DIFF")) { char n_[500]; snprintf(n_, sizeof n_, "%s/%s_mine.ppm", getenv("DIFF"), b); ppm(n_, px, W, H); snprintf(n_, sizeof n_, "%s/%s_game.ppm", getenv("DIFF"), b); ppm(n_, g, W, H); }
            } else { char n_[500]; snprintf(n_, sizeof n_, "%s/%.*s_%s.ppm", out, (int)strcspn(b, "."), b, m); ppm(n_, px, W, H); }
        }
    }
    if (check) printf("mean %.3f%% worst %.2f%% of %d\n", sum / (cnt ? cnt : 1), worst, cnt);
    return 0;
}
