/* Portrait of Ruin Dual 0.66: the graphics modes (por_gl.h). docs/gfx-modes.md has the whole picture.
 *
 * A frame's polygons are sorted into slots from the back to the front: the sky, then for each room layer what stands
 * behind it (scenery in perspective, things) and the layer itself, then what stands in front of all, then the HUD's 3D
 * pieces. Each slot is drawn once at the DS's own size into a 512 x 272 picture; the slots are then put together at
 * the screen's size: straight on, or as sheets with depth under a camera. */
#include <math.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <GLES3/gl3.h>
#include "por_gl.h"
#include "glsl.h"

#define FUNCS(X) X(ActiveTexture) X(AttachShader) X(BindAttribLocation) X(BindBuffer) X(BindFramebuffer) X(BindRenderbuffer) \
    X(BindTexture) X(BindVertexArray) X(BlendFunc) X(BlendFuncSeparate) X(BufferData) X(CheckFramebufferStatus) X(Clear) X(ClearColor) \
    X(ClearStencil) X(ColorMask) X(CompileShader) X(CreateProgram) X(CreateShader) X(DeleteShader) X(DepthFunc) X(DepthMask) X(Disable) \
    X(DrawArrays) X(DrawBuffers) X(DrawElements) X(Enable) X(EnableVertexAttribArray) X(FramebufferRenderbuffer) \
    X(FramebufferTexture2D) X(GenBuffers) X(GenFramebuffers) X(GenRenderbuffers) X(GenTextures) X(DeleteTextures) X(DeleteRenderbuffers) \
    X(GenVertexArrays) X(GetError) X(GetProgramInfoLog) X(GetProgramiv) X(GetShaderInfoLog) X(GetShaderiv) X(GetUniformLocation) X(InvalidateFramebuffer) \
    X(LinkProgram) X(PixelStorei) X(RenderbufferStorage) X(ShaderSource) X(StencilFunc) X(StencilOp) X(TexImage2D) X(TexParameteri) \
    X(TexSubImage2D) X(Uniform1f) X(Uniform1fv) X(Uniform1i) X(Uniform2f) X(Uniform3f) X(Uniform3fv) X(Uniform4f) X(Uniform4fv) \
    X(Uniform4i) X(UniformMatrix3fv) X(UseProgram) X(VertexAttribIPointer) X(VertexAttribPointer) X(Viewport)
#define X(n) static __typeof__(gl##n) *p_##n;
FUNCS(X)
#undef X
#define gl(n) p_##n

/* 3D VIEW (tilt, low) is benched (since 0.66): its code stays, but with 0 here the view
 * asked for is ignored, its shaders aren't compiled and the pictures are only as high as the screen. */
#ifndef PGL_VIEW3
#define PGL_VIEW3 0
#endif
#define NL 10               /* lights at once (uL in shaders.glsl): 7 lamps, 3 effects */
#define TW 512              /* the picture (352 at most) and M0 columns each side */
#define M0 80
#if PGL_VIEW3
#define V0 48               /* rows over the picture's top, */
#define TH 272              /* and 32 under its bottom: what the 3D view's cameras see there */
#else
#define V0 0
#define TH 192
#endif
#define STR_(x) #x
#define STR(x) STR_(x)
#define NSLOT 17
#define HUD 15
#define PAGE 16             /* the core's own picture, or a 2D overlay */
#define MAXV (CAP_POLYS * 6 + 600)

enum { P_POLY, P_HI, P_HIL, P_FACE, P_FACEL, P_WALL, P_WALLL, P_NORM, P_THICK, P_BLUR, P_BRIGHT, P_FIN, P_FINL, P_DUST, NPROG };
enum { U_M, U_VW, U_VWc, U_P, U_Vram, U_Pal, U_Rot, U_Cam, U_Flat, U_Flip, U_Rect, U_Z, U_Xf, U_NL, U_L, U_LC, U_Amb, U_KC, U_FogC, U_Key, U_Fog,
       U_Noise, U_C, U_Mt, U_N, U_S1, U_S2, U_Refl, U_Lay, U_ShOff, U_Soft, U_B, U_Cells, U_Dir, U_Th, U_Runs, U_Step, U_Sig, U_Cut, U_B1,
       U_B2, U_Shaft, U_Time, U_Dust, U_Scroll, U_DustC, U_ReflY, U_Rows, NUNI };
static const char *const UN[NUNI] = { "uM", "uVW", "uVWc", "uP", "uVram", "uPal", "uRot", "uCam", "uFlat", "uFlip", "uRect", "uZ", "uXf", "uNL", "uL",
    "uLC", "uAmb", "uKC", "uFogC", "uKey", "uFog", "uNoise", "uC", "uMt", "uN", "uS1", "uS2", "uRefl", "uLay", "uShOff", "uSoft", "uB",
    "uCells", "uDir", "uTh", "uRuns", "uStep", "uSig", "uCut", "uB1", "uB2", "uShaft", "uTime", "uDust", "uScroll", "uDustC", "uReflY", "uRows" };
static GLuint prog[NPROG]; static GLint loc[NPROG][NUNI]; static int cur;
static char err[1200], about[600];
static int ready;

typedef struct { float x, y, z, w, s, t; uint8_t r, g, b, a; uint32_t tex, pal; } vtx;
typedef struct { int first, n, id, blend, zw; } run;
typedef struct {
    int used, kind;                 /* 1 sky, 2 room layer, 3 things, 4 HUD, 5 perspective */
    int nr; run r[260];
    float x0, x1, y0, y1;           /* what it covers, view px */
    float lo, hi, top, bot;         /* a room layer: where it's mirrored in the 3D view */
    float z, th, depth, fog;        /* 3D view: its plane and thickness; light: 0 play to 1 sky, fog in front of it */
    float ndc;
} slot;
static slot S[NSLOT];
static vtx *V; static int nv;
static struct { vtx v[6]; short n, sl, id, tr, zw; } *Q; static int nq;

static GLuint tC[NSLOT], tM[NSLOT], tN[NSLOT], tB[NSLOT], tTmp, tWorld, tVram, tPal, tNoise;
static GLuint fb1, fb2, rb1, vbo, vao, vao0, ibo;
static GLuint tScene, tBr, rbScene, fbScene, tQ[5]; static int sw, sh;
static uint8_t *vramWas, *palWas; static int vramOk;

/* ---- moods: the light of each place */
typedef struct { float amb[3], kx, ky, kc[3], fog[3], fa, dust[3]; int nd; float lamp[3], reach, shaft; } mood;
/*                    ambient            key: x y (of the view, x < 0 none), colour       fog, density                 dust, how many                 lamps, reach       shafts */
static const mood M_HAZE    = {{.70f,.74f,.82f}, -1,0,     {0,0,0},            {.62f,.65f,.68f}, .40f, {.70f,.72f,.74f}, 45,  {1.f,.72f,.36f}, 62, 0};
static const mood M_NIGHT   = {{.50f,.56f,.78f}, .66f,.22f,{.72f,.80f,1.f},   {.20f,.28f,.55f}, .34f, {.95f,.85f,.55f}, 90,  {1.f,.62f,.26f}, 58, 0};
static const mood M_PYRAMID = {{.44f,.41f,.46f}, -1,0,     {0,0,0},            {.38f,.26f,.14f}, .22f, {1.f,.74f,.38f},  150, {1.f,.55f,.20f}, 84, 0};
static const mood M_STREET  = {{.58f,.54f,.72f}, .50f,.60f,{1.f,.55f,.25f},   {.62f,.36f,.28f}, .30f, {1.f,.62f,.28f},  140, {1.f,.74f,.42f}, 60, 0};
static const mood M_SCHOOL  = {{.66f,.64f,.66f}, .10f,.02f,{1.f,.86f,.58f},   {.70f,.60f,.42f}, .12f, {1.f,.92f,.70f},  170, {1.f,.80f,.50f}, 60, .17f};
static const mood M_WOODS   = {{.60f,.70f,.86f}, .44f,.05f,{.62f,.80f,1.f},   {.42f,.60f,.80f}, .42f, {.60f,1.f,.75f},  80,  {1.f,.80f,.50f}, 60, .17f};
/* the forest in the rain: its near layers have black tiles that only show against a bright fog, so it's a dark one */
static const mood M_STORM   = {{.70f,.76f,.94f}, .44f,.05f,{.42f,.52f,.80f},   {.05f,.07f,.14f}, .42f, {.60f,.72f,.95f}, 50,  {1.f,.80f,.50f}, 60, 0};
static const mood M_ACADEMY = {{.66f,.69f,.78f}, -1,0,     {0,0,0},            {.32f,.42f,.58f}, .16f, {.80f,.88f,1.f},  110, {1.f,.78f,.48f}, 60, 0};
static const mood M_HALL    = {{.62f,.55f,.60f}, -1,0,     {0,0,0},            {.40f,.26f,.22f}, .22f, {1.f,.80f,.50f},  110, {1.f,.68f,.32f}, 70, 0};
static const mood M_CRYPT   = {{.50f,.58f,.68f}, -1,0,     {0,0,0},            {.22f,.34f,.42f}, .36f, {.60f,.85f,.95f}, 80,  {1.f,.66f,.32f}, 66, 0};
static const mood M_TOWER   = {{.56f,.54f,.72f}, .80f,.05f,{.70f,.66f,1.f},   {.28f,.24f,.46f}, .30f, {.80f,.76f,1.f},  90,  {1.f,.64f,.34f}, 62, 0};
static const mood M_THRONE  = {{.62f,.50f,.54f}, .50f,.02f,{1.f,.50f,.42f},   {.42f,.14f,.16f}, .28f, {1.f,.60f,.40f},  120, {1.f,.60f,.30f}, 72, 0};
static const mood M_DESERT  = {{.80f,.72f,.70f}, .75f,.10f,{1.f,.82f,.52f},   {.78f,.58f,.38f}, .32f, {1.f,.86f,.58f},  120, {1.f,.70f,.36f}, 62, 0};
static const mood M_CIRCUS  = {{.66f,.58f,.76f}, .30f,.08f,{1.f,.62f,.86f},   {.46f,.28f,.56f}, .26f, {1.f,.74f,.92f},  120, {1.f,.74f,.46f}, 62, 0};
static const mood M_NEST    = {{.56f,.50f,.60f}, -1,0,     {0,0,0},            {.34f,.18f,.26f}, .32f, {.95f,.55f,.50f},  90,  {1.f,.60f,.32f}, 64, 0};
/* 0.69: the Tower's grandfather clocks count as lamps (they break like them) but hold no fire; the Forgotten City's red
 * moon over a blue night; the forest under its golden sky */
