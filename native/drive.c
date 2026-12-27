/* Desktop driver for Portrait of Ruin Dual: runs the SeedlessDS core with no
 * window, stepping whole frames under the core's own control API, from a
 * script of line commands. Built for aarch64 Linux and run under qemu-aarch64
 * (the core's CPU recompiler emits ARM64 code).
 *
 *   drive rom.nds script.txt [root]      ("-" reads the script from stdin)
 *
 * root holds system/nds_bios_arm{7,9}_replacement.bin and gets User/ for
 * saves and states (default ".").
 *
 * Commands (one per line, # comments):
 *   run N [keys]          hold keys for N frames ("run N" alone releases all)
 *   tap K [n]             press K for n frames (default 2), then release 2
 *   touch X Y [n]         hold the touch screen at X,Y for n frames (default 4)
 *   stylus X Y [n] | up   the stylus there for n frames (default 1) and left down, or lifted (0.55)
 *   shot prefix           prefix_top.ppm and prefix_bot.ppm (256x192 each)
 *   wshot file.ppm        the wide main-engine picture, if wide is on
 *   dump file             main RAM, 4 MiB (0x02000000-0x023FFFFF)
 *   vdump file / vdumpb file   a screen's video memory and registers, the play screen's / the upper one's (0.32, 0.61; core, POR_HOST)
 *   save N / load N       state slot N (0-9) in User/
 *   asave N               state slot N asked for as the app asks (nds_state_save), not waited on
 *   stshot N prefix       slot N's picture as the app shows it: prefix_top.ppm, prefix_bot.ppm (0.33)
 *   peek ADDR [n]         n bytes (default 4) at a DS address, hex
 *   poke ADDR VAL [size]  write 1, 2 or 4 bytes (default 1)
 *   wait ADDR VAL [max]   run until the byte at ADDR equals VAL (max frames)
 *   wide N                wide main-engine picture: N extra pixels each side
 *   ff 0|1                fast forward off or on, as the app's toggle (0.23: nds_apply_config, bit 29, x2)
 *   rewind 0|1 [every] [mb]  REWIND off or on (0.24, core/rewind.c): a state every N frames (default 2),
 *                         the history's budget in MB (default 64)
 *   rwhold 0|1            REWIND held or let go (each frame run while held steps one state back)
 *   rwinfo                REWIND's numbers: states held, KB, a state's bytes, the last take's us, ...
 * Dev commands (POR_DEV, docs/roomscan.md; never in the release library):
 *   god 0|1               HP held at max, hits take nothing
 *   phase 0|1             no hit lands on the player (no damage, knockback or status)
 *   hold X Y | hold off   the controlled player held at room pixel X,Y each frame (pans the camera)
 *   warp A S R [X Y]      the game's own TeleportPlayer + TriggerRoomTransition: area A,
 *                         sector S, room R, at pixel X,Y (default 128,96); in play only
 *   where                 area, sector, room, room pointer, player X,Y, game state, HP
 *   settle [MAX] [N]      after a warp: run until the room transition is over, then N frames
 *   oam                   the play screen's OAM printed in the next frame drawn (core, POR_HOST)
 *   echo text             print text
 *   frames                print the frame count
 *   restart N [old]       as the app's QUIT TO TITLE then CONTINUE (0.17): quit the game, wait for
 *                         the core's teardown, nds_create again (the app's fix; "old": not, as
 *                         0.1-0.16), start the game again loading state slot N; prints the video
 *                         context (its picture pages and its mutex) after each step
 *   vctx                  print the video context
 * RetroAchievements (0.28, native/ra.c), against a mock server in this file (never the real one):
 *   ra init DIR           the client, softcore, hooked into the core; requests answered from DIR:
 *                         DIR/<r>.json for each request kind (login2, startsession, awardachievement, ping...),
 *                         DIR/achievementsets_<hash>.json for a game (none: 404 "Unknown game"); DIR/offline
 *                         present: every request fails as a dropped connection. Each request goes to
 *                         DIR/requests.log ("id url | post")
 *   ra login USER SECRET [token]   log in (password, or a token)
 *   ra load               identify this ROM and load its set
 *   ra sync [MS]          wait until every request is answered (default 3000 ms at most)
 *   ra events             print the events waiting ("raev type id points title | description")
 *   ra game | ra user     print the loaded game / the user
 *   ra reset | ra unload | ra idle | ra logout
 *   ra live 0|1           as the app before a quit / at a game's start
 *   ra offline 0|1        the mock's connection dropped (1) or back (0)
 *   quit
 * Keys: U D L R A B X Y T(start) E(select) Q(L) W(R)
 */
#define _GNU_SOURCE
#include <ctype.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

#include "seedlessds/control.h"
#include "seedlessds/nds.h"
#include <stddef.h>
#include "porcap.h"
#include "gpu/gpu2d/wide.h"
#include "frontend/video_out_gl.h"
#include "ra.h"

static nds_t *N;
static const char *rom_path;
static volatile int emu_done;
static int start_slot = -1;

