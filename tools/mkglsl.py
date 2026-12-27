#!/usr/bin/env python3
"""native/gfx/shaders.glsl -> native/gfx/glsl.h: each "//@ name" part as a C string GLSL_name. Comments are dropped.
app/assets/link/screen.js's BODY -> native/gfx/look_glsl.h: SCREEN LOOK's shader, one text for the game and the Link page."""
import os, re
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'native', 'gfx')
parts, cur = {}, None
for l in open(os.path.join(D, 'shaders.glsl'), encoding='utf-8'):
    m = re.match(r'//@ (\w+)', l)
    if m: cur = parts.setdefault(m.group(1), []); continue
    l = re.sub(r'//.*', '', l).rstrip()
    if cur is not None and l.strip(): cur.append(l.strip())
out = ['/* made from shaders.glsl by tools/mkglsl.py: change that file, not this one */']
for n, ls in parts.items(): out.append('static const char GLSL_%s[] =\n%s;' % (n, '\n'.join('"%s\\n"' % l.replace('\\', '\\\\').replace('"', '\\"') for l in ls)))
def put(name, t):
    f = os.path.join(D, name)
    if not os.path.exists(f) or open(f, encoding='utf-8').read() != t: open(f, 'w', encoding='utf-8', newline='\n').write(t)
put('glsl.h', '\n'.join(out) + '\n')
js = open(os.path.join(D, '..', '..', 'app', 'assets', 'link', 'screen.js'), encoding='utf-8').read()
body = re.search(r"var BODY = \[\n(.*?)\]\.join\(''\)", js, re.S).group(1)
rows = re.findall(r"^\s*'(.*)',?\s*$", body, re.M)      # each a plain string with \n in it: the same in C
assert rows and '"' not in ''.join(rows)
put('look_glsl.h', '/* made from app/assets/link/screen.js by tools/mkglsl.py: change that file, not this one */\n#define GLSL_look \\\n'
    + ' \\\n'.join('"%s"' % r for r in rows) + '\n')
