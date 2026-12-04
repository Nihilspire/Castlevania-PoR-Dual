"""The desktop driver (tools/drive.sh) driven live through a FIFO, for scripts that must look before they act
(WSL python3).   d = Drive(root); d.cmd('run 60', ...); d.peek(addr, n); d.u8/u16/u32(addr); d.close()
Each cmd() call ends with an `echo` token and reads the driver's output up to it."""
import itertools
import os
import struct
import subprocess
import tempfile

POR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


class Drive:
    def __init__(self, root, env=''):
        self.dir = tempfile.mkdtemp(prefix='drv')
        self.fifo = os.path.join(self.dir, 'cmd')
        os.mkfifo(self.fifo)
        self.p = subprocess.Popen(['bash', 'tools/drive.sh', self.fifo, root], cwd=POR, env=dict(os.environ, POR_QEMU_ENV=env),
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1)
        self.w = open(self.fifo, 'w', buffering=1)
        self.n = itertools.count()

    def cmd(self, *lines):
        tok = 'SYNC%d' % next(self.n)
        for l in lines:
            self.w.write(l + '\n')
        self.w.write('echo ' + tok + '\n')
        self.w.flush()
        out = []
        while True:
            l = self.p.stdout.readline()
            if not l:
                raise RuntimeError('driver ended: ' + '\n'.join(out[-5:]))
            l = l.rstrip('\n')
            if l == tok:
                return out
            out.append(l)

    def peek(self, addr, n=4):
        o = self.cmd('peek %08x %d' % (addr, n))
        line = [l for l in o if l.startswith('%08x:' % addr)][-1]
        return bytes(int(x, 16) for x in line.split(':')[1].split())

    def u8(self, a): return self.peek(a, 1)[0]
    def u16(self, a): return struct.unpack('<H', self.peek(a, 2))[0]
    def u32(self, a): return struct.unpack('<I', self.peek(a, 4))[0]

    def close(self):
        try:
            self.w.write('quit\n')
            self.w.close()
        except Exception:
            pass
        self.p.wait(timeout=60)