static const mood M_CLOCK   = {{.56f,.54f,.72f}, .80f,.05f,{.70f,.66f,1.f},   {.28f,.24f,.46f}, .30f, {.80f,.76f,1.f},  90,  {.24f,.18f,.12f}, 50, 0};
static const mood M_REDMOON = {{.66f,.62f,.78f}, .50f,.20f,{.70f,.46f,.72f},  {.09f,.10f,.34f}, .24f, {.95f,.62f,.80f}, 90,  {1.f,.66f,.34f}, 62, 0};
static const mood M_GOLDEN  = {{.74f,.70f,.64f}, .44f,.05f,{1.f,.84f,.50f},   {.48f,.40f,.22f}, .30f, {1.f,.90f,.60f},  80,  {1.f,.80f,.50f}, 60, .14f};
static const mood *mood_for(int area, int sector)
{
    switch (area) {
    case 0: return sector == 0 ? (&M_WOODS) : sector == 1 ? &M_HALL : sector == 2 ? &M_CRYPT : sector == 4 ? &M_CRYPT
                 : sector == 6 ? &M_NIGHT : sector == 7 ? &M_CLOCK : sector == 8 ? &M_TOWER : sector == 9 ? &M_THRONE : &M_HALL;
    case 1: return &M_HAZE;
    case 2: return &M_STREET;
    case 3: return sector == 0 ? &M_DESERT : &M_PYRAMID;
    case 4: return sector == 0 ? &M_REDMOON : &M_PYRAMID;
    case 5: case 6: return &M_CIRCUS;
    case 7: return sector == 0 ? &M_GOLDEN : &M_SCHOOL;
    case 8: return sector == 1 ? &M_STORM : &M_ACADEMY;     /* here the forest is sector 1 */
    default: return &M_NEST;
    }
}

/* ---- setup */
static GLuint shader(GLenum type, const char *defs, const char *const *part, int n)
{
    static const char head[] = "#version 300 es\n#define V0 " STR(V0) "\n#define TH " STR(TH) "\n";
    static const char prec[] = "precision highp float; precision highp int; precision highp sampler2D;\nuniform float uVWc;\n";
    const char *src[10]; int k = 0;
    src[k++] = head; src[k++] = defs; src[k++] = prec;
    for (int i = 0; i < n; i++) src[k++] = part[i];
    GLuint s = gl(CreateShader)(type); GLint ok = 0;
    gl(ShaderSource)(s, k, src, NULL); gl(CompileShader)(s); gl(GetShaderiv)(s, GL_COMPILE_STATUS, &ok);
    if (!ok) { int m = snprintf(err, sizeof err, "%s: ", defs); gl(GetShaderInfoLog)(s, (GLsizei)(sizeof err - m), NULL, err + m); return 0; }
    return s;
}
static int program(int id, const char *defs, const char *const *vs, int nvs, const char *const *fs, int nfs)
{
    GLuint a = shader(GL_VERTEX_SHADER, defs, vs, nvs), b = a ? shader(GL_FRAGMENT_SHADER, defs, fs, nfs) : 0;
    if (!b) return 0;
    GLuint p = gl(CreateProgram)(); GLint ok = 0;
    gl(AttachShader)(p, a); gl(AttachShader)(p, b); gl(LinkProgram)(p); gl(GetProgramiv)(p, GL_LINK_STATUS, &ok);
    gl(DeleteShader)(a); gl(DeleteShader)(b);
    if (!ok) { int m = snprintf(err, sizeof err, "link %s: ", defs); gl(GetProgramInfoLog)(p, (GLsizei)(sizeof err - m), NULL, err + m); return 0; }
    prog[id] = p;
    for (int i = 0; i < NUNI; i++) loc[id][i] = gl(GetUniformLocation)(p, UN[i]);
    return 1;
}
#define PARTS(...) (const char *const[]){ __VA_ARGS__ }, (int)(sizeof((const char *const[]){ __VA_ARGS__ }) / sizeof(char *))

static GLuint texture(int w, int h, GLenum in, GLenum fmt, GLenum type, GLenum filt, GLenum wrap)
{
    GLuint t; gl(GenTextures)(1, &t); gl(BindTexture)(GL_TEXTURE_2D, t);
    gl(TexImage2D)(GL_TEXTURE_2D, 0, (GLint)in, w, h, 0, fmt, type, NULL);
    gl(TexParameteri)(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, (GLint)filt); gl(TexParameteri)(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, (GLint)filt);
    gl(TexParameteri)(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, (GLint)wrap); gl(TexParameteri)(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, (GLint)wrap);
    return t;
}
static GLuint rgba(int w, int h) { return texture(w, h, GL_RGBA8, GL_RGBA, GL_UNSIGNED_BYTE, GL_LINEAR, GL_CLAMP_TO_EDGE); }

