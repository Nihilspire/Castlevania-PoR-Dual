/* Portrait of Ruin Dual 0.66: SCREEN LOOK over a finished picture (look.h). The shader is the Link page's own text
 * (app/assets/link/screen.js, BODY): tools/mkglsl.py copies it into glsl.h, so the two screens can't drift apart.
 * Our other Dual and Link apps have the same one (the playbook's Screen look). */
#include <stddef.h>
#include <stdio.h>
#include <string.h>
#include <GLES3/gl3.h>
#include "look.h"
#include "look_glsl.h"

#define FUNCS(X) X(ActiveTexture) X(AttachShader) X(BindAttribLocation) X(BindBuffer) X(BindFramebuffer) X(BindTexture) X(BindVertexArray) \
    X(BufferData) X(ColorMask) X(CompileShader) X(CreateProgram) X(CreateShader) X(DeleteShader) X(DeleteTextures) X(DepthMask) X(Disable) \
    X(DrawArrays) X(EnableVertexAttribArray) X(FramebufferTexture2D) X(GenBuffers) X(GenFramebuffers) X(GenTextures) X(GenVertexArrays) \
    X(GetProgramiv) X(GetShaderInfoLog) X(GetShaderiv) X(GetUniformLocation) X(LinkProgram) X(PixelStorei) X(ShaderSource) \
    X(TexImage2D) X(TexParameteri) X(TexSubImage2D) X(Uniform1f) X(Uniform1i) X(Uniform3f) X(Uniform4f) X(UseProgram) X(VertexAttribPointer) X(Viewport)
#define X(n) static __typeof__(gl##n) *p_##n;
FUNCS(X)
#undef X
#define gl(n) p_##n

#define UNIT 12                 /* a texture unit of its own: por_gl.c uses 0 to 11 */
static GLuint prog, vao, vbo, tPx, tTo, fbTo;
static GLint uS, uK, uFlip;
static int pw, ph, tw, th;
static char err[600];

