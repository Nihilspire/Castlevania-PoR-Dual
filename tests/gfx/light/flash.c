/* HD-2D LIGHT over a take, frame by frame: what the light itself adds, against the game's own picture.
 * flash OUTDIR DT < names : a line a frame "n r up upx upy dn white wash pop popx popy lum0 lum1 nlamp nfx fxsum"; pictures (game | light) of frames past a limit
 * up / dn: most a 16 x 12 block is over / under the game's; pop: most a block's light changed since the frame before where the game's picture stood still */
#define main gltest_main
#include "gltest.c"
#undef main
#include "por_gl.c"
#define BW 16
#define BH 12
static float L(const uint8_t *p) { return .299f * p[0] + .587f * p[1] + .114f * p[2]; }
static int cmpf(const void *a, const void *b) { float x = *(const float *)a, y = *(const float *)b; return x < y ? -1 : x > y; }
int main(int argc, char **argv)
{
    PFNEGLGETPLATFORMDISPLAYEXTPROC gp = (PFNEGLGETPLATFORMDISPLAYEXTPROC)eglGetProcAddress("eglGetPlatformDisplayEXT");
    EGLDisplay d = gp(EGL_PLATFORM_SURFACELESS_MESA, EGL_DEFAULT_DISPLAY, NULL); EGLint n; EGLConfig cf;
    eglInitialize(d, NULL, NULL); eglBindAPI(EGL_OPENGL_ES_API);
    EGLint ca[] = { EGL_RENDERABLE_TYPE, EGL_OPENGL_ES3_BIT, EGL_SURFACE_TYPE, 0, EGL_NONE }, xa[] = { EGL_CONTEXT_MAJOR_VERSION, 3, EGL_CONTEXT_MINOR_VERSION, 0, EGL_NONE };
    eglChooseConfig(d, ca, &cf, 1, &n); EGLContext x = eglCreateContext(d, cf, EGL_NO_CONTEXT, xa); eglMakeCurrent(d, EGL_NO_SURFACE, EGL_NO_SURFACE, x);
    if (!pgl_init((void *(*)(const char *))eglGetProcAddress)) { printf("init: %s\n", pgl_error()); return 1; }
    const char *out = argv[1]; float dt = (float)atof(argv[2]); (void)argc; pgl_opts o = opts("light"); GLuint fb = 0; int tw = 0, no = 0; char nm[500];
    static float g0[16][32], a0[16][32], am0[16][32][BW * BH]; int have = 0, w0 = 0;
    while (fgets(nm, sizeof nm, stdin)) {
        nm[strcspn(nm, "\n")] = 0; if (!strcmp(nm, "sync")) { printf("sync\n"); fflush(stdout); continue; }
        if (!load(nm)) { printf("%d bad\n", no++); have = 0; continue; }
        int W = F_.w; if (tw != W) { fb = target(W, 192); tw = W; }
        int r = pgl_draw(&F_, &o, fb, W, 192, 0, no ? dt : 10.f); glBindFramebuffer(GL_FRAMEBUFFER, fb); glPixelStorei(GL_PACK_ALIGNMENT, 1); glReadPixels(0, 0, W, 192, GL_RGBA, GL_UNSIGNED_BYTE, px);
        const uint8_t *G = (const uint8_t *)F_.pic; static float g[16][32], a[16][32], am[16][32][BW * BH], fa[192 * 512], fz[192 * 512]; float up = -999, dn = 999, pop = 0, sa = 0, sz = 0; int ux = 0, uy = 0, qx = 0, qy = 0, wa = 0, wz = 0, k = 0;
        for (int y = 36; y < 192; y++) for (int q = 0; q < W; q++) { const uint8_t *A = G + (y * W + q) * 4, *Z = px + (y * W + q) * 4; fa[k] = L(A); fz[k] = L(Z); sa += fa[k]; sz += fz[k]; k++;
            wa += A[0] > 215 && A[1] > 215 && A[2] > 215; wz += Z[0] > 215 && Z[1] > 215 && Z[2] > 215; }
        for (int by = 3; by < 16; by++) for (int bx = 0; bx < W / BW && bx < 32; bx++) {
            float s = 0, t = 0, mv = 0; for (int y = 0; y < BH; y++) for (int q = 0; q < BW; q++) { int i = ((by * BH + y) * W + bx * BW + q) * 4; float v = L(G + i); s += v; t += L(px + i); float e = fabsf(v - am0[by][bx][y * BW + q]); if (e > mv) mv = e; am[by][bx][y * BW + q] = v; }
            s /= BW * BH; t /= BW * BH; a[by][bx] = s; g[by][bx] = t - s;
            if (t - s > up) { up = t - s; ux = bx * BW; uy = by * BH; } if (t - s < dn) dn = t - s;
            if (have && w0 == W && mv < 8) { float e = fabsf(g[by][bx] - g0[by][bx]); if (e > pop) { pop = e; qx = bx * BW; qy = by * BH; } }
        }
        memcpy(g0, g, sizeof g); memcpy(a0, a, sizeof a); memcpy(am0, am, sizeof am); have = r == 2; w0 = W;
        qsort(fa, (size_t)k, 4, cmpf); qsort(fz, (size_t)k, 4, cmpf); float wh = 100.f * (float)(wz - wa) / (float)k, wash = fz[k / 20] - fa[k / 20], fs = 0; int nf = 0;
        for (int i = 0; i < NL - 7; i++) if (FX[i].e > .02f) { nf++; fs += FX[i].e; }
        printf("%d %d %.0f %d %d %.0f %.1f %.0f %.0f %d %d %.0f %.0f %d %d %.2f\n", no, r, up, ux, uy, dn, wh, wash, pop, qx, qy, sa / (float)k, sz / (float)k, nlamp, nf, fs);
        if (r == 2 && (up > 55 || wh > 2 || pop > 12 || wash > 12 || dn < -60 || getenv("ALL"))) {
            char f[600]; snprintf(f, sizeof f, "%s/%05d.ppm", out, no); FILE *p = fopen(f, "wb");
            if (p) { fprintf(p, "P6\n%d 192\n255\n", W * 2); for (int y = 0; y < 192; y++) { for (int q = 0; q < W; q++) fwrite(G + (y * W + q) * 4, 1, 3, p); for (int q = 0; q < W; q++) fwrite(px + (y * W + q) * 4, 1, 3, p); } fclose(p); }
        }
        no++;
    }
    return 0;
}