#define NCX 580
#define NCY 280
int pgl_init(void *(*get)(const char *))
{
    err[0] = 0; ready = 0;
#define X(n) if (!(p_##n = (__typeof__(gl##n) *)get("gl" #n))) { snprintf(err, sizeof err, "no gl" #n); return 0; }
    FUNCS(X)
#undef X
    if (!V) { V = (vtx *)malloc(sizeof(vtx) * MAXV); Q = malloc(sizeof(*Q) * (CAP_POLYS + 100)); vramWas = (uint8_t *)malloc(0x80000); palWas = (uint8_t *)malloc(0x18000); }
    if (!V || !Q || !vramWas || !palWas) return 0;
    if (!program(P_POLY, "#define LO\n", PARTS(GLSL_poly_vs), PARTS(GLSL_poly_fs))
        || !program(P_HI, "#define HI\n", PARTS(GLSL_camera, GLSL_poly_vs), PARTS(GLSL_light, GLSL_poly_fs))
        || !program(P_HIL, "#define HI\n#define LIT\n", PARTS(GLSL_camera, GLSL_poly_vs), PARTS(GLSL_light, GLSL_poly_fs))
        || !program(P_FACE, "#define FACE\n", PARTS(GLSL_camera, GLSL_quad_vs), PARTS(GLSL_light, GLSL_face_fs))
        || !program(P_FACEL, "#define LIT\n", PARTS(GLSL_camera, GLSL_quad_vs), PARTS(GLSL_light, GLSL_face_fs))
#if PGL_VIEW3
        || !program(P_WALL, "#define WALL\n", PARTS(GLSL_camera, GLSL_light, GLSL_wall_vs), PARTS(GLSL_light, GLSL_wall_fs))
        || !program(P_WALLL, "#define LIT\n#define WALL\n", PARTS(GLSL_camera, GLSL_light, GLSL_wall_vs), PARTS(GLSL_light, GLSL_wall_fs))
#endif
        || !program(P_NORM, "\n", PARTS(GLSL_full_vs), PARTS(GLSL_norm_fs))
#if PGL_VIEW3
        || !program(P_THICK, "\n", PARTS(GLSL_full_vs), PARTS(GLSL_thick_fs))
#endif
        || !program(P_BLUR, "\n", PARTS(GLSL_full_vs), PARTS(GLSL_blur_fs))
        || !program(P_BRIGHT, "\n", PARTS(GLSL_full_vs), PARTS(GLSL_bright_fs))
        || !program(P_FIN, "\n", PARTS(GLSL_full_vs), PARTS(GLSL_light, GLSL_finish_fs))
        || !program(P_FINL, "#define LIT\n", PARTS(GLSL_full_vs), PARTS(GLSL_light, GLSL_finish_fs))
        || !program(P_DUST, "\n", PARTS(GLSL_light, GLSL_dust_vs), PARTS(GLSL_dust_fs))) return 0;
    for (int i = 0; i < NSLOT; i++) {
        tC[i] = rgba(TW, TH); tM[i] = rgba(TW, TH); tN[i] = rgba(TW, TH); tB[i] = rgba(TW, TH);
    }
    tTmp = rgba(TW, TH); tWorld = rgba(TW, TH);
    tVram = texture(1024, 512, GL_R8UI, GL_RED_INTEGER, GL_UNSIGNED_BYTE, GL_NEAREST, GL_CLAMP_TO_EDGE);
    tPal = texture(256, 192, GL_R16UI, GL_RED_INTEGER, GL_UNSIGNED_SHORT, GL_NEAREST, GL_CLAMP_TO_EDGE);
    vramOk = 0;
    {   /* fog: soft noise that repeats */
        static uint8_t px[64 * 128]; static float n[64 * 128]; float lo = 9, hi = -9;
        for (int i = 0; i < 64 * 128; i++) n[i] = 0;
        for (int o = 0; o < 3; o++) {
            int gx = 6 << o, gy = 5 << o; static float g[24 * 24]; unsigned r = 77u + (unsigned)o;
            for (int i = 0; i < gx * gy; i++) { r = r * 1103515245u + 12345u; g[i] = (float)((r >> 16) & 0x7fff) / 32767.f; }
            for (int y = 0; y < 64; y++) for (int x = 0; x < 128; x++) {
                float u = x * gx / 128.f, v = y * gy / 64.f; int i = (int)u, j = (int)v; u -= i; v -= j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
                int i1 = (i + 1) % gx, j1 = (j + 1) % gy;
                n[y * 128 + x] += ((g[j * gx + i] * (1 - u) + g[j * gx + i1] * u) * (1 - v) + (g[j1 * gx + i] * (1 - u) + g[j1 * gx + i1] * u) * v) / (float)(1 << o);
            }
        }
        for (int i = 0; i < 64 * 128; i++) { if (n[i] < lo) lo = n[i]; if (n[i] > hi) hi = n[i]; }
        for (int i = 0; i < 64 * 128; i++) px[i] = (uint8_t)((n[i] - lo) / (hi - lo) * 255.f);
        tNoise = texture(128, 64, GL_R8, GL_RED, GL_UNSIGNED_BYTE, GL_LINEAR, GL_REPEAT);
        gl(PixelStorei)(GL_UNPACK_ALIGNMENT, 1);
        gl(TexSubImage2D)(GL_TEXTURE_2D, 0, 0, 0, 128, 64, GL_RED, GL_UNSIGNED_BYTE, px);
    }
    gl(GenFramebuffers)(1, &fb1); gl(GenFramebuffers)(1, &fb2); gl(GenFramebuffers)(1, &fbScene);
    gl(GenRenderbuffers)(1, &rb1); gl(BindRenderbuffer)(GL_RENDERBUFFER, rb1); gl(RenderbufferStorage)(GL_RENDERBUFFER, GL_DEPTH24_STENCIL8, TW, TH);
    gl(GenBuffers)(1, &vbo); gl(GenBuffers)(1, &ibo); gl(GenVertexArrays)(1, &vao); gl(GenVertexArrays)(1, &vao0);
    gl(BindVertexArray)(vao); gl(BindBuffer)(GL_ARRAY_BUFFER, vbo);
    gl(EnableVertexAttribArray)(0); gl(VertexAttribPointer)(0, 4, GL_FLOAT, GL_FALSE, sizeof(vtx), (void *)offsetof(vtx, x));
    gl(EnableVertexAttribArray)(1); gl(VertexAttribPointer)(1, 2, GL_FLOAT, GL_FALSE, sizeof(vtx), (void *)offsetof(vtx, s));
    gl(EnableVertexAttribArray)(2); gl(VertexAttribPointer)(2, 4, GL_UNSIGNED_BYTE, GL_TRUE, sizeof(vtx), (void *)offsetof(vtx, r));
    gl(EnableVertexAttribArray)(3); gl(VertexAttribIPointer)(3, 2, GL_UNSIGNED_INT, sizeof(vtx), (void *)offsetof(vtx, tex));
#if PGL_VIEW3
    {   /* the walls' quads: four corners each, made from gl_VertexID */
        uint32_t *ix = (uint32_t *)malloc((size_t)NCX * NCY * 6 * 4), *q = ix;
        if (!ix) return 0;
        for (uint32_t i = 0; i < NCX * NCY; i++) { uint32_t v = i * 4; *q++ = v; *q++ = v + 1; *q++ = v + 2; *q++ = v + 2; *q++ = v + 1; *q++ = v + 3; }
        gl(BindVertexArray)(vao0); gl(BindBuffer)(GL_ELEMENT_ARRAY_BUFFER, ibo);
        gl(BufferData)(GL_ELEMENT_ARRAY_BUFFER, (GLsizeiptr)NCX * NCY * 6 * 4, ix, GL_STATIC_DRAW);
        free(ix);
    }
#endif
    static const struct { int u, unit; } SM[] = { {U_Vram, 0}, {U_Pal, 1}, {U_Noise, 2}, {U_C, 3}, {U_Mt, 4}, {U_N, 5}, {U_S1, 7}, {U_S2, 8}, {U_B, 9}, {U_B1, 10}, {U_B2, 11} };
    for (int p = 0; p < NPROG; p++) if (prog[p]) { gl(UseProgram)(prog[p]); for (unsigned i = 0; i < sizeof SM / sizeof *SM; i++) gl(Uniform1i)(loc[p][SM[i].u], SM[i].unit); }
    sw = sh = 0;
    ready = gl(GetError)() == GL_NO_ERROR;
    if (!ready) snprintf(err, sizeof err, "GL error in setup");
    return ready;
}
void pgl_gone(void) { ready = 0; }
const char *pgl_error(void) { return err; }
const char *pgl_about(void) { return about; }

/* ---- small helpers */
static void use(int p) { cur = p; gl(UseProgram)(prog[p]); }
static void bind(int unit, GLuint t) { gl(ActiveTexture)((GLenum)(GL_TEXTURE0 + unit)); gl(BindTexture)(GL_TEXTURE_2D, t); }
#define F1(u, a) gl(Uniform1f)(loc[cur][u], (float)(a))
#define F2(u, a, b) gl(Uniform2f)(loc[cur][u], (float)(a), (float)(b))
#define F3(u, a, b, c) gl(Uniform3f)(loc[cur][u], (float)(a), (float)(b), (float)(c))
#define F4(u, a, b, c, d) gl(Uniform4f)(loc[cur][u], (float)(a), (float)(b), (float)(c), (float)(d))
static void aim(GLuint fb, GLuint a, GLuint b, GLuint depth, int w, int h)
{
    static const GLenum two[2] = { GL_COLOR_ATTACHMENT0, GL_COLOR_ATTACHMENT1 };
    gl(BindFramebuffer)(GL_FRAMEBUFFER, fb);
    gl(FramebufferTexture2D)(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, a, 0);
    gl(FramebufferTexture2D)(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT1, GL_TEXTURE_2D, b, 0);
    gl(FramebufferRenderbuffer)(GL_FRAMEBUFFER, GL_DEPTH_STENCIL_ATTACHMENT, GL_RENDERBUFFER, depth);
    gl(DrawBuffers)(b ? 2 : 1, two);
    gl(Viewport)(0, 0, w, h);
}
static void pass(GLuint to, int w, int h) { aim(fb1, to, 0, 0, w, h); gl(DrawArrays)(GL_TRIANGLES, 0, 3); }

/* ---- a frame's polygons into slots */
static float lampx[8], lampy[8], lampk[8]; static int nlamp;
/* a lamp's sprite is one piece on some frames and several on others, so its light hopped by up to 16 px, many times a second.
 * It hangs in the room: its whole box is remembered there, and the light keeps to that. The game stops drawing a lamp just
 * past the picture's top or foot while its light still reaches in: a light comes and goes over a few frames (0.69) */
typedef struct { float x0, x1, y0, y1, x, y, e; int seen; } lampbox;
#define NLB 24
static lampbox LB[NLB], LM[NLB]; static int nlb, nlm, lclock; static uint32_t lroom;
static void lamp_piece(float x0, float x1, float y0, float y1)
{
    const float cx = (x0 + x1) * .5f, cy = (y0 + y1) * .5f; int j = 0;
    while (j < nlb && (fabsf((LB[j].x0 + LB[j].x1) * .5f - cx) >= 30.f || fabsf((LB[j].y0 + LB[j].y1) * .5f - cy) >= 60.f)) j++;
    if (j == nlb) { if (nlb == NLB) return; LB[nlb++] = (lampbox){ x0, x1, y0, y1, 0, 0, 0, 0 }; return; }
    lampbox *b = &LB[j]; b->x0 = fminf(b->x0, x0); b->x1 = fmaxf(b->x1, x1); b->y0 = fminf(b->y0, y0); b->y1 = fmaxf(b->y1, y1);
}
/* the frame's lamps from its boxes: seven at most, those nearest the middle, the last ones faint so none pops in */
static void lamps_settle(const por_cap *c, float vw, float dt)
{
    const float cx = (float)c->camx / 4096.f, cy = (float)c->camy / 4096.f, k = 1.f - expf(-dt * 8.f); float d[NLB]; int at[NLB], n = 0, used[NLB] = {0}, all = c->room != lroom;
    if (all) { nlm = 0; lroom = c->room; }
    lclock++;
    for (int i = 0; i < nlb; i++) {
        const lampbox b = { LB[i].x0 + cx, LB[i].x1 + cx, LB[i].y0 + cy, LB[i].y1 + cy, 0, 0, 0, 0 }; int m = -1; float best = 60.f;
        for (int j = 0; j < nlm; j++) if (!used[j]) {
            const float e = fabsf(LM[j].x0 + LM[j].x1 - b.x0 - b.x1) * .5f, g = fabsf(LM[j].y0 + LM[j].y1 - b.y0 - b.y1) * .5f;
            if (e < 30.f && g < 48.f && e + g < best) { best = e + g; m = j; }
        }
        lampbox *l; int fresh = m < 0;
        if (fresh) {
            if (nlm < NLB) m = nlm++;
            else { m = 0; for (int j = 1; j < nlm; j++) if (LM[j].seen < LM[m].seen) m = j; }
            LM[m] = b;
        }
        l = &LM[m]; used[m] = 1; l->seen = lclock;
        lampbox u = { fminf(l->x0, b.x0), fmaxf(l->x1, b.x1), fminf(l->y0, b.y0), fmaxf(l->y1, b.y1), l->x, l->y, l->e, lclock };
        if (u.x1 - u.x0 > b.x1 - b.x0 + 40.f || u.y1 - u.y0 > b.y1 - b.y0 + 64.f) { u.x0 = b.x0; u.x1 = b.x1; u.y0 = b.y0; u.y1 = b.y1; }   /* it moves */
        *l = u;
        const float tx = (l->x0 + l->x1) * .5f, ty = l->y0 + (l->y1 - l->y0) * .22f;
        if (fresh) { l->x = tx; l->y = ty; l->e = all ? 1.f : 0; } else { l->x += (tx - l->x) * k; l->y += (ty - l->y) * k; }
    }
    for (int m = 0; m < nlm; m++) {
        lampbox *l = &LM[m]; l->e += ((l->seen == lclock ? 1.f : 0) - l->e) * (1.f - expf(-dt * 10.f));
        const float x = l->x - cx; if (l->e < .02f || x <= -45.f || x >= vw + 45.f) continue;
        int p = n++; const float q = fabsf(x - vw * .5f); while (p > 0 && d[p - 1] > q) { d[p] = d[p - 1]; at[p] = at[p - 1]; p--; }
        d[p] = q; at[p] = m;
    }
    for (nlamp = 0; nlamp < n && nlamp < 7; nlamp++) {
        const lampbox *l = &LM[at[nlamp]]; const float x = l->x - cx;
        lampx[nlamp] = x; lampy[nlamp] = l->y - cy; lampk[nlamp] = ((x < 0 ? x : x > vw ? vw - x : 0) / 45.f + 1.f) * l->e;
        if (n > 7) lampk[nlamp] *= fminf(1.f, (d[7] - d[nlamp]) / 40.f);
    }
}
/* effects light what's round them in their own colour (0.69): the pieces of a frame's effects gathered by place, and the
 * lights made of the three strongest, eased */
