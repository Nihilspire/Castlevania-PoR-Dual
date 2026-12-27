"""every boss fight, every second frame, with the light measured: whip and book, sub-weapons, spells, dual crushes, the boss's low-HP attacks, its death.  fights.py [NAME...]"""
import json, os, sys, take, mkdumps
from take import Take, sheet, S
from watch import CASES, BOSS_FLAGS, STORY, FLAGS, ENTS, SIZE, VARIANTS, HOLD_DY, mkdumps_full, room_width, player
from concurrent.futures import ThreadPoolExecutor
R = 16; ROUNDS = int(os.environ.get('ROUNDS', '150'))     # 40 s of play
N = [n for n in CASES if n not in ('stella', 'death')] + ['stella_ev', 'death_ev']
def one(name):
    bits, story, a, s, r, px, py, walk = (CASES.get(name) or VARIANTS[name]); t = Take('b_' + name); d = t.d; ids = {}
    try:
        t.cmd('load 1', 'run 30', 'god 1', 'phase 0', 'wide 43', 'cap 1 0')
        if bits: t.cmd('poke 0x%08x 0x%x 4' % (BOSS_FLAGS, d.u32(BOSS_FLAGS) & ~bits))
        if story: t.cmd('poke 0x%08x 0x%x 4' % (STORY, d.u32(STORY) & ~story))
        if name in mkdumps.STORY2_SET: t.cmd('poke 0x%08x 0x%x 4' % (mkdumps.STORY2, d.u32(mkdumps.STORY2) | mkdumps.STORY2_SET[name]))
        t.cmd('warp %d %d %d %d %d' % (a, s, r, px, py), 'settle'); t.tag = 'in'
        if walk: t.run(90, walk)
        w = room_width(d); k = talk = dead = 0; hits = 0
        while k < ROUNDS and talk < 260:
            bs = mkdumps.bosses(d); live = [b for b in bs if b['code'] >= 0x02200000 and b['hp'] > 0 and b['flags'] & 0x80]
            for b in live: ids[b['id']] = min(b['hp'], ids.get(b['id'], 99999))
            if d.u32(FLAGS) & 0x80000000: t.cmd('hold off', 'tap A 4'); t.tag = 'talk'; t.run(R - 4); talk += 1; continue
            if not live and not ids: t.tag = 'wait'; t.run(R); talk += 2; continue
            k += 1; t.cmd('poke 0x02112170 0x285 2')
            if k in (ROUNDS // 3, 2 * ROUNDS // 3, ROUNDS - 24):
                f = {ROUNDS // 3: .6, 2 * ROUNDS // 3: .25}.get(k, 0)
                for b in live: t.cmd('poke 0x%08x 0x%x 2' % (ENTS + b['s'] * SIZE + 0x128, max(1, int(min(b['hp'], mkdumps_full(b['id'], a, s) * f)))))
            if not live: t.cmd('hold off'); t.tag = 'fell'; t.run(R); dead += 1
            else:
                b = live[k % len(live)]; x, y = player(d); q = k % 20; side = -34 if x <= b['x'] else 34; face = 'R' if side < 0 else 'L'
                if q < 6: t.cmd('hold off'); t.tag = 'watch'; t.run(R); continue
                if q == 16: t.cmd('hold off', 'run 8 X'); t.tag = 'swap'; t.run(R - 8); continue
                hx = b['x'] + side; hx = min(max(hx, 56), w - 56) if w else hx
                t.cmd('hold %d %d' % (hx, max(b['y'] + HOLD_DY.get(name, 0), 16)), 'run 1 ' + face)
                if q < 10: t.tag = 'hit'; t.run(4, 'Y'); t.run(R - 4)
                elif q < 13: t.tag = 'skill'; t.run(4, 'UY'); t.run(R - 4)
                elif q == 13 and k % 40 == 13: t.tag = 'crush'; t.cmd('hold off'); t.run(4, 'UX'); t.run(200)
                else: t.tag = 'partner'; t.run(4, 'A' if q == 14 else 'W'); t.run(R - 4)
            if dead > 14: break
        l = t.close(); return l + '  [bosses %s, fell %s]' % (' '.join('%02x' % i for i in ids), dead > 0), t
    except Exception as e:
        try: t.close()
        except Exception: pass
        return '%s FAILED %r' % (name, e), t if t.rows else None
if __name__ == '__main__':
    it = []
    with ThreadPoolExecutor(8) as x:
        for l, t in x.map(one, sys.argv[1:] or N):
            print(l, flush=True)
            if t:
                b = {}
                for k, q in t.worst(2).items():
                    for r in q: b.setdefault(int(r['n']), []).append('%s %.0f' % (k, r[k]))
                it += [(t.name, n, ' '.join(v)) for n, v in b.items()]; json.dump(t.rows, open(take.O + t.name + '.json', 'w'))
    for i in range(0, len(it), 18): sheet(it[i:i + 18], S + 'fights%d.png' % (i // 18))
    print(len(it), 'pictures')
