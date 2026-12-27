/* HD-2D LIGHT over frames in a row (tests/gfx/steady.py): each frame's lights, in the room's own place, as the renderer has them.
 * Includes the renderer to read what it keeps. steady FILE.frm... : a line a light, "frame kind x y strength screenx" */
#define main gltest_main
#include "gltest.c"
#undef main
#include "por_gl.c"
int main(int argc, char **argv)
{
    PFNEGLGETPLATFORMDISPLAYEXTPROC gp = (PFNEGLGETPLATFORMDISPLAYEXTPROC)eglGetProcAddress("eglGetPlatformDisplayEXT");
    EGLDisplay d = gp(EGL_PLATFORM_SURFACELESS_MESA, EGL_DEFAULT_DISPLAY, NULL); EGLint n; EGLConfig cf;
    eglInitialize(d, NULL, NULL); eglBindAPI(EGL_OPENGL_ES_API);
    EGLint ca[] = { EGL_RENDERABLE_TYPE, EGL_OPENGL_ES3_BIT, EGL_SURFACE_TYPE, 0, EGL_NONE }, xa[] = { EGL_CONTEXT_MAJOR_VERSION, 3, EGL_CONTEXT_MINOR_VERSION, 0, EGL_NONE };
    eglChooseConfig(d, ca, &cf, 1, &n); EGLContext x = eglCreateContext(d, cf, EGL_NO_CONTEXT, xa); eglMakeCurrent(d, EGL_NO_SURFACE, EGL_NO_SURFACE, x);
    if (!pgl_init((void *(*)(const char *))eglGetProcAddress)) { printf("init: %s\n", pgl_error()); return 1; }
    GLuint fb = target(342, 192); pgl_opts o = opts("light");
    for (int a = 1; a < argc; a++) {
        if (!load(argv[a])) { printf("%s: can't read\n", argv[a]); return 1; }
        int r = pgl_draw(&F_, &o, fb, F_.w, 192, 0, a == 1 ? 10.f : 1.f / 60.f); const por_cap *c = F_.cap;
        float cx = c ? (float)c->camx / 4096.f : 0, cy = c ? (float)c->camy / 4096.f : 0;
        printf("%d cam %.2f %.2f %d %u\n", a - 1, cx, cy, r == 2 ? c->npoly : -1, c ? c->room & 0xffffff : 0);
        if (getenv("STEADY_LOG")) { int z = 0; for (int i = 0; c && i < c->npoly; i++) z += (c->poly[i].attr >> 24 & 63) == 13; printf("# %d %s lamp polys %d\n", a - 1, pgl_about(), z); }
        for (int i = 0; i < nlamp; i++) printf("%d lamp %.2f %.2f %.3f %.1f\n", a - 1, lampx[i] + cx, lampy[i] + cy, lampk[i], lampx[i]);
        for (int i = 0; i < NL - 7; i++) if (FX[i].e > .02f) printf("%d fx %.2f %.2f %.3f %.1f\n", a - 1, FX[i].x + cx, FX[i].y + cy, FX[i].e, FX[i].x);
    }
    return 0;
}
