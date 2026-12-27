/* Portrait of Ruin Dual 0.66: draws the play screen with the GPU (OpenGL ES 3.0) from a frame of porcap.h.
 * Everything runs on one thread with a context current. */
#ifndef POR_GL_H
#define POR_GL_H
#include "../porcap.h"

typedef struct {
    int sharp;      /* 3D scenery at the screen's own resolution */
    int light;      /* HD-2D light */
    int view;       /* 3D view: 0 off, 1 tilt, 2 low */
} pgl_opts;

/* get: looks a GL function up by name. 1 when everything compiled. */
int pgl_init(void *(*get)(const char *));
/* f into the framebuffer `target`, w x h, turned over for a window if flip; dt seconds since the last call.
 * 2: drawn with the modes, 1: the core's own picture (a page, a film, a frame without its layers) */
int pgl_draw(const por_frm *f, const pgl_opts *o, unsigned target, int w, int h, int flip, float dt);
void pgl_gone(void);            /* the context is lost or about to go: forget every name */
const char *pgl_error(void);
/* one line about the last frame, for tests */
const char *pgl_about(void);
#endif
