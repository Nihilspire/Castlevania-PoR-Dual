"""Checks tests/ra/ra.sh's runs (0.28, RetroAchievements softcore; 0.30, RA's warning entry hidden: the counts below
stay the set's own 3; 0.31, run F: a state's progress kept until its set loads). Usage: python3 -I racheck.py OUTDIR"""
import os
import re
import sys

O = sys.argv[1]
EU_HASH = '9d45cdbb61f211198acce8d2baac379b'
USA_HASH = '75f46c826a984097da34a46cbb09942d'
EV = re.compile(r'^raev (\d+) (\d+) (\d+) (.*?) \| (.*) \(ra frame (\d+)\)$')
fails = []


def check(ok, what):
    print(('  ok   ' if ok else '  FAIL ') + what)
    if not ok:
        fails.append(what)


def run(name):
    """blocks of events by MARK, other lines, the requests"""
    d = os.path.join(O, name)
    out = open(os.path.join(d, 'out.txt')).read().splitlines()
    blocks, cur, lines = {}, 'start', []
    blocks[cur] = []
    for ln in out:
        if ln.startswith('MARK '):
            cur = ln[5:].strip()
            blocks[cur] = []
            continue
        m = EV.match(ln)
        if m:
            t, i, p, title, desc, f = m.groups()
            blocks[cur].append(dict(type=int(t), id=int(i), points=int(p), title=title, desc=desc, frame=int(f)))
        lines.append(ln)
    reqf = os.path.join(d, 'mock', 'requests.log')
    reqs = open(reqf).read().splitlines() if os.path.exists(reqf) else []
    err = open(os.path.join(d, 'err.txt'), errors='replace').read()
    return blocks, lines, reqs, err


def evs(block, t, i=None):
    return [e for e in block if e['type'] == t and (i is None or e['id'] == i)]


def progress(block, i=900003):
    """the last measured count shown for achievement i in a block"""
    p = [e for e in block if e['type'] in (7, 9) and e['id'] == i]
    if not p:
        return None, None
    n = p[-1]['desc'].split('/')[0]
    return int(n) if n.isdigit() else None, p[-1]['frame']


def awards(reqs):
    return [r for r in reqs if 'r=awardachievement' in r]


def no_hardcore(reqs):
    return not any('&h=1' in r for r in reqs)


print('A: Europe, password login, unlocks, progress beside a state')
b, lines, reqs, err = run('A')
allev = [e for k in b for e in b[k]]
check(any(e['type'] == 100 and e['id'] == 0 and e['title'] == 'TestUser' for e in allev), 'logged in as TestUser')
check(any(e['type'] == 101 and e['id'] == 0 and e['points'] == 9407 and e['desc'] == '0/3' for e in allev),
      'set 9407 loaded, 0/3')
check(any(l.startswith('ra game 9407|') and l.endswith('|0|3|' + EU_HASH) for l in lines),
      'game line names the Europe hash')
check(any(f'r=achievementsets&u=TestUser&t=mocktoken123&m={EU_HASH}' in r for r in reqs),
      'identified by the Europe hash, with the token from the login')
check(any('r=startsession' in r and '&g=9407&h=0&' in r for r in reqs), 'session started softcore (h=0)')
check('020f97a4: 02' in lines and '0211568c: e8 03 e8 03' in lines, 'Europe game state 2 and HP 1000/1000 where read')
check(evs(b['moved'], 1, 900001), 'TEST MOVE unlocked by walking (through the player pointer)')
check(not evs(b['loaded'], 1), 'nothing unlocked before playing')
check(evs(b['lowhp'], 1, 900002) and not evs(b['moved'], 1, 900002), 'TEST LOW HP unlocked by the HP poke, not before')
ps, fs = progress(b['saved'])
pb, fb = progress(b['before-load'])
pr, fr = progress(b['restored'])
print(f'       600 FRAMES: {ps} at the save, {pb} before the load, {pr} after it (ra frames {fs} {fb} {fr})')
check(ps is not None and pb is not None and pb - ps >= 140, 'the count kept going after the save')
check(pr is not None and ps is not None and ps <= pr <= ps + 4, 'the load put the count back to the save\'s')
t = evs(b['end'], 1, 900003)
if t and pr is not None:
    want = fr + (600 - pr)
    print(f'       600 FRAMES unlocked at ra frame {t[0]["frame"]}, the restored count says {want}')
check(bool(t) and pr is not None and abs(t[0]['frame'] - (fr + 600 - pr)) <= 2,
      'TEST 600 FRAMES unlocked when the restored count reached 600')
check(any(l.startswith('ra game 9407|') and '|3|3|' in l for l in lines), '3/3 at the end')
ids = sorted(int(re.search(r'&a=(\d+)', r).group(1)) for r in awards(reqs))
WARN = (101000001, 101000002)   # 0.30: the mock set has RA's warning entry (and a made-up second, by title)
check([i for i in ids if i not in WARN] == [900001, 900002, 900003], f'one award request each ({ids})')
check(all(i in ids for i in WARN), 'the warning entries unlocked themselves, their awards sent as rc_client does')
check(not any(e['id'] in WARN or e['title'].startswith('Warning') for e in allev),
      '0.30: no event (so no card) for the warning entries')