static void *emu_thread(void *arg)
{
    (void)arg;
    nds_rom_open_t o;
    memset(&o, 0, sizeof o);
    o.path = rom_path;
    o.state_slot = start_slot;
    int ok = nds_load_rom(N, &o);
    fprintf(stderr, "drive: emulation ended (load %s)\n", ok ? "ok" : "failed");
    emu_done = 1;
    return NULL;
}

static void sleep_ms(int ms)
{
    struct timespec t = {ms / 1000, (long)(ms % 1000) * 1000000L};
    nanosleep(&t, NULL);
}

static nds_control_status_t status(void)
{
    nds_control_status_t s;
    nds_control_status(&s);
    return s;
}

/* Wait until the core has stopped at a frame boundary. */
static int wait_paused(uint64_t want_frames)
{
    for (int i = 0; i < 600000; i++) {
        nds_control_status_t s = status();
        if (emu_done) return 0;
        if (s.paused && s.frames >= want_frames) return 1;
        sleep_ms(1);
    }
    fprintf(stderr, "drive: timed out waiting for the core\n");
    return 0;
}

static uint32_t keys_from(const char *k)
{
    uint32_t m = 0;
    for (; k && *k; k++) {
        switch (toupper((unsigned char)*k)) {
        case 'U': m |= 1u << 0; break;
        case 'D': m |= 1u << 1; break;
        case 'L': m |= 1u << 2; break;
        case 'R': m |= 1u << 3; break;
        case 'A': m |= 1u << 4; break;
        case 'B': m |= 1u << 5; break;
        case 'X': m |= 1u << 6; break;
        case 'Y': m |= 1u << 7; break;
        case 'Q': m |= 1u << 8; break;
        case 'W': m |= 1u << 9; break;
        case 'T': m |= 1u << 10; break;
        case 'E': m |= 1u << 11; break;
        default: break;
        }
    }
    return m;
}

static void set_input(uint32_t keys, int touch, int x, int y)
{
    nds_input_t in;
    memset(&in, 0, sizeof in);
    in.keys = keys;
    in.touch_down = touch;
    in.touch_x = x;
    in.touch_y = y;
    nds_input_set(N, &in);
}

static int run_frames(uint64_t n)
{
    while (n > 0) {
        uint64_t step = n > 10000 ? 10000 : n;
        uint64_t target = status().frames + step;
        if (!nds_control_step(step)) {
            fprintf(stderr, "drive: step refused\n");
            return 0;
        }
        if (!wait_paused(target)) return 0;
        n -= step;
    }
    return 1;
}

static void write_ppm(const char *path, const uint32_t *rgba, int w, int h)
{
    FILE *f = fopen(path, "wb");
    if (!f) { perror(path); return; }
    fprintf(f, "P6\n%d %d\n255\n", w, h);
    for (int i = 0; i < w * h; i++) {
        uint32_t p = rgba[i];
        unsigned char c[3] = {(unsigned char)(p & 0xff), (unsigned char)((p >> 8) & 0xff),
                              (unsigned char)((p >> 16) & 0xff)};
        fwrite(c, 1, 3, f);
    }
    fclose(f);
}

static void shot(const char *prefix)
{
    static uint32_t top[256 * 192], bot[256 * 192];
    nds_screens_rgba(N, top, bot);
    char p[1024];
    snprintf(p, sizeof p, "%s_top.ppm", prefix);
    write_ppm(p, top, 256, 192);
    snprintf(p, sizeof p, "%s_bot.ppm", prefix);
    write_ppm(p, bot, 256, 192);
}

/* The video context the quit path tears down (porjni.c, 0.17): its picture pages and its mutex.
 * glibc's pthread_mutex_t keeps the kind at byte 16; pthread_mutex_destroy sets it to -1 (bionic
 * aborts on a lock after that; glibc returns EINVAL, so only this line shows it on the PC). */
static void vctx(const char *when)
{
    int kind;
    memcpy(&kind, (const uint8_t *)VIDEO_OUT_GL->mutex + 16, sizeof kind);
    printf("vctx %s: pages %s, mutex %s (kind %d)\n", when, VIDEO_OUT_GL->page_memory ? "allocated" : "FREED",
           kind == -1 ? "DESTROYED" : "live", kind);
    fflush(stdout);
}

static int state_op(int slot, int load)
{
    uint64_t id = nds_control_request_state((unsigned)slot, load);
    for (int i = 0; i < 600000; i++) {
        nds_control_status_t s = status();
        if (s.state_completed >= id && !s.state_busy) {
            if (s.state_result != 0) fprintf(stderr, "drive: state %s %d result %d\n",
                                             load ? "load" : "save", slot, s.state_result);
            return s.state_result == 0;
        }
        sleep_ms(1);
    }
    fprintf(stderr, "drive: state %s timed out\n", load ? "load" : "save");
    return 0;
}

static uint8_t peek8(uint32_t a)
{
    uint8_t v = 0;
    nds_memory_read(N, a, &v, 1);
    return v;
}