typedef struct { float x, y, e, c[3]; } glow;
#define NGLOW 12
static glow G[NGLOW], FX[NL - 7]; static int ng, fxn;

static uint32_t tx8(const por_cap *c, int a) { return c->tex[a & 0x7ffff]; }
/* one texel as poly_fs has it, rgb 0-1 and alpha (4 x 4 blocks without their mixed colours) */
static float texel(const por_cap *c, const cap_poly *p, float s, float t, float *o)
{
    const uint32_t T = p->tex; const int f = (int)(T >> 26) & 7, w = 8 << (T >> 20 & 7), h = 8 << (T >> 23 & 7), a = (int)(T & 0xffff) << 3;
    int at = (int)p->pal << (f == 2 ? 2 : 3), x = (int)floorf(s), y = (int)floorf(t), v, z0 = (int)(T >> 29) & 1; float al = 1;
    if (!f) { o[0] = o[1] = o[2] = 1; return 1; }
    if (T & 0x10000) { x &= 2 * w - 1; if (x >= w) x = T & 0x40000 ? 2 * w - 1 - x : x - w; } else x = x < 0 ? 0 : x >= w ? w - 1 : x;
    if (T & 0x20000) { y &= 2 * h - 1; if (y >= h) y = T & 0x80000 ? 2 * h - 1 - y : y - h; } else y = y < 0 ? 0 : y >= h ? h - 1 : y;
    const int i = y * w + x; uint32_t q;
    if (f == 7) { q = tx8(c, a + i * 2) | tx8(c, a + i * 2 + 1) << 8; if (!(q & 0x8000)) return 0; }
    else {
        if (f == 3) { v = (int)(tx8(c, a + (i >> 1)) >> (i & 1) * 4) & 15; if (!v && z0) return 0; }
        else if (f == 4) { v = (int)tx8(c, a + i); if (!v && z0) return 0; }
        else if (f == 2) { v = (int)(tx8(c, a + (i >> 2)) >> (i & 3) * 2) & 3; if (!v && z0) return 0; }
        else if (f == 1) { v = (int)tx8(c, a + i); al = (float)((v >> 5) * 4 + (v >> 5) / 2) / 31.f; v &= 31; }
        else if (f == 6) { v = (int)tx8(c, a + i); al = (float)(v >> 3) / 31.f; v &= 7; }
        else {
            const int A = a + ((y >> 2) * (w >> 2) + (x >> 2)) * 4, X = 0x20000 + ((A & 0x1ffff) >> 1) + (A >= 0x40000 ? 0x10000 : 0);
            const int e = (int)(tx8(c, X) | tx8(c, X + 1) << 8);
            v = (int)(tx8(c, A + (y & 3)) >> (x & 3) * 2) & 3; if (v == 3 && !(e >> 15)) return 0;
            if (v > 1 && (e >> 14) != 2) v = v == 2 && !(e >> 14) ? 2 : 0;
            at += (e & 0x3fff) * 2;
        }
        at += v; if (at > 0xbfff) return 0;
        q = (uint32_t)c->pal[at * 2] | (uint32_t)c->pal[at * 2 + 1] << 8;
    }
    o[0] = (float)(q & 31) / 31.f; o[1] = (float)(q >> 5 & 31) / 31.f; o[2] = (float)(q >> 10 & 31) / 31.f;
    return al;
}
/* an effect's piece: its colour, the bright parts counting most, and how much light it is */
static void glow_add(const por_cap *c, const cap_poly *p, float al, float x, float y, float area)
{
    float s[3] = {0}, e = 0, o[3]; const cap_vtx *v = p->v, *d = &p->v[p->n == 4 ? 3 : 2];
    for (int j = 0; j < 5; j++) for (int i = 0; i < 5; i++) {
        const float a = (i + .5f) / 5.f, b = (j + .5f) / 5.f, k0 = (1 - a) * (1 - b), k1 = a * (1 - b), k2 = a * b, k3 = (1 - a) * b;
        float q = texel(c, p, (k0 * v[0].s + k1 * v[1].s + k2 * v[2].s + k3 * d->s) / 16.f, (k0 * v[0].t + k1 * v[1].t + k2 * v[2].t + k3 * d->t) / 16.f, o) * al;
        if (q <= 0) continue;
        o[0] *= (float)(v[0].col & 31) / 31.f; o[1] *= (float)(v[0].col >> 5 & 31) / 31.f; o[2] *= (float)(v[0].col >> 10 & 31) / 31.f;
        const float m = fmaxf(o[0], fmaxf(o[1], o[2])); q *= m * m;       /* dark smoke gives no light */
        for (int k = 0; k < 3; k++) s[k] += o[k] * q;
        e += q;
    }
    e *= area / 25.f; if (e < 4.f) return;
    const float n = area / 25.f; int g = 0;
    while (g < ng && (fabsf(G[g].x / G[g].e - x) > 44.f || fabsf(G[g].y / G[g].e - y) > 60.f)) g++;
    if (g == ng) { if (ng == NGLOW) return; memset(&G[ng++], 0, sizeof *G); }
    G[g].x += x * e; G[g].y += y * e; G[g].e += e; for (int k = 0; k < 3; k++) G[g].c[k] += s[k] * n;
}
/* the eased lights after the frame's glows: each keeps to the glow nearest it */
static void glow_ease(float dt)
{
    const float k = 1.f - expf(-dt * 12.f); int had[NL - 7] = {0};
    for (int r = 0; r < NL - 7; r++) {
        int g = -1, to = -1; float best = 70.f;
        for (int i = 0; i < ng; i++) if (G[i].e > 0 && (g < 0 || G[i].e > G[g].e)) g = i;
        if (g < 0) break;
        const float x = G[g].x / G[g].e, y = G[g].y / G[g].e, on = fminf(1.f, G[g].e / 420.f), m = fmaxf(G[g].c[0], fmaxf(G[g].c[1], G[g].c[2]));
        G[g].e = 0;
        for (int i = 0; i < NL - 7; i++) if (!had[i] && FX[i].e > .03f) { float d = fabsf(FX[i].x - x) + fabsf(FX[i].y - y) * .7f; if (d < best) { best = d; to = i; } }
        const int fresh = to < 0;
        for (int i = 0; fresh && to < 0 && i < NL - 7; i++) if (!had[i] && FX[i].e <= .03f) to = i;
        if (to < 0 || m <= 0) continue;
        glow *f = &FX[to]; had[to] = 1;
        if (fresh) { f->x = x; f->y = y; for (int q = 0; q < 3; q++) f->c[q] = G[g].c[q] / m; }
        f->x += (x - f->x) * k; f->y += (y - f->y) * k; f->e += (on - f->e) * k;
        for (int q = 0; q < 3; q++) f->c[q] += (G[g].c[q] / m - f->c[q]) * k;
    }
    for (int i = 0; i < NL - 7; i++) if (!had[i]) FX[i].e -= FX[i].e * k;
}

