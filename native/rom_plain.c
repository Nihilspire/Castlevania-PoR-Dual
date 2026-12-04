/* Portrait of Ruin Dual: the ROM reader, plain .nds/.srl files only.
 *
 * SeedlessDS-Core opens every ROM through its archive module
 * (src/frontend/archive/archive.c), which also handles zip, 7z and rar with
 * libarchive, unarr and the LZMA SDK. This app only ever loads the player's
 * own .nds, so this file keeps that module's plain-file paths, the same
 * behaviour and the same reader layout, and drops the archive formats.
 *
 * Derived from SeedlessDS-Core (GPL-3.0-or-later; reconstructed from DraStic
 * r2.6.0.4a, whose original authors include Exophase). */
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <sys/mman.h>
#include <unistd.h>

#include "seedlessds/nds.h"
#include "seedlessds/platform.h"
#include "frontend/archive/progress.h"

#define ROM_ARM7_MIN_OFFSET 0x8000u
#define ROM_LOAD_LIMIT 0x003bfe00u
#define MAIN_RAM_BASE 0x02000000u
#define ARM7_WRAM_BASE 0x037f8000u
#define ARM7_WRAM_WINDOW 0xfe00u

archive_progress_t archive_progress_state;

static int is_plain(const char *name)
{
    const char *ext = name ? strrchr(name, '.') : NULL;
    return ext && (!strcasecmp(ext, ".nds") || !strcasecmp(ext, ".srl"));
}

static uint32_t rd32(const uint8_t *p) { uint32_t v; memcpy(&v, p, 4); return v; }
static void wr32(uint8_t *p, uint32_t v) { memcpy(p, &v, 4); }

/* Reader layout (32 bytes), as the core expects it:
 *   +0 fd (u64)   +8 mapping   +16 file size   +20 mapped size
 *   +24 kind (0 plain)   +28 mapped flag (1 = munmap + close on destroy) */
void *archive_open_rom(const char *path, const char *cache, uint32_t clip, uint32_t private_map)
{
    (void)cache;
    if (!path || !is_plain(path)) return NULL;
    const nds_platform_t *pf = nds_platform_default();
    int fd = pf->files.open_fd(pf->user, path, 0);
    if (fd < 0) return NULL;
    uint8_t *b = calloc(1, 32);
    if (!b) { close(fd); return NULL; }
    int64_t sfd = fd;
    memcpy(b, &sfd, 8);
    off_t size = lseek(fd, 0, SEEK_END);
    wr32(b + 16, (uint32_t)size);
    wr32(b + 20, (uint32_t)size);
    b[28] = 1;
    int flags = MAP_PRIVATE | (private_map ? MAP_POPULATE : 0);
    /* With clip on, map only up to the header's used size (0x80). With it
     * off, map the whole file, and clip only if that mapping fails. */
    int try_clip = clip != 0;
    for (;;) {
        if (try_clip) {
            uint8_t used[4];
            lseek(fd, 0x80, SEEK_SET);
            if (read(fd, used, 4) == 4) {
                uint32_t u = rd32(used);
                if (u - 1u < (uint32_t)size) wr32(b + 20, u);
            }
        }
        lseek(fd, 0, SEEK_SET);
        void *m = mmap(NULL, rd32(b + 20), PROT_READ, flags, fd, 0);
        if (m != MAP_FAILED) {
            memcpy(b + 8, &m, sizeof m);
            return b;
        }
        if (try_clip) break;
        try_clip = 1;
    }
    close(fd);
    free(b);
    return NULL;
}

void archive_rom_reader_destroy(uint8_t *r)
{
    if (!r) return;
    void *ptr;
    memcpy(&ptr, r + 8, sizeof ptr);
    if (r[28]) {
        int64_t fd;
        memcpy(&fd, r, 8);
        munmap(ptr, rd32(r + 20));
        close((int)fd);
    } else {
        free(ptr);
    }
    free(r);
}

static int read_named_chunk(const char *path, const char *name, uint32_t *out_size,
                            void *dest, uint32_t len, uint32_t shift)
{
    if (!is_plain(name)) return -1;
    if (!dest || !len) return 0;
    const nds_platform_t *pf = nds_platform_default();
    FILE *f = pf->files.open(pf->user, path, "rb");
    if (!f) return -1;
    fseek(f, 0, SEEK_END);
    long end = ftell(f);
    *out_size = (uint32_t)end;
    if ((uint64_t)shift + len > (uint64_t)(uint32_t)end) { fclose(f); return -1; }
    fseek(f, (long)shift, SEEK_SET);
    size_t n = fread(dest, 1, len, f);
    fclose(f);
    return n == len ? 0 : -1;
}

