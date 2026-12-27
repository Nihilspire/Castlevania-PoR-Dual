/* The room pass under LCD GRID: each frame at the Duo's 1920 x 1078 as the app draws it, SMOOTH ART off, then averaged in light over
 * whole DS pixels (area weighted: a DS pixel is 5.61 screen pixels).
 * lcd OUT.bin FILE.frm...   per frame: header, then the small pictures: plain, light, plain+LCD, light+LCD, all three modes (no LCD)
 * lcd full OUTPREFIX FILE.frm   the four full-size pictures as PPM
 * lcd ramp                  what LCD GRID does to flat greys
 * Frame reading and context as tests/look/looktest.c. The clock stands at 10 s for every picture. */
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
enum { W = 1920, H = 1078 };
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
static uint8_t a[W * H * 4]; static GLuint fb;
static void rd(void) { glBindFramebuffer(GL_FRAMEBUFFER, fb); glPixelStorei(GL_PACK_ALIGNMENT, 1); glReadPixels(0, 0, W, H, GL_RGBA, GL_UNSIGNED_BYTE, a); }
static uint8_t small[384 * 192 * 3]; static float clip;
/* light averaged over each DS pixel, and the share of channels at full */
static void shrink(int gw)
{
    static double s[384 * 192 * 3], wt[384 * 192]; memset(s, 0, sizeof s); memset(wt, 0, sizeof wt); long c = 0;
    static int x0[W]; static double xk[W];
    for (int x = 0; x < W; x++) { double l = (double)x * gw / W, r = (double)(x + 1) * gw / W; x0[x] = (int)l; xk[x] = floor(r) > floor(l) && floor(r) < gw ? (floor(r) - l) / (r - l) : 1; }
    for (int y = 0; y < H; y++) {
        double l = (double)y * 192 / H, r = (double)(y + 1) * 192 / H; int y0 = (int)l; double yk = floor(r) > floor(l) && floor(r) < 192 ? (floor(r) - l) / (r - l) : 1;
        for (int x = 0; x < W; x++) {
            const uint8_t *p = a + ((size_t)y * W + x) * 4; if (y >= H * 34 / 192) c += (p[0] == 255) + (p[1] == 255) + (p[2] == 255);
            for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) {
                double k = (j ? 1 - yk : yk) * (i ? 1 - xk[x] : xk[x]); if (k < 1e-9) continue;
                int q = (y0 + j) * gw + x0[x] + i; wt[q] += k; for (int ch = 0; ch < 3; ch++) s[q * 3 + ch] += k * p[ch] * p[ch];
            }
        }
    }
    for (int i = 0; i < gw * 192; i++) for (int ch = 0; ch < 3; ch++) small[i * 3 + ch] = (uint8_t)(sqrt(s[i * 3 + ch] / wt[i]) + .5);
    clip = (float)c / (float)(3. * W * (H - H * 34 / 192));
}
static void ppm(const char *pre, const char *nm)
{
    char n[500]; snprintf(n, sizeof n, "%s_%s.ppm", pre, nm); FILE *f = fopen(n, "wb"); if (!f) exit(3);
    fprintf(f, "P6\n%d %d\n255\n", W, H); for (int i = 0; i < W * H; i++) fwrite(a + i * 4, 1, 3, f); fclose(f);
}
int main(int argc, char **argv)
{
    if (argc < 2) return 2;
    PFNEGLGETPLATFORMDISPLAYEXTPROC gp = (PFNEGLGETPLATFORMDISPLAYEXTPROC)eglGetProcAddress("eglGetPlatformDisplayEXT");
    EGLDisplay d = gp(EGL_PLATFORM_SURFACELESS_MESA, EGL_DEFAULT_DISPLAY, NULL); EGLint n; EGLConfig cf;
    eglInitialize(d, NULL, NULL); eglBindAPI(EGL_OPENGL_ES_API);
    EGLint ca[] = { EGL_RENDERABLE_TYPE, EGL_OPENGL_ES3_BIT, EGL_SURFACE_TYPE, 0, EGL_NONE }, xa[] = { EGL_CONTEXT_MAJOR_VERSION, 3, EGL_CONTEXT_MINOR_VERSION, 0, EGL_NONE };
    eglChooseConfig(d, ca, &cf, 1, &n); EGLContext x = eglCreateContext(d, cf, EGL_NO_CONTEXT, xa); eglMakeCurrent(d, EGL_NO_SURFACE, EGL_NO_SURFACE, x);
    void *(*get)(const char *) = (void *(*)(const char *))eglGetProcAddress;
    if (!look_init(get)) { printf("look: %s\n", look_error()); return 1; }
    if (!pgl_init(get)) { printf("modes: %s\n", pgl_error()); return 1; }
    GLuint t; glActiveTexture(GL_TEXTURE0); glGenTextures(1, &t); glBindTexture(GL_TEXTURE_2D, t); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, W, H, 0, GL_RGBA, GL_UNSIGNED_BYTE, NULL);
    glGenFramebuffers(1, &fb); glBindFramebuffer(GL_FRAMEBUFFER, fb); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, t, 0);
    static uint32_t px[192 * 384];
    if (!strcmp(argv[1], "ramp")) {
        for (int v = 0; v < 256; v += 15) {
            for (int i = 0; i < 342 * 192; i++) px[i] = 0xff000000u | (uint32_t)(v * 0x10101);
            unsigned s = look_pixels(px, 342, 192, 0); look_draw(LOOK_LCD, s, 342, 192, fb, W, H, 0); rd(); shrink(342);
            double m = 0; for (int i = 0; i < 342 * 192 * 3; i++) m += small[i] * small[i]; m = sqrt(m / (342 * 192 * 3));
            printf("grey %3d -> %5.1f (x%.2f), channels at full %.1f%%\n", v, m, v ? m / v : 0, clip * 100);
        }
        return 0;
    }
    int full = !strcmp(argv[1], "full"); FILE *o = full ? NULL : fopen(argv[1], "wb"); if (!full && !o) return 3;
    static const pgl_opts LI = { 1, 1, 0 }, ALL = { 1, 1, 0 }; int first = 1;
    for (int k = full ? 3 : 2; k < argc; k++) {
        if (!load(argv[k])) { printf("%s: can't read\n", argv[k]); continue; }
        int gw = F_.w, r; unsigned s, to; float cl[5]; static uint8_t keep[5][384 * 192 * 3]; size_t N = (size_t)gw * 192 * 3;
        for (int i = 0; i < gw * 192; i++) { px[i] = F_.pic[i]; for (int c = 0; c < 3; c++) keep[0][i * 3 + c] = (uint8_t)(F_.pic[i] >> (8 * c)); }
        cl[0] = 0;
        to = look_target(W, H, &s); r = pgl_draw(&F_, &LI, to, W, H, 0, first ? 10.f : 3600.f); first = 0;     /* the clock wraps to 10 s again */
        char ab[300]; snprintf(ab, sizeof ab, "%s", pgl_about());
        look_draw(LOOK_LCD, s, gw, 192, fb, W, H, 0); rd(); if (full) ppm(argv[2], "light_lcd"); shrink(gw); memcpy(keep[3], small, N); cl[3] = clip;
        pgl_draw(&F_, &LI, fb, W, H, 0, 0.f); rd(); if (full) ppm(argv[2], "light"); shrink(gw); memcpy(keep[1], small, N); cl[1] = clip;
        s = look_pixels(px, gw, 192, 0); look_draw(LOOK_LCD, s, gw, 192, fb, W, H, 0); rd(); if (full) ppm(argv[2], "plain_lcd"); shrink(gw); memcpy(keep[2], small, N); cl[2] = clip;
        if (full) { for (int y = 0; y < H; y++) for (int q = 0; q < W; q++) memcpy(a + ((size_t)y * W + q) * 4, F_.pic + (int)((y + .5) * 192 / H) * gw + (int)((q + .5) * gw / W), 4); ppm(argv[2], "plain"); printf("%s\n", ab); continue; }
        pgl_draw(&F_, &ALL, fb, W, H, 0, 0.f); rd(); shrink(gw); memcpy(keep[4], small, N); cl[4] = clip;
        const char *nm = strrchr(argv[k], '/'); nm = nm ? nm + 1 : argv[k]; int ol = F_.cap && F_.cap->valid ? F_.cap->out_l : 0, or_ = F_.cap && F_.cap->valid ? F_.cap->out_r : 0;
        int hd[4] = { gw, r, ol, or_ }; char name[32] = {0}; snprintf(name, sizeof name, "%.*s", (int)strcspn(nm, "."), nm);
        fwrite(name, 32, 1, o); fwrite(hd, sizeof hd, 1, o); fwrite(cl, sizeof cl, 1, o); fwrite(ab, 300, 1, o); for (int i = 0; i < 5; i++) fwrite(keep[i], N, 1, o);
        GLenum e = glGetError(); if (e) printf("%s GL error %x\n", name, e);
    }
    if (o) fclose(o);
    return 0;
}
