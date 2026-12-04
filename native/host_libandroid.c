/* Desktop only: a stand-in libandroid.so for the driver under qemu. The core
 * dlopens libandroid.so for ASharedMemory_create (memory mirrors); on Linux
 * memfd_create gives the same thing. */
#define _GNU_SOURCE
#include <stddef.h>
#include <sys/mman.h>
#include <unistd.h>

int ASharedMemory_create(const char *name, size_t size)
{
    int fd = memfd_create(name ? name : "seedless", 0);
    if (fd < 0) return -1;
    if (ftruncate(fd, (off_t)size) != 0) { close(fd); return -1; }
    return fd;
}