static void poke(uint32_t a, uint32_t v, int size)
{
    uint8_t *ram = nds_main_ram(N);
    if (a < 0x02000000u || a >= 0x02400000u || !ram) {
        fprintf(stderr, "drive: poke only reaches main RAM\n");
        return;
    }
    uint32_t off = a & 0x3fffffu;
    for (int i = 0; i < size; i++) ram[off + i] = (uint8_t)(v >> (8 * i));
}

/* ---- dev commands (docs/roomscan.md) ---- */
extern void por_dev_set(int god, int phase);
extern int por_dev_get(void);
extern void por_dev_hold_at(int on, int x, int y);

static uint32_t rd32m(uint32_t a)
{
    return peek8(a) | peek8(a + 1) << 8 | peek8(a + 2) << 16 | (uint32_t)peek8(a + 3) << 24;
}

/* Europe (0.27): the game's RAM from 0x020F61B0 to past 0x02122C00 is USA's moved by por_ram_shift (0x3520;
 * gpu2d/wide.c, set each frame from the game code), so warp, where and settle add it (Dec 4, for the showcase
 * reel's Europe clips). The game object G is at 0x020F6270 (+ the shift); USA reads it from [0x020CA580]. */
extern volatile uint32_t por_ram_shift;
#define RS(a) ((uint32_t)(a) + por_ram_shift)

/* The game's TeleportPlayer (0x02032D90) and TriggerRoomTransition (0x02032CF4), as the RAM
 * writes they are (both only write RAM; the warp-room screen calls them in this order), done
 * between frames. G is the game object ([0x020CA580], 0x020F6270). Refused where
 * TriggerRoomTransition would refuse (another transition under way, or none allowed). */
static int warp(int area, int sector, int room, int x, int y)
{
    uint32_t G = por_ram_shift ? RS(0x020F6270u) : rd32m(0x020CA580u);
    if (G < 0x02000000u || G >= 0x02400000u) return 0;
    if (peek8(RS(0x020F6284u)) != 2) return 0;             /* in play */
    uint8_t pri = peek8(G + 0x1E);
    if (pri >= 3 || peek8(G + 0x1D) == 0) return 0;
    uint32_t B = G + 0x1B000u;
    poke(B + 0x515, (uint32_t)area, 1);                    /* 0x02111785 current area */
    poke(B + 0x7C2, (uint32_t)sector, 1);
    poke(B + 0x7C3, (uint32_t)room, 1);
    poke(B + 0x7C4, (uint32_t)x & 0xFFFFu, 2);
    poke(B + 0x7C6, (uint32_t)y & 0xFFFFu, 2);
    /* TriggerRoomTransition: 0x02051B38(3, 1), then the map state, the screen, the flags */
    poke(G + 0x1C, 1, 1);
    poke(G + 0x1F, pri, 1);
    poke(G + 0x1E, 3, 1);
    poke(B + 0x4D4, 6, 1);                                 /* 0x02111744 = 6 */
    poke(B + 0x4D5, 0, 1);
    poke(G + 0x1B, 1, 1);
    poke(RS(0x020F6204u), rd32m(RS(0x020F6204u)) & ~4u, 4);
    poke(RS(0x020F61F8u), rd32m(RS(0x020F61F8u)) | 1u, 4);
    poke(B + 0x4DC, rd32m(B + 0x4DC) | 0x200u, 4);         /* 0x0211174C global flags */
    return 1;
}

static void where(void)
{
    uint32_t e = rd32m(RS(0x02111F98u));
    if (e < RS(0x020FC500u) || e >= RS(0x02111740u)) e = RS(0x020FCA80u);
    printf("where area %u sector %u room %u meta %08x player %d %d state %02x hp %u/%u dev %d\n",
           peek8(RS(0x02111785u)), peek8(RS(0x02111A32u)), peek8(RS(0x02111A33u)), rd32m(RS(0x02111768u)),
           (int32_t)rd32m(e + 0x30) >> 12, (int32_t)rd32m(e + 0x34) >> 12, peek8(RS(0x020F6284u)),
           rd32m(RS(0x0211216Cu)) & 0xFFFFu, rd32m(RS(0x0211216Cu)) >> 16, por_dev_get());
    fflush(stdout);
}

/* ---- RetroAchievements against a mock server (0.28) ---- */
static char ra_dir[512];
static volatile int ra_open;   /* requests taken and not yet answered */

static char *read_file(const char *path, size_t *len)
{
    FILE *f = fopen(path, "rb");
    if (!f) return NULL;
    fseek(f, 0, SEEK_END);
    long n = ftell(f);
    fseek(f, 0, SEEK_SET);
    char *b = (char *)malloc((size_t)n + 1);
    if (b && fread(b, 1, (size_t)n, f) != (size_t)n) { free(b); b = NULL; }
    fclose(f);
    if (b) { b[n] = 0; *len = (size_t)n; }
    return b;
}

