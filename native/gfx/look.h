/* Portrait of Ruin Dual 0.66: SCREEN LOOK (LCD grid, CRT) over a finished picture (OpenGL ES 2 or 3, look.c). */
#ifndef POR_LOOK_H
#define POR_LOOK_H
#include <stdint.h>
enum { LOOK_OFF, LOOK_LCD, LOOK_CRT, LOOK_CRTFLAT };
/* get: looks a GL function up by name. 1 when it's ready; else look_error says why. */
int look_init(void *(*get)(const char *));
/* a DS picture (w x h, 0xAABBGGRR, row 0 at the top) as the source; smooth: its pixels run into each other */
unsigned look_pixels(const uint32_t *px, int w, int h, int smooth);
/* a picture w x h to draw into instead (row 0 at the top): its framebuffer; *tex is the source */
unsigned look_target(int w, int h, unsigned *tex);
/* the source into the framebuffer `to` (W x H; flip: its row 0 is the bottom, a window), gw x gh game pixels in it */
void look_draw(int kind, unsigned tex, int gw, int gh, unsigned to, int W, int H, int flip);
void look_gone(void);
const char *look_error(void);
#endif
