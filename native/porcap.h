/* Portrait of Ruin Dual 0.66: one frame of the play screen as the GPU renderer (por_gl.c) needs it.
 *
 * The core keeps drawing every frame as before. With por_cap_on set it also hands over, for each frame:
 *  - the 3D layer's polygons in clip space, after WIDE's own moves (gpu3d/wide3d.c), with the mirrored pieces past a
 *    layer's end, x being the DS screen's (picture column = 128 * x / w + 128 + extra);
 *  - texture and texture palette memory as they were when the frame was swapped in;
 *  - everything the 2D engine shows over the 3D layer as `ov`: picture = ov.rgb + scene * (1 - ov.a), the engine's
 *    fades and blends included (gpu2d/line.c composes each line over black and over white);
 *  - the finished picture itself, for the pages and the borders.
 * porcap.c lives with the core; this header is read by both. */
#ifndef PORCAP_H
#define PORCAP_H
#include <stdint.h>

#define CAP_POLYS 5000
#define CAP_ROW 384
#define CAP_BOXES 40

typedef struct { int32_t x, y, z, w; int16_t s, t; uint16_t col, pad; } cap_vtx;
typedef struct { uint32_t attr, tex; uint16_t pal; uint8_t n, mirror; cap_vtx v[4]; } cap_poly;

typedef struct por_cap {
    uint32_t id;
    int32_t npoly, extra, valid, shift, out_l, out_r;
    int32_t camx, camy;              /* 20.12: the camera of the wide picture (it stops sooner than the game's at a room's end) */
    uint32_t room;                   /* changes with the room */
    uint8_t area, sector, roomno, state;
    uint32_t disp3d;
    cap_poly poly[CAP_POLYS];
    uint8_t tex[0x80000];
    uint8_t pal[0x18000];
    /* where each room layer really ends, picture columns (test build 2): the 3D view mirrors it only past there */
    int32_t margin, nlay, lay_id[4], lay_lo[4], lay_hi[4];
    /* the same up and down (test build 4): the rows drawn past the picture's top and bottom, and each layer's own */
    int32_t up, down, lay_top[4], lay_bot[4];
} por_cap;

typedef struct { int16_t x, y, w, h; } cap_box;

typedef struct por_frm {
    uint32_t seq;
    int32_t w, extra;                /* the picture: w x 192 */
    int32_t shift, hud;
    int32_t state;                   /* the game's state byte: 2 in play */
    int32_t layered;                 /* lines whose overlay was made (192: all of them) */
    int32_t nbox;
    cap_box box[CAP_BOXES];          /* sprites that belong to the room (pickups, damage numbers), picture columns */
    uint32_t ov[192 * CAP_ROW];      /* rows of w */
    uint32_t pic[192 * CAP_ROW];
    por_cap *cap;                    /* NULL: no 3D frame for it */
} por_frm;

/* core side */
extern volatile int por_cap_on;
void por_cap_set(int on);
/* columns past the picture's left edge the game is to draw as well (0-64; its right edge gets 16 at most): a camera
 * that looks along the room sees them. Only while capturing. */
void por_cap_set_margin(int px);
int por_cap_margin(void);
void por_cap_rows(int *up, int *down);      /* and past its top and bottom, by the same setting */
/* renderer side: the newest finished frame, held until released (one holder); NULL when none newer than `seen` */
const por_frm *por_cap_acquire(uint32_t seen);
void por_cap_release(void);
#endif