int archive_rom_read_chunk(const char *path, uint32_t *out_size, void *dest, uint32_t len,
                           uint32_t shift)
{
    return read_named_chunk(path, path, out_size, dest, len, shift);
}

int nds_rom_header(const char *path, const char *name, uint8_t header[NDS_CARTRIDGE_HEADER_BYTES])
{
    uint32_t size = 0;
    return path && name && header &&
           read_named_chunk(path, name, &size, header, NDS_CARTRIDGE_HEADER_BYTES, 0) == 0 &&
           size >= NDS_CARTRIDGE_HEADER_BYTES;
}

int nds_rom_read_section(const char *path, const char *name, int offset, uint8_t *data, int length)
{
    uint32_t size = 0;
    if (!path || !name || !data || offset < 0 || length <= 0) return -1;
    if (read_named_chunk(path, name, &size, data, (uint32_t)length, (uint32_t)offset) == 0)
        return length;
    if (size == 0 || (uint32_t)offset > size) return -1;
    uint32_t available = size - (uint32_t)offset;
    if (available == 0) return 0;
    if (available >= (uint32_t)length) return -1;
    return read_named_chunk(path, name, &size, data, available, (uint32_t)offset) == 0
               ? (int)available : -1;
}

int32_t archive_rom_extension_is_supported(const char *path)
{
    uint32_t out;
    return archive_rom_read_chunk(path, &out, NULL, 0, 0) != 0 ? -1 : 0;
}

/* 0 not a DS ROM, 1 homebrew marker, 2 game, 3 already-decrypted secure area. */
uint32_t archive_rom_classify_header(const char *path)
{
    uint32_t size;
    uint8_t h[128];
    if (archive_rom_read_chunk(path, &size, h, 128u, 0u) != 0) return 0;
    uint32_t cls = rd32(h + 12);
    if (cls == 0x23232323u) return 1;
    if (rd32(h + 44) - 1u >= ROM_LOAD_LIMIT) return 0;
    if (rd32(h + 48) < ROM_ARM7_MIN_OFFSET) return 0;
    uint32_t first = rd32(h + 52), second = rd32(h + 56), arm9 = rd32(h + 32);
    if (first - MAIN_RAM_BASE >= ROM_LOAD_LIMIT + 1u && first - ARM7_WRAM_BASE > ARM7_WRAM_WINDOW)
        return 0;
    if (second - MAIN_RAM_BASE >= ROM_LOAD_LIMIT + 1u && second - ARM7_WRAM_BASE > ARM7_WRAM_WINDOW)
        return 0;
    if (archive_rom_read_chunk(path, &size, h, 16u, arm9) != 0) return 0;
    uint32_t s0 = rd32(h), s1 = rd32(h + 4);
    if (s0 == 0xe7ffdeffu && s1 == 0xe7ffdeffu) return 3;
    if (cls == 0x45355659u && s0 == 0x014a191au && s1 == 0xa5c470b9u) return 3;
    if (cls == 0x50355659u && s0 == 0xd0d48b67u && s1 == 0x39392f23u) return 3;
    if (s1 == 0x9968ef44u && s0 == 0x7829bc8du && cls == 0x4a355659u) return 3;
    return 2;
}

/* The header's banner and icon block, reordered for the core. */
int archive_rom_read_reordered_block(const char *path, void *out)
{
    uint32_t state;
    uint8_t tmp[0x440];
    uint8_t *dest = out;
    if (archive_rom_read_chunk(path, &state, tmp, 0x80, 0) != 0) return -1;
    if (archive_rom_read_chunk(path, &state, tmp, 0x440, rd32(tmp + 104)) != 0) return -1;
    memcpy(dest + 512, tmp + 544, 32);
    memcpy(dest + 640, tmp + 928, 32);
    memcpy(dest + 608, tmp + 896, 32);
    memcpy(dest + 704, tmp + 992, 32);
    memcpy(dest + 672, tmp + 960, 32);
    memcpy(dest + 768, tmp + 1056, 32);
    memcpy(dest + 736, tmp + 1024, 32);
    memcpy(dest + 576, tmp + 864, 32);
    memcpy(dest + 544, tmp + 832, 32);
    for (uint32_t i = 0; i != 32; ++i) {
        uint32_t idx = (i & 7) | ((i >> 3) << 5);
        const uint8_t *o = tmp + 32 + idx * 4;
        wr32(dest, rd32(o));
        wr32(dest + 4, rd32(o + 32));
        wr32(dest + 8, rd32(o + 64));
        wr32(dest + 12, rd32(o + 96));
        dest += 16;
    }
    memset((uint8_t *)out + 0x200, 0, 2);
    return 0;
}

/* Only the 7z extractor writes through this; kept so the core links. */
uint64_t archive_7z_window_sink_write(void *sink, const void *data, uint64_t size)
{
    (void)sink; (void)data;
    return size;
}
