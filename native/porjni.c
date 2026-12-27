/* Portrait of Ruin Dual: the JNI layer over SeedlessDS-Core.
 *
 * The core runs its own loop: Native.run() blocks on the emulation thread
 * (nds_load_rom) until Native.quit(). Everything else is safe from the UI
 * thread: input, the latest finished screens, RAM reads for the Link page,
 * pause, save states (handled by the core at its next frame boundary).
 *
 * Package com.jack.pordual, class Native. */
#include <jni.h>
#include <android/log.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#include "seedlessds/nds.h"
#include "gpu/gpu2d/wide.h"
#include "ra.h"

void por_gfx_live(int live);   /* gfxjni.c: the graphics modes' frames, only while a game is up */

#define TAG "PorDual"
#define J(name) Java_com_jack_pordual_Native_##name

static nds_t *N;
static uint32_t top_px[256 * 192], bot_px[256 * 192];
static uint32_t api_level;

/* A game ends (QUIT TO TITLE) with the core tearing itself down on its own thread
 * (mirror_fatal_reset_longjmp): the main RAM unmapped, the video context's picture
 * pages freed, its mutex and condition variable destroyed (gpu2d_worker_shutdown).
 * Only nds_create builds the video context again (video_out_gl_context_init), and
 * SeedlessDS calls it before every game (attachSurface). Until 0.17 it was called
 * once a process here, so the second game in a process (CONTINUE or START GAME after
 * QUIT TO TITLE) locked the destroyed mutex at its first frame: bionic aborts
 * ("FORTIFY: pthread_mutex_lock called on a destroyed mutex", a crash report from
 * 0.16). Now every game after the first gets nds_create first.
 * live: a game is up and its RAM and pictures may be read. quit clears it under
 * live_lock before asking the core to stop, so no frame or RAM read from the UI or
 * the Link page's thread is under way when the teardown starts, and none starts
 * after. */
static int ran;
static int live;
static pthread_mutex_t live_lock = PTHREAD_MUTEX_INITIALIZER;

static void set_live(int v)
{
    pthread_mutex_lock(&live_lock);
    live = v;
    pthread_mutex_unlock(&live_lock);
}

JNIEXPORT jboolean JNICALL J(init)(JNIEnv *env, jclass c, jstring root, jint api)
{
    (void)c;
    if (N) return JNI_TRUE;
    const char *r = (*env)->GetStringUTFChars(env, root, NULL);
    if (!r) return JNI_FALSE;
    setenv("SEEDLESS_ROOT", r, 1);
    (*env)->ReleaseStringUTFChars(env, root, r);
    api_level = (uint32_t)api;
    N = nds_create(NULL, api_level, 1);
    __android_log_print(ANDROID_LOG_INFO, TAG, "core %s", N ? nds_version_string() : "failed");
    return N ? JNI_TRUE : JNI_FALSE;
}

/* Blocks until quit. slot >= 0 loads that state slot once the game is up. */
JNIEXPORT jboolean JNICALL J(run)(JNIEnv *env, jclass c, jstring rom, jint slot, jlong config)
{
    (void)c;
    if (!N) return JNI_FALSE;
    if (ran) {
        N = nds_create(NULL, api_level, 1);   /* the video context the last game's quit destroyed */
        __android_log_print(ANDROID_LOG_INFO, TAG, "core created again for a new game");
        if (!N) return JNI_FALSE;
    }
    const char *p = (*env)->GetStringUTFChars(env, rom, NULL);
    if (!p) return JNI_FALSE;
    nds_rom_open_t o;
    memset(&o, 0, sizeof o);
    o.path = p;
    o.config_bits = (uint64_t)config;
    o.state_slot = slot;
    ran = 1;
    { extern void por_rewind_release(void); por_rewind_release(); }   /* nothing of the last game's REWIND */
    set_live(1);
    por_ra_live(1);   /* RetroAchievements (0.28) looks at each frame from the core's frame boundary */
    por_gfx_live(1);
    int ok = nds_load_rom(N, &o);
    por_gfx_live(0);
    por_ra_live(0);
    set_live(0);
    (*env)->ReleaseStringUTFChars(env, rom, p);
    return ok ? JNI_TRUE : JNI_FALSE;
}

