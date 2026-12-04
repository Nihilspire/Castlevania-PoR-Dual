/* Host (PC, aarch64 under qemu) stand-ins for the Android-only pieces the
 * SeedlessDS core links against: OpenSL ES audio, GLES presentation, the
 * Android log, archive support, Wi-Fi and local multiplayer.
 *
 * Only for the desktop driver (drive.c). The Android build links the real
 * libraries. Everything here is a no-op that reports "not available". */
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

/* ---- Android log ---- */
int __android_log_print(int prio, const char *tag, const char *fmt, ...)
{
    static int on = -1;
    if (on < 0) on = getenv("SEEDLESS_LOG") != NULL;
    if (!on) return 0;
    va_list ap;
    va_start(ap, fmt);
    fprintf(stderr, "[%d %s] ", prio, tag ? tag : "");
    vfprintf(stderr, fmt, ap);
    fputc('\n', stderr);
    va_end(ap);
    return 0;
}

/* ---- OpenSL ES: a silent engine. The core calls straight through the
 * interface tables without checking results, so every object answers.
 * Objects: Realize (slot 0), GetInterface (slot 3). Engine interface:
 * CreateAudioPlayer (slot 2), CreateOutputMix (slot 7). Buffer queue:
 * Enqueue (0), Clear (1), RegisterCallback (3). Play/record: Set*State (0). */
static const char iid_names[6];
const void *SL_IID_ANDROIDSIMPLEBUFFERQUEUE = &iid_names[0], *SL_IID_BUFFERQUEUE = &iid_names[1],
           *SL_IID_ENGINE = &iid_names[2], *SL_IID_PLAY = &iid_names[3],
           *SL_IID_RECORD = &iid_names[4], *SL_IID_VOLUME = &iid_names[5];

typedef struct fake_sl { void **vt; } fake_sl_t;
static uint32_t sl_ok(void) { return 0; }
static uint32_t sl_get_interface(fake_sl_t *self, const void *iid, void **out);
static uint32_t sl_create_object(void *self, void **out);
static uint32_t sl_create_object2(void *self, void **out);
static void *obj_vt[16], *engine_vt[16], *queue_vt[16], *plain_vt[16];
static fake_sl_t engine_itf = {engine_vt}, queue_itf = {queue_vt}, plain_itf = {plain_vt};
static fake_sl_t objects[16];
static int object_count;

static fake_sl_t *new_object(void)
{
    fake_sl_t *o = &objects[object_count < 15 ? object_count++ : 15];
    o->vt = obj_vt;
    return o;
}

static void sl_init(void)
{
    static int done;
    if (done) return;
    done = 1;
    for (int i = 0; i < 16; i++)
        obj_vt[i] = engine_vt[i] = queue_vt[i] = plain_vt[i] = (void *)sl_ok;
    obj_vt[3] = (void *)sl_get_interface;
    engine_vt[2] = (void *)sl_create_object;   /* CreateAudioPlayer(self, &player, ...) */
    engine_vt[3] = (void *)sl_create_object;   /* CreateAudioRecorder(self, &rec, ...) */
    engine_vt[7] = (void *)sl_create_object2;  /* CreateOutputMix(self, &mix, ...) */
}

static uint32_t sl_get_interface(fake_sl_t *self, const void *iid, void **out)
{
    (void)self;
    if (iid == SL_IID_ENGINE) *out = &engine_itf;
    else if (iid == SL_IID_BUFFERQUEUE || iid == SL_IID_ANDROIDSIMPLEBUFFERQUEUE) *out = &queue_itf;
    else *out = &plain_itf;
    return 0;
}

static uint32_t sl_create_object(void *self, void **out) { (void)self; *out = new_object(); return 0; }
static uint32_t sl_create_object2(void *self, void **out) { (void)self; *out = new_object(); return 0; }

uint32_t slCreateEngine(void **engine, uint32_t n, const void *opts, uint32_t m,
                        const void *ids, const void *req)
{
    (void)n; (void)opts; (void)m; (void)ids; (void)req;
    sl_init();
    *engine = new_object();
    return 0;
}

/* ---- Audio feed (platform/android/audio.c); the core clears 0x1e038 bytes ---- */
unsigned char platform_audio_state[0x40000] __attribute__((aligned(64)));
int platform_audio_output_feed_frame(void *spu) { (void)spu; return 0; }

/* ---- GLES 2: no context on the desktop; nothing is drawn through GL ---- */
#define GLSTUB(name) unsigned name(void) { return 0; }
GLSTUB(glActiveTexture) GLSTUB(glAttachShader) GLSTUB(glBindFramebuffer)
GLSTUB(glBindTexture) GLSTUB(glCompileShader) GLSTUB(glDeleteFramebuffers)
GLSTUB(glDeleteProgram) GLSTUB(glDeleteShader) GLSTUB(glDeleteTextures)
GLSTUB(glDetachShader) GLSTUB(glDrawArrays) GLSTUB(glEnableVertexAttribArray)
GLSTUB(glFinish) GLSTUB(glFramebufferTexture2D) GLSTUB(glGenFramebuffers)
GLSTUB(glGenTextures) GLSTUB(glGetShaderInfoLog) GLSTUB(glGetShaderiv)
GLSTUB(glLinkProgram) GLSTUB(glShaderSource) GLSTUB(glTexImage2D)
GLSTUB(glTexParameteri) GLSTUB(glTexSubImage2D) GLSTUB(glUniform1f)
GLSTUB(glUniform1i) GLSTUB(glUniform2f) GLSTUB(glUniform4f) GLSTUB(glUseProgram)
GLSTUB(glVertexAttribPointer) GLSTUB(glViewport) GLSTUB(glClear)
unsigned glCheckFramebufferStatus(void) { return 0x8CD5; /* GL_FRAMEBUFFER_COMPLETE */ }
unsigned glCreateProgram(void) { return 1; }
unsigned glCreateShader(void) { return 1; }
int glGetAttribLocation(void) { return 0; }
int glGetUniformLocation(void) { return 0; }
