#!/usr/bin/env python3
"""Stub shared libraries for linking libpordual.so without the NDK: only the
symbol names matter, since the device's own libz, libOpenSLES and libGLESv2
are what run. Usage: mkstubs_extra.py <sysroot>/usr/lib"""
import os
import subprocess
import sys
import tempfile

LIBS = {
    'libz.so': {
        'func': ['adler32', 'compress', 'compress2', 'compressBound', 'crc32', 'deflate', 'deflateEnd',
                 'deflateInit_', 'deflateInit2_', 'deflateReset', 'inflate', 'inflateEnd', 'inflateInit_',
                 'inflateInit2_', 'inflateReset', 'uncompress', 'uncompress2', 'zlibVersion', 'zError',
                 'gzopen', 'gzread', 'gzwrite', 'gzclose'],
        'data': [],
    },
    'libOpenSLES.so': {
        'func': ['slCreateEngine'],
        'data': ['SL_IID_ANDROIDSIMPLEBUFFERQUEUE', 'SL_IID_BUFFERQUEUE', 'SL_IID_ENGINE', 'SL_IID_PLAY',
                 'SL_IID_RECORD', 'SL_IID_VOLUME', 'SL_IID_ANDROIDCONFIGURATION'],
    },
    'libGLESv2.so': {
        'func': ['glActiveTexture', 'glAttachShader', 'glBindFramebuffer', 'glBindTexture', 'glCheckFramebufferStatus',
                 'glClear', 'glCompileShader', 'glCreateProgram', 'glCreateShader', 'glDeleteFramebuffers',
                 'glDeleteProgram', 'glDeleteShader', 'glDeleteTextures', 'glDetachShader', 'glDrawArrays',
                 'glEnableVertexAttribArray', 'glFinish', 'glFramebufferTexture2D', 'glGenFramebuffers',
                 'glGenTextures', 'glGetAttribLocation', 'glGetShaderInfoLog', 'glGetShaderiv',
                 'glGetUniformLocation', 'glLinkProgram', 'glShaderSource', 'glTexImage2D', 'glTexParameteri',
                 'glTexSubImage2D', 'glUniform1f', 'glUniform1i', 'glUniform2f', 'glUniform4f', 'glUseProgram',
                 'glVertexAttribPointer', 'glViewport', 'glClearColor', 'glGetError', 'glPixelStorei',
                 'glReadPixels', 'glBindBuffer', 'glGenBuffers', 'glBufferData', 'glDeleteBuffers',
                 'glDisable', 'glEnable', 'glBlendFunc', 'glScissor', 'glGetIntegerv', 'glFlush'],
        'data': [],
    },
}

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
with tempfile.TemporaryDirectory() as t:
    for name, syms in LIBS.items():
        src = os.path.join(t, name + '.c')
        with open(src, 'w') as f:
            for s in syms['func']:
                f.write('void %s(void) {}\n' % s)
            for s in syms['data']:
                f.write('const void *%s = 0;\n' % s)
        subprocess.check_call(['clang', '--target=aarch64-linux-android23', '-shared', '-nostdlib', '-fuse-ld=lld',
                               '-fPIC', '-Wl,-soname,' + name, '-o', os.path.join(out, name), src])
        print('stub', name, len(syms['func']) + len(syms['data']), 'symbols')
