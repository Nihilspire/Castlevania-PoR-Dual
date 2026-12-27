set -e
G=~/por-work/gfx
cat > /tmp/sv.c <<'E'

/* mockups: texture memory for a scene dump */
#include <stdio.h>
void por_scene_vram(FILE *f, gpu3d_t *c)
{
    vram_map_t *vram = &c->texture_cache->gpu->vram;
    static uint8_t zero[0x20000];
    for (int i = 0; i < 4; i++) fwrite(vram->texture[i] ? (void *)vram->texture[i] : zero, 1, 0x20000, f);
    for (int i = 0; i < 6; i++) fwrite(vram->texture_palette[i] ? (void *)vram->texture_palette[i] : zero, 1, 0x4000, f);
}
E
grep -q por_scene_vram $G/core/src/gpu/gpu3d/raster/texture.c || cat /tmp/sv.c >> $G/core/src/gpu/gpu3d/raster/texture.c
cd $G/build
O=out/host; rm -f $O/core/gpu_gpu3d_wide3d.c.o $O/core/gpu_gpu3d_raster_texture.c.o $O/core/gpu_gpu2d_line.c.o $O/app/drive.o
make -f native/Makefile TARGET=host ROOT=$G/build CORE=$G/core host 2>&1 | grep -v '^python3' | tail -15
ls -la $O/drive
