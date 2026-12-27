"""a separate copy of the core + driver with a `scene PATH` command: one frame's whole 3D input, texture memory, OAM. Never the release tree."""
import os, shutil, subprocess
H = os.path.expanduser('~'); G = H + '/por-work/gfx'; C = G + '/core'; R = G + '/build'
os.makedirs(G, exist_ok=True)
shutil.rmtree(C, ignore_errors=True); shutil.rmtree(R, ignore_errors=True)
subprocess.check_call(['cp', '-rL', '--no-preserve=links', H + '/src/seedless-core-por', C])
os.makedirs(R + '/out')
shutil.copytree(os.path.realpath(H + '/pd') + '/native', R + '/native')
shutil.copytree(H + '/.cache/por-dual-build/out/host', R + '/out/host')

def edit(f, *reps):
    t = open(f, encoding='utf-8', newline='').read()
    for a, b in reps:
        assert t.count(a) == 1, (f, t.count(a), a[:60]); t = t.replace(a, b)
    open(f, 'w', encoding='utf-8', newline='').write(t)

edit(C + '/src/gpu/gpu3d/wide3d.c',
('void por_wide3d_commit(gpu3d_t *ctx)\n{\n    if (in_shadow) return;\n', '''char por_scene_path[512];
static FILE *scene_f; static gpu3d_t *scene_ctx;
static void sc_put(uint32_t v) { fwrite(&v, 4, 1, scene_f); }
static void scene_batch(gpu3d_t *c)
{
    uint32_t n = c->vertex_count, nr = c->primitive_run_count, nt = c->texture_run_count;
    if (n > GPU3D_LIST_VERTICES) n = GPU3D_LIST_VERTICES;
    if (nr > GPU3D_PRIMITIVE_RUNS) nr = GPU3D_PRIMITIVE_RUNS;
    if (nt > GPU3D_TEXTURE_RUNS) nt = GPU3D_TEXTURE_RUNS;
    sc_put(0x48435442u); sc_put(n); sc_put(nr); sc_put(nt); sc_put(c->run_texture_param); sc_put(c->run_palette_base);
    fwrite(c->vertex, 16, n, scene_f);
    for (uint32_t i = 0; i < n; i++) sc_put(c->vertex_color[i]);
    fwrite(c->vertex_texcoord, 4, n, scene_f);
    for (uint32_t i = 0; i < nr; i++) { sc_put(c->primitive_run[i].polygon_attr); sc_put(c->primitive_run[i].type); sc_put(c->primitive_run[i].first_vertex); }
    for (uint32_t i = 0; i < nt; i++) { sc_put(c->texture_run[i].texture_param); sc_put(c->texture_run[i].palette_base); sc_put(c->texture_run[i].first_vertex); }
}
extern void por_scene_vram(FILE *f, gpu3d_t *c);
void por_wide3d_commit(gpu3d_t *ctx)
{
    if (in_shadow) return;
    if (scene_f) { scene_ctx = ctx; scene_batch(ctx); }
'''),
('void por_wide3d_swap(unsigned updated)\n{\n', '''void por_wide3d_swap(unsigned updated)
{
    if (scene_f) {
        sc_put(0x444e4553u);
        if (scene_ctx) { sc_put(scene_ctx->disp3dcnt); sc_put(scene_ctx->clear_color); sc_put(scene_ctx->alpha_test_ref);
            sc_put(scene_ctx->fog_color); sc_put(scene_ctx->fog_offset); fwrite(scene_ctx->fog_table, 1, 32, scene_f);
            fwrite(scene_ctx->toon_table, 2, 32, scene_f); fwrite(scene_ctx->edge_color, 2, 8, scene_f); por_scene_vram(scene_f, scene_ctx); }
        fclose(scene_f); scene_f = NULL;
    } else if (por_scene_path[0]) { scene_f = fopen(por_scene_path, "wb"); por_scene_path[0] = 0; }
'''))
t = open(C + '/src/gpu/gpu3d/raster/texture.c', encoding='utf-8').read()
i = t.index('void *vram_') if 'void *vram_' in t else -1
import re
sig = re.findall(r'.*vram->texture_palette.*|.*vram\s*=.*|.*texture_image.*', t)
print('\n'.join(sorted(set(s.strip() for s in sig)))[:1500])
print(subprocess.run("grep -rn 'texture_palette\\|texture_image' %s/src --include=*.h | head; grep -n 'include' %s/src/gpu/gpu3d/raster/texture.c | head -20; grep -n 'data0' %s/src/gpu/gpu3d/raster/texture.c | head -20" % (C, C, C), shell=True, capture_output=True, text=True).stdout)
edit(R + '/native/drive.c', ('        } else if (!strcmp(cmd, "vdump")) {', '''        } else if (!strcmp(cmd, "scene")) {
            extern char por_scene_path[512];
            snprintf(por_scene_path, sizeof por_scene_path, "%s", a1);
            if (!run_frames(3)) break;
        } else if (!strcmp(cmd, "vdump")) {'''))
edit(C + '/src/gpu/gpu2d/line.c', ('    fwrite(e->vram_window, 1, 0x80000, f);\n    fclose(f);', '    fwrite(e->vram_window, 1, 0x80000, f);\n    fwrite(e->vram_window + 0x400000, 1, 0x40000, f);\n    fclose(f);'))