/* a parameter of the request ("r", "m", ...) from the post data, else the URL's query */
static void ra_param(const por_ra_request_t *r, const char *key, char *out, size_t size)
{
    out[0] = 0;
    const char *srcs[2] = {r->post, strchr(r->url, '?')};
    for (int i = 0; i < 2; i++) {
        const char *s = srcs[i];
        if (!s) continue;
        if (*s == '?') s++;
        size_t k = strlen(key);
        for (const char *p = s; p && *p; p = strchr(p, '&') ? strchr(p, '&') + 1 : NULL) {
            if (!strncmp(p, key, k) && p[k] == '=') {
                size_t n = strcspn(p + k + 1, "&");
                if (n >= size) n = size - 1;
                memcpy(out, p + k + 1, n);
                out[n] = 0;
                return;
            }
        }
    }
}

static void *ra_mock_thread(void *arg)
{
    (void)arg;
    for (;;) {
        por_ra_request_t r;
        if (!por_ra_next_request(&r, 200)) continue;
        __atomic_add_fetch(&ra_open, 1, __ATOMIC_SEQ_CST);
        char kind[64], hash[64], p[1100];
        ra_param(&r, "r", kind, sizeof kind);
        ra_param(&r, "m", hash, sizeof hash);
        snprintf(p, sizeof p, "%s/requests.log", ra_dir);
        FILE *log = fopen(p, "a");
        if (log) { fprintf(log, "%u %s | %s\n", r.id, r.url, r.post ? r.post : ""); fclose(log); }
        snprintf(p, sizeof p, "%s/offline", ra_dir);
        if (access(p, F_OK) == 0) {
            por_ra_reply(r.id, -2, NULL, 0);   /* RC_API_SERVER_RESPONSE_RETRYABLE_CLIENT_ERROR */
            __atomic_sub_fetch(&ra_open, 1, __ATOMIC_SEQ_CST);
            continue;
        }
        size_t len = 0;
        char *body = NULL;
        int status = 200;
        if (!strcmp(kind, "achievementsets")) {
            snprintf(p, sizeof p, "%s/achievementsets_%s.json", ra_dir, hash);
            body = read_file(p, &len);
        } else {
            snprintf(p, sizeof p, "%s/%s.json", ra_dir, kind);
            body = read_file(p, &len);
        }
        if (!body) {
            static const char nf[] = "{\"Success\":false,\"Error\":\"Unknown game\",\"Code\":\"not_found\",\"Status\":404}";
            body = strdup(nf);
            len = strlen(nf);
            status = 404;
        }
        /* "@A@" in a reply is the request's achievement id (the award's answer must name it) */
        char *at = strstr(body, "@A@");
        if (at) {
            char a[32], *nb = (char *)malloc(len + 32);
            ra_param(&r, "a", a, sizeof a);
            snprintf(nb, len + 32, "%.*s%s%s", (int)(at - body), body, a, at + 3);
            free(body);
            body = nb;
            len = strlen(nb);
        }
        por_ra_reply(r.id, status, body, len);
        free(body);
        __atomic_sub_fetch(&ra_open, 1, __ATOMIC_SEQ_CST);
    }
    return NULL;
}

/* the event's first two fields ("type\x1fid") */
static int ra_same_head(const char *a, const char *b)
{
    const char *x = strchr(a, 0x1f), *y = strchr(b, 0x1f);
    if (!x || !y || x - a != y - b || strncmp(a, b, (size_t)(x - a))) return 0;
    size_t n = strcspn(x + 1, "\x1f");
    return n == strcspn(y + 1, "\x1f") && !strncmp(x + 1, y + 1, n);
}

static void ra_print_events(void)
{
    char cur[600], next[600];
    int have = por_ra_poll_event(cur, sizeof cur);
    while (have) {
        int have_next = por_ra_poll_event(next, sizeof next);
        /* progress updates (type 9) come every frame a count moves: print only the last of a run */
        if (have_next && !strncmp(cur, "9\x1f", 2) && ra_same_head(cur, next)) {
            memcpy(cur, next, sizeof cur);
            continue;
        }
        /* type id points title description ra-frame badge (0.29; not printed), \x1f between */
        char *f[7] = {cur, 0, 0, 0, 0, 0, 0};
        for (int i = 1; i < 7; i++) {
            f[i] = f[i - 1] ? strchr(f[i - 1], 0x1f) : NULL;
            if (f[i]) *f[i]++ = 0;
        }
        printf("raev %s %s %s %s | %s (ra frame %s)\n", f[0], f[1] ? f[1] : "", f[2] ? f[2] : "",
               f[3] ? f[3] : "", f[4] ? f[4] : "", f[5] ? f[5] : "");
        if (!have_next) break;
        memcpy(cur, next, sizeof cur);
    }
    fflush(stdout);
}