static GLuint sh(GLenum type, const char *text)
{
    GLuint s = gl(CreateShader)(type); GLint ok = 0;
    gl(ShaderSource)(s, 1, &text, NULL); gl(CompileShader)(s); gl(GetShaderiv)(s, GL_COMPILE_STATUS, &ok);
    if (!ok) gl(GetShaderInfoLog)(s, sizeof err, NULL, err);
    return ok ? s : 0;
}
static void params(int filter)
{
    gl(TexParameteri)(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, filter); gl(TexParameteri)(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, filter);
    gl(TexParameteri)(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE); gl(TexParameteri)(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
}

int look_init(void *(*get)(const char *))
{
    look_gone(); err[0] = 0;
#define X(n) if (!(p_##n = (__typeof__(gl##n) *)get("gl" #n))) { snprintf(err, sizeof err, "no gl" #n); return 0; }
    FUNCS(X)
#undef X
    /* the pictures here have row 0 at the top, and so does vUv; only a window is turned over */
    GLuint a = sh(GL_VERTEX_SHADER, "attribute vec2 aPos;\nvarying vec2 vUv;\nuniform float uFlip;\n"
                  "void main(){ vUv = aPos * .5 + .5; gl_Position = vec4(aPos.x, aPos.y * uFlip, 0., 1.); }\n");
    GLuint b = a ? sh(GL_FRAGMENT_SHADER, "precision highp float;\nvarying vec2 vUv;\n" GLSL_look) : 0;
    if (!b) return 0;
    GLuint p = gl(CreateProgram)(); GLint ok = 0;
    gl(AttachShader)(p, a); gl(AttachShader)(p, b); gl(BindAttribLocation)(p, 0, "aPos"); gl(LinkProgram)(p); gl(GetProgramiv)(p, GL_LINK_STATUS, &ok);
    gl(DeleteShader)(a); gl(DeleteShader)(b);
    if (!ok) { snprintf(err, sizeof err, "the look's shader doesn't link"); return 0; }
    static const float quad[8] = { -1, -1, 1, -1, -1, 1, 1, 1 };
    gl(GenVertexArrays)(1, &vao); gl(BindVertexArray)(vao); gl(GenBuffers)(1, &vbo); gl(BindBuffer)(GL_ARRAY_BUFFER, vbo);
    gl(BufferData)(GL_ARRAY_BUFFER, sizeof quad, quad, GL_STATIC_DRAW);
    gl(EnableVertexAttribArray)(0); gl(VertexAttribPointer)(0, 2, GL_FLOAT, GL_FALSE, 0, NULL); gl(BindVertexArray)(0);
    gl(UseProgram)(p); uS = gl(GetUniformLocation)(p, "uS"); uK = gl(GetUniformLocation)(p, "uK"); uFlip = gl(GetUniformLocation)(p, "uFlip");
    gl(Uniform1i)(gl(GetUniformLocation)(p, "uA"), UNIT);
    prog = p;
    return 1;
}

unsigned look_pixels(const uint32_t *px, int w, int h, int smooth)
{
    gl(ActiveTexture)(GL_TEXTURE0 + UNIT);
    if (!tPx) gl(GenTextures)(1, &tPx);
    gl(BindTexture)(GL_TEXTURE_2D, tPx); params(smooth ? GL_LINEAR : GL_NEAREST); gl(PixelStorei)(GL_UNPACK_ALIGNMENT, 4);
    if (pw != w || ph != h) gl(TexImage2D)(GL_TEXTURE_2D, 0, GL_RGBA8, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, px);
    else gl(TexSubImage2D)(GL_TEXTURE_2D, 0, 0, 0, w, h, GL_RGBA, GL_UNSIGNED_BYTE, px);
    pw = w; ph = h; gl(PixelStorei)(GL_UNPACK_ALIGNMENT, 1);
    return tPx;
}

unsigned look_target(int w, int h, unsigned *tex)
{
    if (!tTo || tw != w || th != h) {
        gl(ActiveTexture)(GL_TEXTURE0 + UNIT);
        if (tTo) gl(DeleteTextures)(1, &tTo);
        if (!fbTo) gl(GenFramebuffers)(1, &fbTo);
        gl(GenTextures)(1, &tTo); gl(BindTexture)(GL_TEXTURE_2D, tTo); params(GL_LINEAR);
        gl(TexImage2D)(GL_TEXTURE_2D, 0, GL_RGBA8, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, NULL);
        gl(BindFramebuffer)(GL_FRAMEBUFFER, fbTo); gl(FramebufferTexture2D)(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, tTo, 0);
        tw = w; th = h;
    }
    *tex = tTo;
    return fbTo;
}

void look_draw(int kind, unsigned tex, int gw, int gh, unsigned to, int W, int H, int flip)
{
    float px = (float)W / (float)gw, py = (float)H / (float)gh, k = ((px < py ? px : py) - 1.5f) / 1.5f;
    if (!prog) return;
    gl(BindFramebuffer)(GL_FRAMEBUFFER, to); gl(Viewport)(0, 0, W, H);
    gl(Disable)(GL_BLEND); gl(Disable)(GL_DEPTH_TEST); gl(Disable)(GL_STENCIL_TEST); gl(Disable)(GL_CULL_FACE); gl(Disable)(GL_SCISSOR_TEST);
    gl(ColorMask)(GL_TRUE, GL_TRUE, GL_TRUE, GL_TRUE);
    gl(ActiveTexture)(GL_TEXTURE0 + UNIT); gl(BindTexture)(GL_TEXTURE_2D, tex);
    gl(UseProgram)(prog); gl(BindVertexArray)(vao);
    gl(Uniform1f)(uFlip, flip ? -1.f : 1.f); gl(Uniform4f)(uS, (float)gw, (float)gh, (float)W, (float)H);
    /* the pattern needs 3 screen pixels to a game pixel; under that there's less and less of it, none at 1.5 */
    gl(Uniform3f)(uK, kind >= LOOK_CRT ? 2.f : 1.f, kind == LOOK_CRT ? 1.f : 0.f, k < 0 ? 0 : k > 1 ? 1 : k);
    gl(DrawArrays)(GL_TRIANGLE_STRIP, 0, 4); gl(BindVertexArray)(0);
}

void look_gone(void) { prog = vao = vbo = tPx = tTo = fbTo = 0; pw = ph = tw = th = 0; }
const char *look_error(void) { return err[0] ? err : "?"; }