JNIEXPORT void JNICALL J(quit)(JNIEnv *env, jclass c)
{
    (void)env; (void)c;
    if (!N) return;
    set_live(0);
    por_gfx_live(0);
    por_ra_live(0);   /* waits for a frame rc_client is looking at; none after, before the RAM goes */
    nds_quit(N);
}

JNIEXPORT void JNICALL J(pause)(JNIEnv *env, jclass c, jboolean p)
{
    (void)env; (void)c;
    if (N) nds_pause(N, p ? 1 : 0);
}

JNIEXPORT void JNICALL J(applyConfig)(JNIEnv *env, jclass c, jlong bits)
{
    (void)env; (void)c;
    if (N) nds_apply_config(N, (uint64_t)bits);
}

/* REWIND (0.24, core/rewind.c): the setting (a state every `every` frames, the history's budget in MB), the
 * key or combo held, and its numbers (12: states held, KB, a state's bytes, the last take's us, the mean us, the
 * mean step's bytes, the budget, on, the last step: 1 back, 0 at the oldest, -1 nothing kept; rewinding, steps,
 * takes). The core acts on them at its next frame boundary. */
extern void por_rewind_set(int on, int every, int mb);
extern void por_rewind_hold(int held);
extern void por_rewind_info(int *o);

JNIEXPORT void JNICALL J(rewind)(JNIEnv *env, jclass c, jboolean on, jint every, jint mb)
{
    (void)env; (void)c;
    por_rewind_set(on ? 1 : 0, every, mb);
}

JNIEXPORT void JNICALL J(rewindHold)(JNIEnv *env, jclass c, jboolean held)
{
    (void)env; (void)c;
    por_rewind_hold(held ? 1 : 0);
}

JNIEXPORT void JNICALL J(rewindInfo)(JNIEnv *env, jclass c, jintArray out)
{
    (void)c;
    int o[12];
    por_rewind_info(o);
    jsize n = (*env)->GetArrayLength(env, out);
    (*env)->SetIntArrayRegion(env, out, 0, n < 12 ? n : 12, (const jint *)o);
}

JNIEXPORT void JNICALL J(volume)(JNIEnv *env, jclass c, jint v)
{
    (void)env; (void)c;
    if (N) nds_audio_volume(N, v);
}

/* keys: bit 0 up, 1 down, 2 left, 3 right, 4 A, 5 B, 6 X, 7 Y, 8 L, 9 R,
 * 10 start, 11 select. Touch in DS pixels on the lower screen. */
JNIEXPORT void JNICALL J(input)(JNIEnv *env, jclass c, jint keys, jboolean touch, jint x, jint y)
{
    (void)env; (void)c;
    if (!N) return;
    nds_input_t in;
    memset(&in, 0, sizeof in);
    in.keys = (uint32_t)keys & 0xfffu;
    in.touch_down = touch ? 1 : 0;
    in.touch_x = x < 0 ? 0 : x > 255 ? 255 : x;
    in.touch_y = y < 0 ? 0 : y > 191 ? 191 : y;
    nds_input_set(N, &in);
}

JNIEXPORT void JNICALL J(wide)(JNIEnv *env, jclass c, jint extra, jint screen)
{
    (void)env; (void)c;
    por_wide_set(extra);
    por_wide_set_screen(screen);
}

JNIEXPORT void JNICALL J(border)(JNIEnv *env, jclass c, jint style)
{
    (void)env; (void)c;
    por_wide_set_border(style);
}

#ifdef POR_DEV
/* DEV build only (the dev APK, docs/roomscan.md): GOD and PHASE (core cheats/engine.c, applied at
 * the next frame boundary). Not in the release library. */
JNIEXPORT void JNICALL J(dev)(JNIEnv *env, jclass c, jboolean god, jboolean phase)
{
    (void)env; (void)c;
    extern void por_dev_set(int god, int phase);
    por_dev_set(god ? 1 : 0, phase ? 1 : 0);
}
#endif

/* The latest finished screens. game: the play screen (DS lower), wide when
 * wide is on and drawn, else 256 wide; other: the DS upper screen, 256x192.
 * info[0] = the game picture's width, info[1] its shift (room edges).
 * Returns the core's frame counter. */
