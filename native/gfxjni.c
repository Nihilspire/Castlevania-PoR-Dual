/* Portrait of Ruin Dual 0.66: the graphics modes' and SCREEN LOOK's JNI (Gfx.java's thread, which holds the GL context).
 * gfx/por_gl.c draws a frame of porcap.h, gfx/look.c the look over a finished picture; everything of GL is looked up by name, so nothing new is linked. */
#include <jni.h>
#include <android/log.h>
#include <dlfcn.h>
#include <GLES3/gl3.h>
#include "porcap.h"
#include "gfx/por_gl.h"
#include "gfx/look.h"

#define J(name) Java_com_jack_pordual_Native_##name

static void *lib3, *libegl;
static void *(*egl_get)(const char *);
static uint32_t seen = ~0u;
static int wanted;
static __typeof__(glFinish) *f_finish;
static __typeof__(glColorMask) *f_mask;
static __typeof__(glClearColor) *f_color;
static __typeof__(glClear) *f_clear;
static __typeof__(glGetString) *f_string;

static void *get(const char *n)
{
    void *p = lib3 ? dlsym(lib3, n) : NULL;
    return p ? p : egl_get ? egl_get(n) : NULL;
}

/* the core hands over its frames' layers, or doesn't (no cost then). The quit in porjni.c turns it off first. */
void por_gfx_live(int live) { por_cap_set(live && wanted); }

JNIEXPORT void JNICALL J(gfxCapture)(JNIEnv *env, jclass c, jboolean on)
{
    (void)env; (void)c;
    if (wanted == (on ? 1 : 0) && por_cap_on == wanted) return;
    wanted = on ? 1 : 0;
    por_cap_set(wanted);
}

/* A context is current. NULL: ready for a look; else why it can't draw. */
JNIEXPORT jstring JNICALL J(gfxInit)(JNIEnv *env, jclass c)
{
    (void)c;
    if (!lib3) lib3 = dlopen("libGLESv3.so", RTLD_NOW);
    if (!lib3) lib3 = dlopen("libGLESv2.so", RTLD_NOW);
    if (!libegl) libegl = dlopen("libEGL.so", RTLD_NOW);
    if (libegl) egl_get = (void *(*)(const char *))dlsym(libegl, "eglGetProcAddress");
    f_finish = (__typeof__(f_finish))get("glFinish"); f_mask = (__typeof__(f_mask))get("glColorMask");
    f_color = (__typeof__(f_color))get("glClearColor"); f_clear = (__typeof__(f_clear))get("glClear");
    f_string = (__typeof__(f_string))get("glGetString");
    seen = ~0u;
    if (!f_finish || !f_mask || !f_color || !f_clear || !f_string) return (*env)->NewStringUTF(env, "no OpenGL ES 3");
    const char *who = (const char *)f_string(GL_RENDERER);
    int ok = look_init(get);
    __android_log_print(ok ? ANDROID_LOG_INFO : ANDROID_LOG_ERROR, "PorDual", "graphics on %s: %s", who ? who : "?", ok ? "ready" : look_error());
    return ok ? NULL : (*env)->NewStringUTF(env, look_error());
}

/* The modes' own shaders and pictures, made when the first mode is turned on. NULL: ready; else why not. */
JNIEXPORT jstring JNICALL J(gfxModes)(JNIEnv *env, jclass c)
{
    (void)c;
    int ok = pgl_init(get);
    __android_log_print(ok ? ANDROID_LOG_INFO : ANDROID_LOG_ERROR, "PorDual", "graphics modes: %s", ok ? "ready" : pgl_error());
    return ok ? NULL : (*env)->NewStringUTF(env, pgl_error());
}

/* opaque whatever was blended, and finished: the picture goes to the view without a fence */
static void done(void)
{
    f_mask(0, 0, 0, 1); f_color(0, 0, 0, 1); f_clear(GL_COLOR_BUFFER_BIT); f_mask(1, 1, 1, 1);
    f_finish();
}

/* SCREEN LOOK over finished pixels (pw x 192, 0xAABBGGRR) into the window's surface, w x h. */
JNIEXPORT jboolean JNICALL J(gfxLook)(JNIEnv *env, jclass c, jint look, jintArray px, jint pw, jboolean smooth, jint w, jint h)
{
    (void)c;
    if (pw < 1 || (*env)->GetArrayLength(env, px) < pw * 192) return 0;
    jint *p = (*env)->GetIntArrayElements(env, px, NULL);
    if (!p) return 0;
    unsigned t = look_pixels((const uint32_t *)p, pw, 192, smooth);
    (*env)->ReleaseIntArrayElements(env, px, p, JNI_ABORT);
    look_draw(look, t, pw, 192, 0, w, h, 1);
    done();
    return 1;
}

/* The newest frame into the window's surface (w x h), if it's newer than the last one (or `again`) and pw wide.
 * modes: bit 0 sharp, 1 light; look: SCREEN LOOK over it (0 none). 0 nothing drawn (none newer, another width), 1 or 2 pgl_draw's,
 * -1 it can't draw this one. */
JNIEXPORT jint JNICALL J(gfxDraw)(JNIEnv *env, jclass c, jint modes, jint look, jint pw, jint w, jint h, jfloat dt, jboolean again)
{
    (void)env; (void)c;
    const por_frm *f = por_cap_acquire(again ? ~0u : seen);
    if (!f) return 0;
    int r = 0;
    if (f->w == pw) {
        pgl_opts o = { modes & 1, modes >> 1 & 1, 0 };      /* 3D VIEW is benched (por_gl.c PGL_VIEW3) */
        seen = f->seq;
        if (!look) r = pgl_draw(f, &o, 0, w, h, 1, dt);
        else {          /* at 1080 rows at most, then the look at the screen's own size */
            int H = h > 1080 ? 1080 : h, W = h > 1080 ? (int)((float)w * 1080.f / (float)h + .5f) : w; unsigned t;
            unsigned fb = look_target(W, H, &t);
            r = pgl_draw(f, &o, fb, W, H, 0, dt);
            if (r) look_draw(look, t, pw, 192, 0, w, h, 1);
        }
        if (!r) r = -1;
    }
    por_cap_release();
    if (r > 0) done();
    return r;
}

JNIEXPORT void JNICALL J(gfxGone)(JNIEnv *env, jclass c)
{
    (void)env; (void)c;
    pgl_gone();
    look_gone();
}