check(all('&h=0&' in r for r in awards(reqs)) and no_hardcore(reqs), 'every request softcore (h=0), none h=1')
check(re.search(r'eu_2\.dss\.ra: \d+ bytes, written', err) is not None, 'progress written beside eu_2.dss')
check(re.search(r'eu_2\.dss\.ra: restored', err) is not None, 'progress read back at its load')
check(os.path.exists(os.path.join(O, 'A', 'root', 'User', 'savestates', 'eu_2.dss.ra')), 'eu_2.dss.ra on disk')

print('B: Europe, a state saved with no set loaded')
b, lines, reqs, err = run('B')
pb, fb = progress(b['before-load'])
pr, fr = progress(b['restored'])
print(f'       600 FRAMES: {pb} before the load, {pr} after it')
check(not os.path.exists(os.path.join(O, 'B', 'root', 'User', 'savestates', 'eu_2.dss.ra')),
      'no progress file for a state saved with no set')
check(pb is not None and pb >= 140, 'the count ran after the set loaded')
check(re.search(r'eu_2\.dss\.ra: none, started again', err) is not None, 'its load started the count again')
check(pr is None or pr <= 5, 'the count started again (none, or 5 at most, 3 frames on)')

print('C: USA, not linked to the set')
b, lines, reqs, err = run('C')
allev = [e for k in b for e in b[k]]
ld = [e for e in allev if e['type'] == 101]
check(len(ld) == 1 and ld[0]['id'] != 0 and 'Unknown game' in ld[0]['title'] and ld[0]['desc'] == USA_HASH,
      f'load refused, "Unknown game", the USA hash ({ld[0]["title"] if ld else None})')
check(any(f'r=achievementsets' in r and f'&m={USA_HASH}' in r for r in reqs), 'asked with the USA hash')
check(not any('r=startsession' in r or 'r=awardachievement' in r for r in reqs), 'no session, no awards')
check('ra game (none)' in lines, 'no game loaded')
check(not b.get('play'), 'nothing happens in play')

print('D: Europe, an unlock while the connection is down')
b, lines, reqs, err = run('D')
check(evs(b['offline'], 1, 900002), 'TEST LOW HP unlocked on the spot while offline')
check(evs(b['offline'], 17), 'DISCONNECTED raised')
check(evs(b['back'], 18), 'RECONNECTED once it was back')
aw = [r for r in awards(reqs) if '&a=900002&' in r]
check(len(aw) >= 3, f'the award tried again ({len(aw)} requests for it)')
check(any(l.startswith('ra game 9407|') and '|2|3|' in l for l in lines),
      '2/3 at the end (LOW HP, and 600 FRAMES in the 900 frames run; no walking, so not MOVE)')
check(evs(b['back'], 1, 900003), 'TEST 600 FRAMES unlocked after, its award straight through')
check(no_hardcore(reqs), 'none h=1')

print('E: Europe, token login, then QUIT TO TITLE and CONTINUE')
b, lines, reqs, err = run('E')
lg = [r for r in reqs if 'r=login2' in r]
check(len(lg) == 1 and '&t=mocktoken123' in lg[0] and '&p=' not in lg[0], 'token login sends the token, no password')
allev = [e for k in b for e in b[k]]
check(any(e['type'] == 100 and e['id'] == 0 for e in allev), 'logged in')
check(any(l.startswith('restart: game 2 up') for l in lines), 'the game restarted')
pb, fb = progress(b['before'])
pa, fa = progress(b['after'])
print(f'       600 FRAMES: {pb} before the quit, {pa} after CONTINUE')
check(pa is not None and fa is not None and fb is not None and fa > fb, 'counting again after CONTINUE')
check(len(re.findall(r'eu_1\.dss\.ra: none, started again', err)) >= 2,
      'CONTINUE\'s state load went through the hook (as did the first load)')
check(lines and lines[-1].startswith('ra game 9407|'), 'ran to the end with the set loaded')

print('F: 0.31, a state loaded before its set (CONTINUE at the app\'s start)')
b, lines, reqs, err = run('F')
ps, fs = progress(b['saved'])
pr, fr = progress(b['restored'])
po, fo = progress(b['on'])
print(f'       600 FRAMES: {ps} at the save, {pr} once the set loaded again, {po} 100 frames on')
m = re.search(r'eu_2\.dss\.ra: kept until the set loads \((\d+) bytes\)', err)
check(m is not None and int(m.group(1)) > 0, 'the state\'s progress kept while no set was loaded (%s bytes)' % (m.group(1) if m else None))
check(re.search(r'progress from before the set: \d+ bytes, put in', err) is not None, 'put in when the set loaded')
check(len(re.findall(r'r=achievementsets', '\n'.join(reqs))) == 2, 'the set asked for twice (before and after the unload)')
check(ps is not None and ps >= 190 and pr is not None and ps <= pr <= ps + 6, 'the count went on from the save\'s, not from 0')
check(po is not None and pr is not None and po - pr >= 95, 'and kept counting')
check(lines and lines[-1].startswith('ra game 9407|'), 'ran to the end with the set loaded')

print()
print('PASS' if not fails else f'FAIL: {len(fails)}')
sys.exit(1 if fails else 0)