JNIEXPORT jint JNICALL J(frame)(JNIEnv *env, jclass c, jintArray game, jintArray other, jintArray info)
{
    (void)c;
    if (!N) return 0;
    pthread_mutex_lock(&live_lock);
    if (!live) { pthread_mutex_unlock(&live_lock); return 0; }
    nds_screens_rgba(N, top_px, bot_px);
    pthread_mutex_unlock(&live_lock);
    int w = 0, h = 0;
    uint32_t seq = 0;
    const uint32_t *wide = por_wide_frame(&w, &h, &seq);
    jsize cap = (*env)->GetArrayLength(env, game);
    if (wide && w > 256 && h == 192 && cap >= w * 192) {
        (*env)->SetIntArrayRegion(env, game, 0, w * 192, (const jint *)wide);
    } else {
        w = 256;
        (*env)->SetIntArrayRegion(env, game, 0, 256 * 192, (const jint *)bot_px);
    }
    (*env)->SetIntArrayRegion(env, other, 0, 256 * 192, (const jint *)top_px);
    /* info[1]: at a room's end the wide picture is drawn from a moved view;
     * picture column x is DS screen column x - extra + info[1].
     * info[2] (0.48): the HUD's move; in its corner (gpu2d/wide.h POR_HUD_ROWS x POR_HUD_COLS) picture column x is
     * DS screen column x - extra - info[2] */
    jint iv[3] = { w, w > 256 ? por_wide_frame_shift() : 0, w > 256 ? por_wide_frame_hud() : 0 };
    jsize n = (*env)->GetArrayLength(env, info);
    (*env)->SetIntArrayRegion(env, info, 0, n >= 3 ? 3 : n >= 2 ? 2 : 1, iv);
    nds_frame_info_t fi;
    nds_frame_info(N, &fi);
    return (jint)fi.frame_counter;
}

/* Main RAM (0x02000000-0x023FFFFF) for the Link page. */
JNIEXPORT jbyteArray JNICALL J(ram)(JNIEnv *env, jclass c, jint addr, jint len)
{
    (void)c;
    uint32_t a = (uint32_t)addr;
    if (!N || len <= 0 || len > 0x100000 || a < 0x02000000u || a + (uint32_t)len > 0x02400000u)
        return (*env)->NewByteArray(env, 0);
    jbyteArray out = (*env)->NewByteArray(env, len);
    if (!out) return out;
    pthread_mutex_lock(&live_lock);
    uint8_t *ram = live ? (uint8_t *)nds_main_ram(N) : NULL;
    if (ram) (*env)->SetByteArrayRegion(env, out, 0, len, (const jbyte *)(ram + (a - 0x02000000u)));
    pthread_mutex_unlock(&live_lock);
    if (!ram) { (*env)->DeleteLocalRef(env, out); return (*env)->NewByteArray(env, 0); }
    return out;
}

JNIEXPORT void JNICALL J(stateSave)(JNIEnv *env, jclass c, jint slot)
{
    (void)env; (void)c;
    if (N) nds_state_save(N, slot);
}

JNIEXPORT void JNICALL J(stateLoad)(JNIEnv *env, jclass c, jint slot)
{
    (void)env; (void)c;
    if (N) nds_state_load(N, slot);
}

JNIEXPORT jboolean JNICALL J(stateBusy)(JNIEnv *env, jclass c)
{
    (void)env; (void)c;
    return (N && nds_state_saving(N)) ? JNI_TRUE : JNI_FALSE;
}

/* A slot's picture: the play screen saved with the state, RGBA 256x192.
 * Returns false when the slot is empty. */
JNIEXPORT jboolean JNICALL J(stateShot)(JNIEnv *env, jclass c, jint slot, jintArray out)
{
    (void)c;
    if (!N) return JNI_FALSE;
    static uint16_t t16[256 * 192], b16[256 * 192];
    static uint32_t px[256 * 192];
    int r = nds_snapshot_slot(N, slot, t16, b16);
    if (r != 0 && r != -2) return JNI_FALSE;
    /* RGB565 (red on top), as SeedlessDS's own snapshot_to_rgba reads it */
    for (int i = 0; i < 256 * 192; i++) {
        uint32_t v = b16[i];
        px[i] = ((v << 5) & 0xfc00u) | ((v & 0x1fu) << 19) | ((v >> 8) & 0xf8u) | 0xff000000u;
    }
    (*env)->SetIntArrayRegion(env, out, 0, 256 * 192, (const jint *)px);
    return JNI_TRUE;
}