static void ra_command(const char *sub, const char *a2, const char *a3, const char *a4)
{
    char b[600];
    if (!strcmp(sub, "init")) {
        snprintf(ra_dir, sizeof ra_dir, "%s", a2);
        int ok = por_ra_init();
        por_ra_set_host("http://mock.invalid");
        por_ra_frame_clock(1);   /* retries and pings timed in frames, so runs repeat under qemu */
        por_ra_live(1);
        static pthread_t mt;
        static int started;
        if (!started) { pthread_create(&mt, NULL, ra_mock_thread, NULL); started = 1; }
        por_ra_user_agent_clause(b, sizeof b);
        printf("ra init %s (%s), mock %s\n", ok ? "ok" : "FAILED", b, ra_dir);
    } else if (!strcmp(sub, "login")) {
        por_ra_login(a2, a3, !strcmp(a4, "token"));
        printf("ra login %s (%s)\n", a2, !strcmp(a4, "token") ? "token" : "password");
    } else if (!strcmp(sub, "load")) {
        por_ra_load_game(rom_path);
        printf("ra load %s\n", rom_path);
    } else if (!strcmp(sub, "sync")) {
        int ms = a2[0] ? atoi(a2) : 3000, i = 0;
        /* settled when no request has been waiting or in the mock's hands for 50 ms running */
        int quiet = 0;
        for (; i < ms && quiet < 50; i++) {
            sleep_ms(1);
            quiet = (por_ra_pending() == 0 && __atomic_load_n(&ra_open, __ATOMIC_SEQ_CST) == 0) ? quiet + 1 : 0;
        }
        printf("ra sync %d ms\n", i);
    } else if (!strcmp(sub, "events")) {
        ra_print_events();
        return;
    } else if (!strcmp(sub, "game")) {
        por_ra_game(b, sizeof b);
        for (char *c = b; *c; c++) if (*c == 0x1f) *c = '|';
        printf("ra game %s\n", b[0] ? b : "(none)");
    } else if (!strcmp(sub, "user")) {
        por_ra_user(b, sizeof b);
        for (char *c = b; *c; c++) if (*c == 0x1f) *c = '|';
        printf("ra user %s\n", b[0] ? b : "(none)");
    } else if (!strcmp(sub, "reset")) {
        por_ra_reset();
        printf("ra reset\n");
    } else if (!strcmp(sub, "unload")) {
        por_ra_unload_game();
        printf("ra unload\n");
    } else if (!strcmp(sub, "idle")) {
        por_ra_idle();
    } else if (!strcmp(sub, "logout")) {
        por_ra_logout();
        printf("ra logout\n");
    } else if (!strcmp(sub, "live")) {
        por_ra_live(atoi(a2));
    } else if (!strcmp(sub, "offline")) {
        /* the mock's dropped connection on (1) or off (0) */
        snprintf(b, sizeof b, "%s/offline", ra_dir);
        if (atoi(a2)) { FILE *o = fopen(b, "w"); if (o) fclose(o); }
        else unlink(b);
        printf("ra offline %d\n", atoi(a2));
    } else {
        fprintf(stderr, "drive: unknown ra command %s\n", sub);
    }
    fflush(stdout);
}

