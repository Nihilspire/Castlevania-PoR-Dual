"""every sub-weapon, spell and dual crush, put in the hand before a warp, used beside an enemy: skills.py [jon|cha|crush...]"""
import json, sys, take
from take import Take, sheet, S, O
from concurrent.futures import ThreadPoolExecutor
def one(a):
    who, idx = a; t = Take('%s_%02x' % a)
    try:
        t.cmd('load 1', 'run 30', 'god 1', 'phase 1', 'wide 43')
        at = {'jon': 0x0211217E, 'cha': 0x021121EA, 'crj': 0x0211218A, 'crc': 0x021121F6}[who]
        for k in (0, 0x20, 0x30): t.cmd('poke 0x%08x 0x%x 2' % (at + k, idx))
        if who in ('jon', 'crj'): t.cmd('run 8 X', 'run 30')
        t.cmd('warp 0 1 2 200 150', 'settle 600 40', 'cap 1 0', 'run 20', 'poke 0x02112170 0x285 2'); t.tag = 'before'; t.run(20)
        got = t.d.u16(at); mp = t.d.u16(0x02112170)
        if who == 'cha': t.tag = 'charge'; t.run(110, 'UY'); t.tag = 'spell'; t.run(170)
        elif who == 'jon': t.tag = 'throw'; t.run(6, 'UY'); t.run(64); t.run(6, 'UY'); t.run(110)
        else: t.tag = 'crush'; t.run(6, 'UX'); t.run(420)
        used = mp - t.d.u16(0x02112170); l = t.close(); return a, '%s  [slot %02x, MP %d]' % (l, got, used), t
    except Exception as e:
        return a, 'FAILED %s' % e, None
if __name__ == '__main__':
    W = sys.argv[1:] or ['jon', 'cha', 'cr']; J = []
    if 'jon' in W: J += [('jon', i) for i in range(0x0A, 0x27)]
    if 'cha' in W: J += [('cha', i) for i in range(0x27, 0x51)]
    if 'cr' in W: J += [('crj', i) for i in range(1, 12)]
    if any(':' in w for w in W): J = [(w.split(':')[0], int(w.split(':')[1], 16)) for w in W]
    it = []
    with ThreadPoolExecutor(8) as x:
        for a, l, t in x.map(one, J):
            print(l, flush=True)
            if t:
                w = t.worst(1); b = {}
                for k, q in w.items():
                    for r in q: b.setdefault(int(r['n']), []).append('%s %.0f' % (k, r[k]))
                it += [(t.name, n, ' '.join(v)) for n, v in b.items()]
    for i in range(0, len(it), 18): sheet(it[i:i + 18], S + 'skills%d.png' % (i // 18))