static void order_slots(const por_cap *c, float vw, int sheets)
{
    /* the room's layers: flat, polygon IDs 14-17 */
    float lz[4] = {0}; int ln[4] = {0}, ord[4], n = 0;
    float reach[4] = {-1e9f, -1e9f, -1e9f, -1e9f};
    memset(S, 0, sizeof S); nq = 0; nlamp = 0; nlb = 0; fxn = 0; ng = 0;
    for (int i = 0; i < c->npoly; i++) {
        const cap_poly *p = &c->poly[i]; int id = (int)(p->attr >> 24) & 63;
        if (id < 14 || id > 17 || p->v[0].w != 4096 || p->v[1].w != 4096 || p->v[2].w != 4096 || p->v[0].z < -3000) continue;
        lz[id - 14] += (float)p->v[0].z / 4096.f; ln[id - 14]++;
    }
    for (int i = 0; i < 4; i++) if (ln[i]) { lz[i] /= (float)ln[i]; int k = n++; while (k && lz[ord[k - 1]] < lz[i]) { ord[k] = ord[k - 1]; k--; } ord[k] = i; }
    int lslot[4] = {0};
    for (int k = 0; k < n; k++) { int s = 1 + k * 3 + 2; lslot[ord[k]] = s; S[s].kind = 2; S[s].ndc = lz[ord[k]]; }

    for (int i = 0; i < c->npoly; i++) {
        const cap_poly *p = &c->poly[i];
        int id = (int)(p->attr >> 24) & 63, al = (int)(p->attr >> 16) & 31, fmt = (int)(p->tex >> 26) & 7, flat = 1, bad = 0, line = 0;
        if (((p->attr >> 4) & 3u) == 3u) continue;
        float x[4], y[4], w[4], z = 0, bx0 = 1e9f, bx1 = -1e9f, by0 = 1e9f, by1 = -1e9f;
        for (int k = 0; k < p->n; k++) {
            const cap_vtx *v = &p->v[k];
            w[k] = (float)v->w / 4096.f; if (v->w != 4096) flat = 0;
            if (v->w <= 0) { bad = 1; x[k] = y[k] = 0; continue; }
            x[k] = 128.f * (float)v->x / (float)v->w + 128.f + (float)c->extra; y[k] = 96.f - 96.f * (float)v->y / (float)v->w;
            if (v->w == 4096) { x[k] = floorf(x[k] + .04f); y[k] = floorf(y[k] + .04f); }      /* the DS works in whole pixels */
            z += (float)v->z / (float)v->w / (float)p->n;
            if (x[k] < bx0) bx0 = x[k];
            if (x[k] > bx1) bx1 = x[k];
            if (y[k] < by0) by0 = y[k];
            if (y[k] > by1) by1 = y[k];
        }
        if (bad && flat) continue;
        if (!bad && (bx1 < (flat ? -M0 : -400.f) || bx0 > vw + (flat ? M0 : 400.f) || by1 < (sheets ? -V0 : 0.f) || by0 > (sheets ? TH - V0 : 192.f))) continue;
        if (!bad) {
            float area = 0; for (int k = 0; k < p->n; k++) { int j = (k + 1) % p->n; area += x[k] * y[j] - x[j] * y[k]; }
            uint32_t side = (p->attr >> 6) & 3u;
            if (side == 0) continue;
            if (fabsf(area) < 0.02f) { if (fmt || p->n != 4 || !flat) continue; line = 1; }   /* the DS draws an untextured one as a line */
            else if (side != 3u && (area > 0) == (side == 2u)) continue;
        }
        if (al == 0 && p->attr != 0x0b0080c0u) continue;
        int hud = flat && z * 4096.f < -3000.f, sl, near3 = !flat;
        if (hud) sl = HUD;
        else if (flat && id >= 14 && id <= 17 && lslot[id - 14]) sl = lslot[id - 14];
        else {
            /* a room drawn as one object (0:10:0, floor and wall) has pieces on both sides of the layer's depth: as sheets
             * it stays whole, in front, where the player stands on it */
            float zb = sheets && flat && id == 0 && al == 31 ? z - .02f : z;
            int k = 0; while (k < n && zb <= lz[ord[k]]) k++;      /* the layers it stands in front of */
            /* scenery in perspective stands behind the things; a thing in perspective (the Bible's pages) stands among them */
            for (int j = 0; !flat && j < p->n; j++) if (w[j] <= 0.f || w[j] >= 3.125f) near3 = 0;
            if (k == 0 && flat && z >= 0.5f) sl = 0; else sl = 1 + k * 3 + (flat || near3 ? 1 : 0);
        }
        slot *s = &S[sl];
        if (s->kind == 2 && !p->mirror && bx1 > reach[id - 14]) reach[id - 14] = bx1;
        if (!s->kind) { s->kind = sl == 0 ? 1 : sl == HUD ? 4 : flat || near3 ? 3 : 5; s->ndc = z; }
        if (!s->used) { s->used = 1; s->x0 = s->y0 = 1e9f; s->x1 = s->y1 = -1e9f; }
        if (bad) { bx0 = 0; bx1 = vw; by0 = 0; by1 = 192; }
        if (bx0 < s->x0) s->x0 = bx0;
        if (bx1 > s->x1) s->x1 = bx1;
        if (by0 < s->y0) s->y0 = by0;
        if (by1 > s->y1) s->y1 = by1;
        int trans = al < 31 || fmt == 1 || fmt == 6, em = 0, sp = !hud && flat && s->kind == 3 ? 255 : 0;
        if (s->kind == 3 && flat && !bad && by1 >= 0.f && by0 <= 192.f) {
            if (id == 13 && al == 31) {
                em = 110;
                lamp_piece(bx0, bx1, by0, by1);
            } else if (id == 13 || (id == 31 && al <= 4)) em = 255;
            else if (al < 31 && id != 11 && (bx1 - bx0) * (by1 - by0) < 128.f * 128.f) {
                em = 200;
                if (id >= 21 && z < 0.3f && bx1 > 0 && bx0 < vw) { fxn++; glow_add(c, p, (float)al / 31.f, (bx0 + bx1) * .5f, (by0 + by1) * .5f, (bx1 - bx0) * (by1 - by0)); }
            }
        }
        vtx v[4];
        for (int k = 0; k < p->n; k++) {
            const cap_vtx *q = &p->v[k];
            v[k].w = w[k]; v[k].z = (float)q->z / 4096.f;
            if (flat) { v[k].x = x[k]; v[k].y = y[k]; }
            else { v[k].x = 128.f * (float)q->x / 4096.f + (128.f + (float)c->extra) * w[k]; v[k].y = 96.f * w[k] - 96.f * (float)q->y / 4096.f; }
            v[k].s = (float)q->s / 16.f; v[k].t = (float)q->t / 16.f;
            v[k].r = (uint8_t)((q->col & 31) * 255 / 31); v[k].g = (uint8_t)((q->col >> 5 & 31) * 255 / 31); v[k].b = (uint8_t)((q->col >> 10 & 31) * 255 / 31);
            v[k].a = (uint8_t)((al ? al : 31) * 255 / 31);
            v[k].tex = p->tex; v[k].pal = (uint32_t)p->pal | (uint32_t)em << 16 | (uint32_t)sp << 24;
        }
        if (line) { int tall = by1 - by0 > bx1 - bx0; for (int k = 2; k < 4; k++) { if (tall) v[k].x += 1.f; else v[k].y += 1.f; } }
#define PUT(a, b, c_, d) do { if (nq < CAP_POLYS + 100) { __typeof__(Q) q_ = &Q[nq++]; q_->v[0] = a; q_->v[1] = b; q_->v[2] = c_; q_->n = 3; \
        if (p->n == 4) { q_->v[3] = a; q_->v[4] = c_; q_->v[5] = d; q_->n = 6; } q_->sl = (short)sl; q_->id = (short)id; q_->tr = (short)trans; q_->zw = (short)((p->attr >> 11 & 1u) | (p->attr >> 13 & 2u)); } } while (0)
        if (al == 0) {      /* an outline */
            float X0 = floorf(bx0), X1 = floorf(bx1), Y0 = floorf(by0), Y1 = floorf(by1);
            float e[4][4] = { {X0, Y0, X1 + 1, Y0 + 1}, {X0, Y1, X1 + 1, Y1 + 1}, {X0, Y0, X0 + 1, Y1 + 1}, {X1, Y0, X1 + 1, Y1 + 1} };
            for (int k = 0; k < 4; k++) {
                v[0].x = v[3].x = e[k][0]; v[1].x = v[2].x = e[k][2]; v[0].y = v[1].y = e[k][1]; v[2].y = v[3].y = e[k][3];
                PUT(v[0], v[1], v[2], v[3]);
            }
        } else PUT(v[0], v[1], v[2], v[3]);
    }
    /* a layer is mirrored in the 3D view where it ends, or where the game stops drawing it */
    for (int i = 0; i < 4; i++) if (lslot[i]) {
        slot *s = &S[lslot[i]]; s->lo = 0; s->hi = vw; s->top = 0; s->bot = 192;
        for (int k = 0; k < c->nlay && k < 4; k++) if (c->lay_id[k] == i + 14) {
            s->lo = fmaxf((float)c->lay_lo[k], (float)-c->margin);
            s->hi = fminf(fmaxf((float)c->lay_hi[k], reach[i]), vw + (float)(c->margin < 16 ? c->margin : 16));
            if (s->lo > vw * .5f || s->hi < vw * .5f) { s->lo = 0; s->hi = vw; }
            s->top = fmaxf((float)c->lay_top[k], (float)-c->up); s->bot = fminf((float)c->lay_bot[k], 192.f + (float)c->down);
            if (s->top > 96.f || s->bot < 96.f) { s->top = 0; s->bot = 192; }
        }
    }
    /* opaque first, then the translucent in the game's order */
    nv = 0;
    static int by[NSLOT], next[CAP_POLYS + 100], last[NSLOT];
    for (int i = 0; i < NSLOT; i++) by[i] = last[i] = -1;
    for (int i = 0; i < nq; i++) { int s = Q[i].sl; next[i] = -1; if (last[s] < 0) by[s] = i; else next[last[s]] = i; last[s] = i; }
    for (int s = 0; s < NSLOT; s++) for (int tr = 0; tr < 2; tr++) for (int i = by[s]; i >= 0; i = next[i]) {
        if (Q[i].tr != tr) continue;
        run *r = S[s].nr ? &S[s].r[S[s].nr - 1] : NULL;
        if (!r || ((r->blend != tr || (tr && r->id != Q[i].id) || (tr ? r->zw : r->zw & 2) != (tr ? Q[i].zw : Q[i].zw & 2)) && S[s].nr < 260)) { r = &S[s].r[S[s].nr++]; r->first = nv; r->n = 0; r->id = Q[i].id; r->blend = tr; r->zw = Q[i].zw; }
        memcpy(V + nv, Q[i].v, sizeof(vtx) * (size_t)Q[i].n); nv += Q[i].n; r->n += Q[i].n;
    }

    /* places: the plane of play is the nearest layer behind the player; each layer behind it 58 further back */
    int main_k = -1;
    for (int k = 0; k < n; k++) if (lz[ord[k]] > 0.1f) main_k = k;
    /* only trim in front (1:2:0): the room behind it, an object as wide as the view, is the plane of play */
    int trim = main_k < 0 && S[2].used && S[2].x1 - S[2].x0 > 200.f;
    if (main_k < 0 && !trim) main_k = n - 1;
    static const float dep[5] = { 0.f, .35f, .6f, .75f, .8f }, far[6] = { 0, 58, 76, 92, 106, 120 };
    for (int i = 1; i < HUD; i++) {
        slot *s = &S[i]; int k = (i - 1) / 3;           /* its layer, or the one it stands behind */
        if (!s->used) continue;
        if (s->kind == 2) {
            int b = main_k - k;
            s->z = b >= 0 ? far[b] : -30.f; s->th = b >= 0 ? far[b + 1] - far[b] : 30.f; s->depth = b >= 0 ? dep[b] : -.1f;
        } else {
            int b = main_k - k + 1;                     /* the layer behind it */
            if (k == 0) { s->z = far[main_k + 1]; s->depth = trim ? 0 : .8f; }
            else { s->z = (b >= 0 ? far[b] : -30.f) - 3.f; s->depth = (b >= 0 ? dep[b] : -.1f) - .05f; }
            s->th = 3.f;
        }
    }
    S[0].depth = 1.f; S[0].z = 140.f;
    float acc = 0, was = 0;
    for (int i = HUD - 1; i >= 0; i--) { if (!S[i].used) continue; if (S[i].depth > .02f && S[i].depth - was > .1f) { acc += S[i].depth; was = S[i].depth; } S[i].fog = acc; }
}

