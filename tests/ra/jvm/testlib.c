/* tests/ra/jvm: the core's side of RetroAchievements, standing in, for a PC build of native/rajni.c + ra.c +
 * rcheevos that the PC's JVM loads as libpordual.so. The app's Ra.java and Native.java run over it unchanged.
 *  - the two hook pointers the core's patch defines (frontend/input.c, core/state.c);
 *  - main RAM, 4 MiB, which the test pokes;
 *  - RaJniTest's helpers: the server's address, rc_client's clock in frames, live, frames run, pokes, and (0.31)
 *    a save state's write or load. */
#include <jni.h>
#include <stdint.h>
#include <string.h>

#include "ra.h"

void (*por_ra_frame_hook)(void *machine);
void (*por_ra_state_hook)(int load, const char *path, const char *name);

static uint8_t ram[0x400000];
void *nds_main_ram(void *nds) { (void)nds; return ram; }

#define T(name) Java_com_jack_pordual_RaJniTest_##name

JNIEXPORT void JNICALL T(host)(JNIEnv *env, jclass c, jstring url)
{
    (void)c;
    const char *u = (*env)->GetStringUTFChars(env, url, NULL);
    por_ra_set_host(u);
    (*env)->ReleaseStringUTFChars(env, url, u);
}

JNIEXPORT void JNICALL T(clock)(JNIEnv *env, jclass c, jboolean frames) { (void)env; (void)c; por_ra_frame_clock(frames ? 1 : 0); }
JNIEXPORT void JNICALL T(live)(JNIEnv *env, jclass c, jboolean on) { (void)env; (void)c; por_ra_live(on ? 1 : 0); }
JNIEXPORT jint JNICALL T(pending)(JNIEnv *env, jclass c) { (void)env; (void)c; return por_ra_pending(); }

/* n frame boundaries, as the core's input_poll_and_pause calls the hook */
JNIEXPORT void JNICALL T(frames)(JNIEnv *env, jclass c, jint n)
{
    (void)env; (void)c;
    for (int i = 0; i < n; i++) if (por_ra_frame_hook) por_ra_frame_hook(ram);
}

/* 0.31: a save state written (load 0) or loaded (1) at an absolute path, as core/state.c calls the hook after
   the machine; the progress goes beside it as <path>.ra */
JNIEXPORT void JNICALL T(state)(JNIEnv *env, jclass c, jboolean load, jstring path)
{
    (void)c;
    const char *p = (*env)->GetStringUTFChars(env, path, NULL);
    if (por_ra_state_hook) por_ra_state_hook(load ? 1 : 0, p, NULL);
    (*env)->ReleaseStringUTFChars(env, path, p);
}

/* RA address (main RAM offset) */
JNIEXPORT void JNICALL T(poke)(JNIEnv *env, jclass c, jint addr, jbyteArray b)
{
    (void)c;
    jsize n = (*env)->GetArrayLength(env, b);
    if (addr < 0 || addr + n > (jint)sizeof ram) return;
    (*env)->GetByteArrayRegion(env, b, 0, n, (jbyte *)(ram + addr));
}