int main(int argc, char **argv)
{
    if (argc < 3) {
        fprintf(stderr, "usage: drive rom.nds script.txt|- [root]\n");
        return 2;
    }
    rom_path = argv[1];
    FILE *script = strcmp(argv[2], "-") ? fopen(argv[2], "r") : stdin;
    if (!script) { perror(argv[2]); return 2; }
    if (argc > 3) setenv("SEEDLESS_ROOT", argv[3], 1);

    N = nds_create(NULL, 30, 1);
    if (!N) { fprintf(stderr, "drive: nds_create failed\n"); return 1; }
    unsigned threads2d = (unsigned)(getenv("POR_2D_THREADS") ? atoi(getenv("POR_2D_THREADS")) : 0);
    /* Fixed clock (2026-01-01 12:00) so runs repeat; no frame skip. */
    nds_control_begin(1767268800, 1, threads2d);
    nds_control_pause(1);

    pthread_t th;
    pthread_create(&th, NULL, emu_thread, NULL);
    /* Under qemu-aarch64 about 1 start in 7 stalls right after the core's
     * memory-mirror setup (see CLAUDE.md). Give up after 20 s with exit 3 so
     * tools/drive.sh can start again. */
    for (int i = 0; i < 20000 && !status().paused; i++) sleep_ms(1);
    if (!status().paused) {
        fprintf(stderr, "drive: core did not reach frame 1 (startup stall)\n");
        fflush(stderr);
        _exit(3);
    }
    fprintf(stderr, "drive: core paused at frame %llu\n", (unsigned long long)status().frames);
    int game_threads = 1;

    uint32_t held = 0;
    char line[1024];
    while (fgets(line, sizeof line, script)) {
        char *s = line;
        while (isspace((unsigned char)*s)) s++;
        s[strcspn(s, "\r\n")] = 0;
        if (!*s || *s == '#') continue;
        char cmd[32] = {0}, a1[512] = {0}, a2[512] = {0}, a3[64] = {0};
        sscanf(s, "%31s %511s %511s %63s", cmd, a1, a2, a3);

        if (!strcmp(cmd, "run")) {
            held = keys_from(a2);
            set_input(held, 0, 0, 0);
            if (!run_frames(strtoull(a1, NULL, 0))) break;
        } else if (!strcmp(cmd, "tap")) {
            int n = a2[0] ? atoi(a2) : 2;
            set_input(keys_from(a1), 0, 0, 0);
            if (!run_frames((uint64_t)n)) break;
            set_input(0, 0, 0, 0);
            if (!run_frames(2)) break;
            held = 0;
        } else if (!strcmp(cmd, "touch")) {
            int n = a3[0] ? atoi(a3) : 4;
            set_input(held, 1, atoi(a1), atoi(a2));
            if (!run_frames((uint64_t)n)) break;
            /* lift the stylus where it was: buttons check the release point */
            set_input(held, 0, atoi(a1), atoi(a2));
            if (!run_frames(2)) break;
        } else if (!strcmp(cmd, "stylus")) {
            /* 0.55: "stylus X Y N" puts the stylus there for N frames and leaves it down (a shot or a move can follow);
             * "stylus up" lifts it where it was */
            static int sx, sy;
            int up = !strcmp(a1, "up");
            if (!up) { sx = atoi(a1); sy = atoi(a2); }
            set_input(held, !up, sx, sy);
            if (!run_frames(up ? 2 : (uint64_t)(a3[0] ? atoi(a3) : 1))) break;
        } else if (!strcmp(cmd, "shot")) {
            shot(a1);
        } else if (!strcmp(cmd, "wshot")) {
            int w = 0, h = 0;
            const uint32_t *px = por_wide_frame(&w, &h, NULL);
            if (px && w > 0) write_ppm(a1, px, w, h);
            else fprintf(stderr, "drive: no wide picture\n");
            printf("wshot %s shift %d\n", a1, por_wide_frame_shift());
            fflush(stdout);
        } else if (!strcmp(cmd, "whash")) {
            /* the newest wide picture's FNV-1a hash, on stderr (with the core's own debug lines): every frame of
             * two runs compared without pictures (Dec 9, tests/roomscan/stripscan.py) */
            int w = 0, h = 0;
            const uint32_t *px = por_wide_frame(&w, &h, NULL);
            uint64_t hv = 1469598103934665603ull;
            for (long i = 0; px && i < (long)w * h; i++) { hv ^= px[i]; hv *= 1099511628211ull; }
            fprintf(stderr, "whash %s %016llx %dx%d shift %d\n", a1, (unsigned long long)hv, w, h,
                    por_wide_frame_shift());
        } else if (!strcmp(cmd, "cap")) {
            /* 0.66: hand frames to the GPU renderer (porcap.h) */
            por_cap_set(atoi(a1));
            por_cap_set_margin(atoi(a2));      /* `cap 1 64`: as LOW has it */
        } else if (!strcmp(cmd, "frm")) {
            /* the newest such frame to a file, for tests/gfx/gltest (the frame, then its 3D input) */
            const por_frm *fr = por_cap_acquire(0);
            FILE *f = fr ? fopen(a1, "wb") : NULL;
            if (f) {
                fwrite(fr, sizeof *fr, 1, f);
                if (fr->cap) {
                    fwrite(fr->cap, offsetof(por_cap, poly), 1, f);
                    fwrite(fr->cap->poly, sizeof(cap_poly), (size_t)fr->cap->npoly, f);
                    fwrite(fr->cap->tex, 1, sizeof fr->cap->tex + sizeof fr->cap->pal, f);
                }
                if (fr->cap) fwrite(&fr->cap->margin, sizeof(por_cap) - offsetof(por_cap, margin), 1, f);
                fclose(f);
            }
            printf("frm %s %s polys %d layered %d boxes %d\n", a1, f ? "ok" : "none", fr && fr->cap ? fr->cap->npoly : -1,
                   fr ? fr->layered : 0, fr ? fr->nbox : 0);
            fflush(stdout);
            por_cap_release();
        } else if (!strcmp(cmd, "vdump")) {
            /* the play screen's registers, palette, OAM and BG VRAM at the end of the next frame */
            extern char por_vdump_path[512];
            snprintf(por_vdump_path, sizeof por_vdump_path, "%s", a1);
            if (!run_frames(2)) break;
        } else if (!strcmp(cmd, "vdumpb")) {
            /* 0.61: the same of the upper screen, with its sprites' tiles */
            extern char por_vdumpb_path[512];
            snprintf(por_vdumpb_path, sizeof por_vdumpb_path, "%s", a1);
            if (!run_frames(2)) break;
        } else if (!strcmp(cmd, "edges")) {
            por_wide_set_edges(atoi(a1));
        } else if (!strcmp(cmd, "border")) {
            por_wide_set_border(atoi(a1));
        } else if (!strcmp(cmd, "room")) {
            /* the room's layers as gpu3d/wide3d.c reads them */
            printf("room %s state %02x:", a1, peek8(0x020F6284u));
            for (uint32_t i = 0; i < 4; i++) {
                uint32_t b = 0x02112458u + 0x70u * i, v[0x16];
                for (uint32_t k = 0; k < 0x16; k++)
                    v[k] = peek8(b + 4 * k) | peek8(b + 4 * k + 1) << 8 | peek8(b + 4 * k + 2) << 16
                         | (uint32_t)peek8(b + 4 * k + 3) << 24;
                if (v[0] < 0x02000000u || v[0] >= 0x02400000u) continue;
                printf(" L%u x %.2f rate %.3f w %u id %u h %u y %.2f |", i, (int32_t)v[2] / 4096.0,
                       (int32_t)v[5] / 4096.0, v[0x0e] & 0xffffu, v[0x15] & 0x3fu, v[0x0e] >> 16,
                       (int32_t)v[3] / 4096.0);
            }
            printf("\n");
            fflush(stdout);
        } else if (!strcmp(cmd, "dump")) {
            FILE *f = fopen(a1, "wb");
            uint8_t *ram = nds_main_ram(N);
            if (f && ram) fwrite(ram, 1, 0x400000, f);
            if (f) fclose(f);
        } else if (!strcmp(cmd, "save")) {
            state_op(atoi(a1), 0);
        } else if (!strcmp(cmd, "asave")) {
            nds_state_save(N, atoi(a1));   /* as the app's QUIT TO TITLE: asked for, not waited on */
        } else if (!strcmp(cmd, "load")) {
            state_op(atoi(a1), 1);
        } else if (!strcmp(cmd, "stshot")) {
            /* 0.33: state slot N's picture as the app reads it (porjni.c stateShot: RGB565, red on top) */
            static uint16_t t16[256 * 192], b16[256 * 192];
            static uint32_t px[256 * 192];
            int r = nds_snapshot_slot(N, atoi(a1), t16, b16);
            if (r != 0 && r != -2) { fprintf(stderr, "drive: stshot %s: no picture (%d)\n", a1, r); continue; }
            char p[1024];
            for (int s = 0; s < 2; s++) {
                const uint16_t *src = s ? b16 : t16;
                for (int i = 0; i < 256 * 192; i++) {
                    uint32_t v = src[i];
                    px[i] = ((v << 5) & 0xfc00u) | ((v & 0x1fu) << 19) | ((v >> 8) & 0xf8u) | 0xff000000u;
                }
                snprintf(p, sizeof p, "%s_%s.ppm", a2, s ? "bot" : "top");
                write_ppm(p, px, 256, 192);
            }
        } else if (!strcmp(cmd, "peek")) {
            uint32_t a = (uint32_t)strtoul(a1, NULL, 16);
            int n = a2[0] ? atoi(a2) : 4;
            printf("%08x:", a);
            for (int i = 0; i < n; i++) printf(" %02x", peek8(a + (uint32_t)i));
            printf("\n");
            fflush(stdout);
        } else if (!strcmp(cmd, "poke")) {
            poke((uint32_t)strtoul(a1, NULL, 16), (uint32_t)strtoul(a2, NULL, 16),
                 a3[0] ? atoi(a3) : 1);
        } else if (!strcmp(cmd, "wait")) {
            uint32_t a = (uint32_t)strtoul(a1, NULL, 16);
            uint8_t v = (uint8_t)strtoul(a2, NULL, 16);
            long max = a3[0] ? atol(a3) : 3600;
            long i = 0;
            while (peek8(a) != v && i < max) { if (!run_frames(1)) break; i++; }
            printf("wait %08x==%02x: %s after %ld frames\n", a, v, peek8(a) == v ? "ok" : "TIMEOUT", i);
            fflush(stdout);
        } else if (!strcmp(cmd, "wide")) {
            por_wide_set(atoi(a1));
        } else if (!strcmp(cmd, "ff")) {
            /* 0.23: fast forward on or off mid-game, as the app's toggle does (Ds.config: bit 29, speed 2 = x2);
             * the driver's other config bits are 0 */
            nds_apply_config(N, atoi(a1) ? ((2ull << 12) | 0x20000000ull) : 0);
            struct timespec ts;
            clock_gettime(CLOCK_MONOTONIC, &ts);
            printf("ff %d at frame %llu, t %.3f\n", atoi(a1), (unsigned long long)status().frames,
                   ts.tv_sec + ts.tv_nsec / 1e9);
            fflush(stdout);
        } else if (!strcmp(cmd, "rewind")) {
            /* 0.24: REWIND on or off, as the app's setting (core/rewind.c): a state every N frames, a budget in MB */
            extern void por_rewind_set(int on, int every, int mb);
            por_rewind_set(atoi(a1), a2[0] ? atoi(a2) : 2, a3[0] ? atoi(a3) : 64);
        } else if (!strcmp(cmd, "rwhold")) {
            /* REWIND held (1) or let go (0), as the app's key or combo; seen at the next frame boundary */
            extern void por_rewind_hold(int held);
            por_rewind_hold(atoi(a1));
        } else if (!strcmp(cmd, "rwinfo")) {
            /* and with POR_RW_VERIFY set, the core's own check of each step (core/rewind.c) */
            extern void por_rewind_info(int *o);
            extern void por_rewind_verify_info(int *o);
            int o[12], v[7];
            por_rewind_info(o);
            por_rewind_verify_info(v);
            struct timespec ts;
            clock_gettime(CLOCK_MONOTONIC, &ts);
            printf("rwinfo states %d kb %d size %d us %d mean %d step_bytes %d mb %d on %d last %d holding %d "
                   "steps %d takes %d frame %llu t %.3f verify %d bad %d round %d round_bad %d round_bytes %d "
                   "round_sound %d round_2d %d\n",
                   o[0], o[1], o[2], o[3], o[4], o[5], o[6], o[7], o[8], o[9], o[10], o[11],
                   (unsigned long long)status().frames, ts.tv_sec + ts.tv_nsec / 1e9, v[0], v[1], v[2], v[3], v[4],
                   v[5], v[6]);
            fflush(stdout);
        } else if (!strcmp(cmd, "god")) {
            por_dev_set(atoi(a1), por_dev_get() & 2);
        } else if (!strcmp(cmd, "phase")) {
            por_dev_set(por_dev_get() & 1, atoi(a1));
        } else if (!strcmp(cmd, "hold")) {
            if (!strcmp(a1, "off")) por_dev_hold_at(0, 0, 0);
            else por_dev_hold_at(1, atoi(a1), atoi(a2));
        } else if (!strcmp(cmd, "warp")) {
            char a4[64] = {0}, a5[64] = {0};
            sscanf(s, "%*s %*s %*s %*s %63s %63s", a4, a5);
            /* refused while another transition (or a page) is under way: try again each frame, 4 s at most */
            int ok = 0, tries = 0;
            while (!(ok = warp(atoi(a1), atoi(a2), atoi(a3), a4[0] ? atoi(a4) : 128, a5[0] ? atoi(a5) : 96))
                   && tries < 240) {
                if (!run_frames(1)) break;
                tries++;
            }
            printf("warp %s %s %s: %s (%d frames waited)\n", a1, a2, a3, ok ? "ok" : "REFUSED", tries);
            fflush(stdout);
        } else if (!strcmp(cmd, "where")) {
            where();
        } else if (!strcmp(cmd, "oam")) {
            /* the play screen's sprites, printed (stderr) in the next frame drawn */
            extern int por_oam_once;
            por_oam_once = 1;
        } else if (!strcmp(cmd, "settle")) {
            /* after a warp: run until the room transition is over (TriggerRoomTransition's
             * priority byte back under 3, the bottom map out of state 6, in play), then N more */
            long max = a1[0] ? atol(a1) : 600, i = 0, more = a2[0] ? atol(a2) : 0;
            uint32_t G = por_ram_shift ? RS(0x020F6270u) : rd32m(0x020CA580u);
            while (i < max) {
                if (!run_frames(1)) break;
                i++;
                if (i > 4 && peek8(G + 0x1E) < 3 && peek8(RS(0x02111744u)) != 6 && peek8(RS(0x020F6284u)) == 2) break;
            }
            int ok = i < max;
            if (more > 0) run_frames((uint64_t)more);
            printf("settle %s after %ld frames\n", ok ? "ok" : "TIMEOUT", i);
            fflush(stdout);
        } else if (!strcmp(cmd, "echo")) {
            printf("%s\n", s + 5);
            fflush(stdout);
        } else if (!strcmp(cmd, "frames")) {
            printf("frames %llu\n", (unsigned long long)status().frames);
            fflush(stdout);
        } else if (!strcmp(cmd, "vctx")) {
            vctx("now");
        } else if (!strcmp(cmd, "restart")) {
            /* as MainActivity: QUIT TO TITLE (Native.quit), the core thread returns, then CONTINUE
             * (Native.run again with the slot) */
            int slot = atoi(a1), recreate = strcmp(a2, "old") != 0;
            vctx("in the game");
            if (ra_dir[0]) por_ra_live(0);   /* as porjni.c's quit: no RA read of a torn-down RAM */
            nds_control_end();
            nds_quit(N);
            for (int i = 0; i < 20000 && !emu_done; i++) sleep_ms(1);
            if (!emu_done) { fprintf(stderr, "drive: the game did not end on quit\n"); fflush(stderr); _exit(4); }
            pthread_join(th, NULL);
            vctx("after quit");
            if (recreate) N = nds_create(NULL, 30, 1);
            vctx(recreate ? "after nds_create again (0.17)" : "not created again (0.16)");
            emu_done = 0;
            start_slot = slot;
            nds_control_begin(1767268800, 1, threads2d);
            nds_control_pause(1);
            pthread_create(&th, NULL, emu_thread, NULL);
            game_threads++;
            for (int i = 0; i < 20000 && !status().paused; i++) sleep_ms(1);
            if (!status().paused) {
                fprintf(stderr, "drive: core did not reach frame 1 after restart\n");
                fflush(stderr);
                _exit(3);
            }
            if (ra_dir[0]) por_ra_live(1);
            printf("restart: game %d up, state slot %d to load\n", game_threads, slot);
            fflush(stdout);
        } else if (!strcmp(cmd, "ra")) {
            char a4[64] = {0};
            sscanf(s, "%*s %*s %*s %*s %63s", a4);
            ra_command(a1, a2, a3, a4);
        } else if (!strcmp(cmd, "quit")) {
            break;
        } else {
            fprintf(stderr, "drive: unknown command %s\n", cmd);
        }
    }
    fflush(stdout);
    /* The emulation thread has no clean way out while paused under control;
     * leave without tearing down. */
    _exit(0);
}