static void upload(const por_cap *c)
{
    bind(0, tVram); gl(PixelStorei)(GL_UNPACK_ALIGNMENT, 1);
    for (int y = 0; y < 512;) {
        if (vramOk && !memcmp(c->tex + y * 1024, vramWas + y * 1024, 8192)) { y += 8; continue; }
        int e = y + 8; while (e < 512 && (!vramOk || memcmp(c->tex + e * 1024, vramWas + e * 1024, 8192))) e += 8;
        gl(TexSubImage2D)(GL_TEXTURE_2D, 0, 0, y, 1024, e - y, GL_RED_INTEGER, GL_UNSIGNED_BYTE, c->tex + y * 1024);
        memcpy(vramWas + y * 1024, c->tex + y * 1024, (size_t)(e - y) * 1024); y = e;
    }
    bind(1, tPal);
    for (int y = 0; y < 192;) {
        if (vramOk && !memcmp(c->pal + y * 512, palWas + y * 512, 512)) { y++; continue; }
        int e = y + 1; while (e < 192 && (!vramOk || memcmp(c->pal + e * 512, palWas + e * 512, 512))) e++;
        gl(TexSubImage2D)(GL_TEXTURE_2D, 0, 0, y, 256, e - y, GL_RED_INTEGER, GL_UNSIGNED_SHORT, c->pal + y * 512);
        memcpy(palWas + y * 512, c->pal + y * 512, (size_t)(e - y) * 512); y = e;
    }
    vramOk = 1;
}

/* a slot's triangles with the program in use */
static void draw_runs(const slot *s, int stencil)
{
    gl(BindVertexArray)(vao); gl(Enable)(GL_DEPTH_TEST);
    for (int i = 0; i < s->nr; i++) {
        const run *r = &s->r[i];
        if (r->blend) {
            gl(Enable)(GL_BLEND); gl(BlendFunc)(GL_ONE, GL_ONE_MINUS_SRC_ALPHA); gl(DepthMask)(r->zw & 1 ? GL_TRUE : GL_FALSE);
            if (stencil) { gl(Enable)(GL_STENCIL_TEST); gl(StencilFunc)(GL_NOTEQUAL, r->id + 1, 255); gl(StencilOp)(GL_KEEP, GL_KEEP, GL_REPLACE); }
        } else { gl(Disable)(GL_BLEND); gl(DepthMask)(GL_TRUE); }
        gl(DepthFunc)(r->zw & 2 ? GL_EQUAL : GL_LESS);      /* some are only drawn on what is at the very same depth */
        gl(DrawArrays)(GL_TRIANGLES, r->first, r->n);
    }
    gl(Disable)(GL_STENCIL_TEST); gl(DepthMask)(GL_TRUE); gl(Disable)(GL_DEPTH_TEST); gl(Disable)(GL_BLEND);
    gl(BindVertexArray)(vao0);
}

/* a 2D picture of w columns into slot picture t, column 0 at uM = M0, row 0 at V0 */
static void put2d(GLuint t, const uint32_t *px, int w)
{
    static uint32_t row[TW * TH];
    memset(row, 0, sizeof row);
    for (int y = 0; y < 192; y++) memcpy(row + (y + V0) * TW + M0, px + y * w, (size_t)w * 4);
    bind(3, t); gl(PixelStorei)(GL_UNPACK_ALIGNMENT, 4);
    gl(TexSubImage2D)(GL_TEXTURE_2D, 0, 0, 0, TW, TH, GL_RGBA, GL_UNSIGNED_BYTE, row);
}
static float row0, row1;        /* the rows of this frame's pictures that were drawn */

static void scene_size(int w, int h)
{
    if (sw == w && sh == h) return;
    if (sw) { gl(DeleteTextures)(1, &tScene); gl(DeleteTextures)(1, &tBr); gl(DeleteTextures)(5, tQ); gl(DeleteRenderbuffers)(1, &rbScene); }
    sw = w; sh = h;
    tScene = rgba(w, h); tBr = rgba(w, h);
    for (int i = 0; i < 5; i++) tQ[i] = i < 3 ? rgba((w + 3) / 4, (h + 3) / 4) : rgba((w + 15) / 16, (h + 15) / 16);
    gl(GenRenderbuffers)(1, &rbScene); gl(BindRenderbuffer)(GL_RENDERBUFFER, rbScene); gl(RenderbufferStorage)(GL_RENDERBUFFER, GL_DEPTH24_STENCIL8, w, h);
}

typedef struct { float vw, lo, hi, time, camx, scx, scy; const mood *m; int nl; float l[NL * 4], lc[NL * 3]; float rot[9], zoom; int flat; } view;
static void view_uniforms(const view *v, int flat, int flip)
{
    F1(U_VWc, v->vw); F1(U_VW, v->vw); F1(U_M, M0); F1(U_Flip, flip ? -1 : 1);
    F1(U_Flat, flat ? 1 : 0); gl(UniformMatrix3fv)(loc[cur][U_Rot], 1, GL_FALSE, v->rot); F4(U_Cam, v->vw * .5f, 118, 26, v->zoom);
}
static void light_uniforms(const view *v, const slot *s)
{
    const mood *m = v->m;
    gl(Uniform1i)(loc[cur][U_NL], v->nl); gl(Uniform4fv)(loc[cur][U_L], NL, v->l); gl(Uniform3fv)(loc[cur][U_LC], NL, v->lc);
    F3(U_Amb, m->amb[0], m->amb[1], m->amb[2]); F3(U_KC, m->kc[0], m->kc[1], m->kc[2]); F3(U_FogC, m->fog[0], m->fog[1], m->fog[2]);
    F3(U_Key, m->kx * v->vw, m->ky * 192.f, m->kx >= 0 ? 1 : 0); F4(U_Fog, s ? s->fog : 0, m->fa, v->time, v->camx);
    bind(2, tNoise);
}
/* slot i's face. kind 4: without light. */
static float dim;
static void face(int i, const view *v, int lit, int kind, int flat, int flip)
{
    const slot *s = &S[i];
    use(lit ? P_FACEL : P_FACE);
    view_uniforms(v, flat, flip);
    if (lit) light_uniforms(v, s);
    int refl = !v->flat && (kind == 1 || kind == 2);
    F2(U_Rows, row0, row1); F1(U_Z, s->z); F4(U_Xf, 1, 0, 0, 0); F4(U_Refl, kind == 2 && s->kind == 2 && v->lo <= 0 ? s->lo : v->lo, kind == 2 && s->kind == 2 && v->hi >= v->vw ? s->hi : v->hi, refl, dim);
    if (kind == 2 && s->kind == 2) F2(U_ReflY, s->top, s->bot); else F2(U_ReflY, 0, 192);
    if (refl) F4(U_Rect, -230, -130, v->vw + 230, 322);
    else if (kind == 3) F4(U_Rect, fmaxf(s->x0, -M0), fmaxf(s->y0, -V0), fminf(s->x1, v->vw + M0), fminf(s->y1, TH - V0)); else F4(U_Rect, 0, 0, v->vw, 192);
    if (kind == 1 && !v->flat) F4(U_Xf, .94f, v->scx, v->scy, 0);
    F1(U_Soft, lit && kind < 4 && (kind == 1 || s->depth > .55f) ? 1 : 0);
    int a = 0, b = 0; float oa = 6, ob = 6;                 /* what stands in front of it throws a soft shadow */
    if (lit && kind < 4) for (int k = i + 1; k < HUD && !b; k++) if (S[k].used && S[k].depth < s->depth + .001f && S[k].kind != 5) { float o = S[k].kind == 3 ? 2.2f : 6.f; if (!a) { a = k; oa = o; } else { b = k; ob = o; } }
    F4(U_Lay, s->depth, kind, a ? .5f : 0, b ? .5f : 0); F4(U_ShOff, oa * .5f, oa * .55f, ob * .5f, ob * .55f);
    bind(3, tC[i]); bind(4, tM[i]); bind(5, tN[i]); bind(7, tB[a ? a : i]); bind(8, tB[b ? b : i]);
    gl(DrawArrays)(GL_TRIANGLE_STRIP, 0, 4);
}
static void walls(int i, const view *v, int lit)
{
    const slot *s = &S[i]; int lay = s->kind == 2;
    use(lit ? P_WALLL : P_WALL); view_uniforms(v, 0, 0); if (lit) light_uniforms(v, s);
    F1(U_Z, s->z); F1(U_Th, s->th); F4(U_Refl, lay && v->lo <= 0 ? s->lo : v->lo, lay && v->hi >= v->vw ? s->hi : v->hi, lay, 0); F4(U_Lay, s->depth, s->kind, 0, 0);
    if (lay) F2(U_ReflY, s->top, s->bot); else F2(U_ReflY, 0, 192);
    int x0 = lay ? -90 : (int)floorf(fmaxf(s->x0, -M0)) - 1, x1 = lay ? (int)v->vw + 90 : (int)ceilf(fminf(s->x1, v->vw + M0)) + 1;
    int y0 = lay ? -V0 : (int)floorf(fmaxf(s->y0, -V0)), y1 = lay ? TH - V0 : (int)ceilf(fminf(s->y1, TH - V0)) + 1;
    int cw = x1 - x0, ch = y1 - y0;
    if (cw <= 0 || ch <= 0) return;
    if (cw > NCX) cw = NCX;
    if (ch > NCY) ch = NCY;
    gl(Uniform4i)(loc[cur][U_Cells], x0, y0, cw, ch);
    bind(3, tC[i]); bind(4, tM[i]); bind(5, tN[i]); bind(9, tB[i]);
    for (int d = 0; d < 2; d++) { gl(Uniform1i)(loc[cur][U_Dir], d); gl(DrawElements)(GL_TRIANGLES, cw * ch * 6, GL_UNSIGNED_INT, NULL); }
}

static void turned(float *r, float yaw, float pitch)
{
    float a = yaw * .01745329f, b = pitch * .01745329f, ca = cosf(a), sa = sinf(a), cb = cosf(b), sb = sinf(b);
    float R[9] = { ca, sb * sa, -cb * sa, 0, cb, sb, sa, -sb * ca, cb * ca };     /* by columns: about y, then x */
    memcpy(r, R, sizeof R);
}
static float cYaw, cPitch, cZoom = 1.f, cOn;
static double clock_;
static uint32_t ovc[192 * CAP_ROW], wor[192 * CAP_ROW];

int pgl_draw(const por_frm *f, const pgl_opts *o, unsigned target, int w, int h, int flip, float dt)
{
    if (!ready || !f || w <= 0 || h <= 0) return 0;
    const por_cap *c = f->cap;
    int modes = f->state == 2 && c && c->npoly && f->layered == 192 && c->extra == f->extra, fw = f->w;
    if (fw < 256 || fw > 352) return 0;
    if (dt > .25f && dt < 5.f) dt = .25f;
    clock_ += dt; if (clock_ > 3600.) clock_ -= 3600.;
    {   /* the camera glides to its place */
        static const float to[3][3] = { {0, 0, 1}, {0, 16, 1}, {18, -10, 1.05f} };
        const int vv = !PGL_VIEW3 || o->view < 0 || o->view > 2 ? 0 : o->view;
        const float *g = to[vv]; float k = 1.f - expf(-dt * 7.f);
        cYaw += (g[0] - cYaw) * k; cPitch += (g[1] - cPitch) * k; cZoom += (g[2] - cZoom) * k; cOn = fabsf(cYaw) + fabsf(cPitch);
        if (!vv && cOn < .06f) cYaw = cPitch = 0, cZoom = 1, cOn = 0;
    }
    int vw3 = cOn > 0, lit = o->light, hi = o->sharp || vw3;
    view v; memset(&v, 0, sizeof v);
    v.vw = (float)fw; v.time = (float)clock_; v.flat = !vw3; v.zoom = cZoom; v.lo = 0; v.hi = v.vw; v.rot[0] = v.rot[4] = v.rot[8] = 1;
    gl(Disable)(GL_CULL_FACE); gl(Disable)(GL_SCISSOR_TEST); gl(Disable)(GL_STENCIL_TEST); gl(Disable)(GL_DEPTH_TEST); gl(Disable)(GL_BLEND);
    gl(DepthMask)(GL_TRUE); gl(ColorMask)(GL_TRUE, GL_TRUE, GL_TRUE, GL_TRUE); gl(ClearColor)(0, 0, 0, 0); gl(BindVertexArray)(vao0);

    row0 = V0; row1 = V0 + 191; if (modes && vw3) { row0 -= (float)(c->up < V0 ? c->up : V0); row1 = fminf(row1 + (float)c->down, TH - 1); }
    if (!modes) {           /* a page, a film: the core's own picture */
        put2d(tC[PAGE], f->pic, fw);
        gl(BindFramebuffer)(GL_FRAMEBUFFER, target); gl(Viewport)(0, 0, w, h);
        v.flat = 1; face(PAGE, &v, 0, 4, 1, flip);
        snprintf(about, sizeof about, "page (state %d, %d polygons, %d lines)", f->state, c ? c->npoly : -1, f->layered);
        return 1;
    }

    /* what it's made of */
    order_slots(c, v.vw, vw3); lamps_settle(c, v.vw, dt); upload(c);
    gl(BindBuffer)(GL_ARRAY_BUFFER, vbo); gl(BufferData)(GL_ARRAY_BUFFER, (GLsizeiptr)(sizeof(vtx) * (size_t)nv), V, GL_STREAM_DRAW);
    int ol = c->valid && c->out_l > 0 ? c->out_l : 0, or_ = c->valid && c->out_r > 0 ? c->out_r : 0;
    if (ol > fw / 2) ol = fw / 2;
    if (or_ > fw / 2) or_ = fw / 2;
    static mood md; static float bare, out = 1.f, seen = .3f; static uint32_t room = ~0u;
    static float inroom;        /* seconds in this room with a picture: a new room starts at its own light, through its fade too */
    if (c->room != room) { inroom = 0; room = c->room; memset(FX, 0, sizeof FX); }
    md = *mood_for(c->area, c->sector); v.m = &md; v.camx = (float)c->camx / 4096.f;
    {   /* 0.69: the art has its own colours, so a mood only leans on them; how dark the game's own picture is, and whether
         * there's a sky or a street in sight, decide how much fog and sun it gets */
        const uint8_t *g = (const uint8_t *)f->pic; uint32_t sum = 0, cnt = 0;
        for (int y = 36; y < 192; y += 5) for (int x = y % 4; x < fw; x += 4) { const uint8_t *q = g + (y * fw + x) * 4; sum += (uint32_t)q[0] + q[1] + q[2]; cnt++; }
        const float now = (float)sum / (float)cnt / 765.f, k = inroom < .3f ? 1.f : 1.f - expf(-dt * 3.f);
        seen += (now - seen) * k;
        float open = (float)S[0].used; for (int i = 1; i < HUD; i++) if (S[i].used && S[i].kind == 5) open = 1;
        out += (open - out) * k;
        float a = (md.amb[0] + md.amb[1] + md.amb[2]) / 3.f, b = (md.fog[0] + md.fog[1] + md.fog[2]) / 3.f, d = (md.kc[0] + md.kc[1] + md.kc[2]) / 3.f, m = fmaxf(md.lamp[0], fmaxf(md.lamp[1], md.lamp[2]));
        for (int i = 0; i < 3; i++) { md.amb[i] = a + (md.amb[i] - a) * .4f; md.fog[i] = b + (md.fog[i] - b) * .7f; md.kc[i] = d + (md.kc[i] - d) * .6f; md.lamp[i] = m + (md.lamp[i] - m) * .95f; }
        float lit_ = fminf(1.f, fmaxf(0.f, (seen - .04f) / .10f)); md.shaft *= lit_; md.fa *= .4f + .6f * lit_;
        if (c->area == 1 || c->area == 2) md.fa *= .45f + .55f * out;      /* their shops and stations have no weather */
    }
    {   /* the moods count on lamps: with few or none in sight a room is lit more evenly */
        float lum = md.amb[0] * .3f + md.amb[1] * .59f + md.amb[2] * .11f, up, sum = 0;
        for (int i = 0; i < nlamp; i++) sum += lampk[i];
        bare += (fmaxf(0.f, 1.f - sum / 4.f) - bare) * (inroom < .3f ? 1.f : 1.f - expf(-dt * 3.f)); if (seen > .02f) inroom += dt;
        up = fmaxf(1.f, (.80f + .10f * bare) / lum);
        for (int k = 0; k < 3; k++) md.amb[k] *= up;
    }
    {
        turned(v.rot, cYaw, cPitch); v.scx = cYaw * -.45f; v.scy = cPitch * -.3f;
    }
    for (int i = 0; i < nlamp; i++) {
        const float at = (lampx[i] + v.camx) * .13f;     /* its own flicker, by its place */
        float fl = (1.75f + .16f * sinf(v.time * 11.f + at) + .1f * sinf(v.time * 23.f + at * .7f)) * lampk[i];
        v.l[i * 4] = lampx[i]; v.l[i * 4 + 1] = lampy[i]; v.l[i * 4 + 2] = v.m->reach; for (int k = 0; k < 3; k++) v.lc[i * 3 + k] = v.m->lamp[k] * fl;
    }
    v.nl = nlamp;
    glow_ease(dt);              /* effects light their surroundings */
    for (int j = 0; j < NL - 7; j++) if (FX[j].e > .02f) {
        int i = v.nl++; v.l[i * 4] = FX[j].x; v.l[i * 4 + 1] = FX[j].y; v.l[i * 4 + 2] = 46.f + 26.f * FX[j].e;
        for (int k = 0; k < 3; k++) v.lc[i * 3 + k] = (.12f + .88f * FX[j].c[k]) * FX[j].e * .62f;
    }

    /* each slot at the DS's size */
    for (int i = 0; i < 16; i++) {
        slot *s = &S[i];
        if (!s->used || (i < HUD && s->kind == 5 && hi && !lit && !vw3)) continue;
        aim(fb1, tC[i], tM[i], rb1, TW, TH); gl(ClearStencil)(0); gl(Clear)(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT | GL_STENCIL_BUFFER_BIT);
        use(P_POLY); F1(U_M, M0); bind(0, tVram); bind(1, tPal);
        draw_runs(s, 1);
        if (i == HUD || !(lit || vw3)) continue;
        use(P_NORM); F1(U_Flip, 1); F2(U_Rows, row0, row1); F1(U_Runs, vw3); bind(3, tC[i]); pass(vw3 ? tTmp : tN[i], TW, TH);
        if (vw3) { use(P_THICK); F1(U_Flip, 1); bind(3, tTmp); pass(tN[i], TW, TH); }
        use(P_BLUR); F1(U_Flip, 1); F1(U_Sig, s->kind == 3 ? 1.6f : 2.6f); F1(U_Cut, s->kind == 3); F2(U_Rows, (row0 + .5f) / TH, (row1 + .5f) / TH); bind(4, tM[i]);
        F2(U_Step, 1.f / TW, 0); bind(3, tC[i]); pass(tTmp, TW, TH);
        F1(U_Cut, 0); F2(U_Step, 0, 1.f / TH); bind(3, tTmp); pass(tB[i], TW, TH);
    }
    /* the 2D over it; sprites that stand in the room go with the room under a camera */
    const uint32_t *ov = f->ov; int world = 0; float wx0 = 1e9f, wx1 = -1e9f, wy0 = 1e9f, wy1 = -1e9f;
    if (vw3 && f->nbox) {
        memcpy(ovc, f->ov, (size_t)fw * 192 * 4); memset(wor, 0, (size_t)fw * 192 * 4); ov = ovc;
        for (int i = 0; i < f->nbox; i++) for (int y = f->box[i].y; y < f->box[i].y + f->box[i].h; y++) for (int x = f->box[i].x; x < f->box[i].x + f->box[i].w; x++) {
            if (x < 0 || y < 0 || x >= fw || y >= 192 || !ovc[y * fw + x]) continue;
            wor[y * fw + x] = ovc[y * fw + x]; ovc[y * fw + x] = 0; world = 1;
            if ((float)x < wx0) wx0 = (float)x;
            if ((float)x + 1 > wx1) wx1 = (float)x + 1;
            if ((float)y < wy0) wy0 = (float)y;
            if ((float)y + 1 > wy1) wy1 = (float)y + 1;
        }
    }
    put2d(tC[PAGE], ov, fw);

    /* put together */
    scene_size(w, h);
    aim(fbScene, tScene, tBr, rbScene, w, h); gl(Clear)(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
    if (ol) v.lo = (float)ol;
    if (or_) v.hi = v.vw - (float)or_;
    if (vw3 && !S[0].used) {        /* what shows where the layers part: the room itself, straight on and dark */
        gl(Enable)(GL_BLEND); gl(BlendFunc)(GL_ONE, GL_ONE_MINUS_SRC_ALPHA); dim = .62f;
        for (int i = 0; i < HUD; i++) if (S[i].used && (S[i].kind == 2 || (S[i].kind == 3 && S[i].z > 50.f))) face(i, &v, lit, S[i].kind, 1, 0);
        dim = 0;
    }
    for (int i = 0; i < HUD; i++) {
        slot *s = &S[i];
        if (!s->used) continue;
        gl(BlendFunc)(GL_ONE, GL_ONE_MINUS_SRC_ALPHA);
        if (s->kind == 5 && hi) {
            if (vw3 && !S[0].used) { gl(Enable)(GL_BLEND); s->kind = 1; face(i, &v, lit, 1, 1, 0); s->kind = 5; }      /* past its ends */
            gl(DepthMask)(GL_TRUE); if (!vw3) gl(Clear)(GL_DEPTH_BUFFER_BIT);
            use(lit ? P_HIL : P_HI); view_uniforms(&v, 0, 0); F1(U_Flat, 0); if (lit) light_uniforms(&v, s);
            float w0 = 1e9f; for (int r = 0; r < s->nr; r++) for (int k = 0; k < s->r[r].n; k++) { float q = V[s->r[r].first + k].w; if (q > .5f && q < w0) w0 = q; }
            /* it turns about its own nearest wall at the ground, so that it stays where it stands */
            if (vw3) { float R[9]; turned(R, cYaw, cPitch * .4f); gl(UniformMatrix3fv)(loc[cur][U_Rot], 1, GL_FALSE, R); }
            if (vw3) F4(U_Cam, v.vw * .5f, 160, s->z + 20.f, v.zoom * (1.f + .05f * fminf(1.f, cOn / 10.f)));
            F4(U_P, s->z, w0, .4f, vw3); bind(0, tVram); bind(1, tPal);
            draw_runs(s, 0);
            if (vw3) { gl(DepthMask)(GL_TRUE); gl(Clear)(GL_DEPTH_BUFFER_BIT); }      /* the layers in front cover it whole: turned about another point, it came through them */
            continue;
        }
        gl(Enable)(GL_BLEND);
        if (vw3 && s->kind != 1) {
            gl(Enable)(GL_DEPTH_TEST);
            if (s->kind == 2 || s->kind == 3) { gl(Disable)(GL_BLEND); gl(DepthFunc)(GL_LESS); walls(i, &v, lit); gl(Enable)(GL_BLEND); }
            gl(DepthFunc)(GL_LEQUAL);
        }
        face(i, &v, lit, s->kind == 5 ? 2 : s->kind, !vw3 || s->kind == 1, 0);
        gl(Disable)(GL_DEPTH_TEST);
    }
    if (world) {
        put2d(tWorld, wor, fw); slot k = S[PAGE]; GLuint was = tC[PAGE];
        S[PAGE].x0 = wx0; S[PAGE].x1 = wx1; S[PAGE].y0 = wy0; S[PAGE].y1 = wy1; S[PAGE].z = -5; tC[PAGE] = tWorld;
        gl(Enable)(GL_BLEND); face(PAGE, &v, 0, 3, 0, 0); S[PAGE] = k; tC[PAGE] = was;
    }
    gl(Disable)(GL_BLEND);
    if (lit) {
        int qw = (w + 3) / 4, qh = (h + 3) / 4, pw = (w + 15) / 16, ph = (h + 15) / 16; float k = (float)h / 192.f;
        use(P_BRIGHT); F1(U_Flip, 1); F2(U_Step, 1.f / (float)w, 1.f / (float)h); bind(3, tScene); bind(4, tBr); pass(tQ[0], qw, qh);
        use(P_BLUR); F1(U_Flip, 1); F1(U_Cut, 0); F2(U_Rows, 0, 1); bind(4, tBr); F1(U_Sig, 2.2f * k / 4.f);
        F2(U_Step, 1.f / (float)qw, 0); bind(3, tQ[0]); pass(tQ[1], qw, qh); F2(U_Step, 0, 1.f / (float)qh); bind(3, tQ[1]); pass(tQ[2], qw, qh);
        F1(U_Sig, 9.f * k / 16.f); F2(U_Step, 1.f / (float)pw, 0); bind(3, tQ[2]); pass(tQ[3], pw, ph); F2(U_Step, 0, 1.f / (float)ph); bind(3, tQ[3]); pass(tQ[4], pw, ph);
    }
    gl(BindFramebuffer)(GL_FRAMEBUFFER, target); gl(Viewport)(0, 0, w, h);
    use(lit ? P_FINL : P_FIN); F1(U_Flip, flip ? -1 : 1); F1(U_VWc, v.vw); F1(U_Time, v.time); F1(U_Shaft, v.m->shaft);
    if (lit) light_uniforms(&v, NULL);
    bind(3, tScene); bind(10, lit ? tQ[2] : tScene); bind(11, lit ? tQ[4] : tScene);
    gl(DrawArrays)(GL_TRIANGLES, 0, 3);
    gl(Enable)(GL_BLEND);
    if (lit) {
        use(P_DUST); F1(U_Flip, flip ? -1 : 1); F1(U_VWc, v.vw); light_uniforms(&v, NULL); gl(BlendFunc)(GL_ONE, GL_ONE);
        F4(U_Dust, h, v.time, v.m->nd, 0); F2(U_Scroll, v.camx / v.vw, (float)c->camy / 4096.f / 192.f); F3(U_DustC, v.m->dust[0], v.m->dust[1], v.m->dust[2]);
        gl(DrawArrays)(GL_POINTS, 0, v.m->nd);
    }
    gl(BlendFunc)(GL_ONE, GL_ONE_MINUS_SRC_ALPHA);
    v.flat = 1;
    if (S[HUD].used) face(HUD, &v, 0, 4, 1, flip);
    face(PAGE, &v, 0, 4, 1, flip);
    gl(Disable)(GL_BLEND);
    if (ol || or_) {        /* the border beside a narrow room */
        put2d(tWorld, f->pic, fw); GLuint was = tC[PAGE]; tC[PAGE] = tWorld;
        for (int k = 0; k < 2; k++) if (k ? or_ : ol) {
            slot sv = S[PAGE]; S[PAGE].x0 = k ? v.vw - (float)or_ : 0; S[PAGE].x1 = k ? v.vw : (float)ol; S[PAGE].y0 = 0; S[PAGE].y1 = 192;
            face(PAGE, &v, 0, 3, 1, flip); S[PAGE] = sv;
        }
        tC[PAGE] = was;
    }
    int m = snprintf(about, sizeof about, "area %d/%d/%d polys %d cam %d %d lamps %d fx %d out %d %d;", c->area, c->sector, c->roomno, c->npoly, c->camx >> 12, c->camy >> 12, nlamp, fxn, ol, or_);
    for (int i = 0; i < 16; i++) if (S[i].used && m < (int)sizeof about - 40) m += snprintf(about + m, sizeof about - (size_t)m, " %d:%s@%.3f/%.0f", i, (const char *[]){"?", "sky", "layer", "things", "hud", "persp"}[S[i].kind], (double)S[i].ndc, (double)S[i].z);
    return 2;
}
