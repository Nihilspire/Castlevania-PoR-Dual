#!/bin/bash
# tests/ra/jvm (0.28): the app's RetroAchievements on the PC. Ra.java and Native.java as in the APK, over
# native/rajni.c + ra.c + rcheevos built for the PC's JVM (testlib.c stands in for the core: the hooks, main RAM),
# talking HTTP to mockserver.py (never RA's server), under -Xcheck:jni. About a minute.
# Run in place: wsl -e bash '<por-dual>/tests/ra/jvm/jvm.sh'   Work: ~/por-work/ra/jvm
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../../.." && pwd)
W=${W:-$HOME/por-work/ra/jvm}
JDK=${JDK:-/usr/lib/jvm/java-25-openjdk-amd64}
CORE=${CORE:-$HOME/src/seedless-core-por}
EU=${EU:-$HOME/por-work/eu/eu.nds}
USA=${USA:-$HOME/por-work/rom.nds}
rm -rf "$W"; mkdir -p "$W/lib" "$W/classes"
RC="$ROOT/native/rcheevos"
mapfile -t RCS < <(find "$RC/src" -name '*.c' | sort)

echo "building libpordual.so for the PC (rajni.c, ra.c, rcheevos, testlib.c)"
gcc -shared -fPIC -O1 -w -D_GNU_SOURCE -DRC_DISABLE_LUA=1 -DRC_HASH_NO_DISC -DRC_HASH_NO_ENCRYPTED -DRC_HASH_NO_ZIP \
  -I"$JDK/include" -I"$JDK/include/linux" -I"$ROOT/native" -I"$RC/include" -I"$RC/src" -I"$CORE/include" \
  -o "$W/lib/libpordual.so" "$ROOT/native/rajni.c" "$ROOT/native/ra.c" "$HERE/testlib.c" "${RCS[@]}" -lpthread -lm

echo "compiling Ra.java, Native.java, RaJniTest.java"
"$JDK/bin/javac" -nowarn --release 17 -encoding UTF-8 -d "$W/classes" \
  "$ROOT/app/src/com/jack/pordual/Ra.java" "$ROOT/app/src/com/jack/pordual/Native.java" "$HERE/RaJniTest.java"

python3 -I "$HERE/mockserver.py" "$ROOT/tests/ra/mock" "$W" "$W/port" &
MP=$!
trap 'kill $MP 2>/dev/null' EXIT
for i in $(seq 50); do [ -s "$W/port" ] && break; sleep 0.1; done
PORT=$(cat "$W/port")
echo "mock server on 127.0.0.1:$PORT"

set +e
POR_RA_VERBOSE=1 "$JDK/bin/java" -Xcheck:jni -Djava.library.path="$W/lib" -cp "$W/classes" com.jack.pordual.RaJniTest \
  "http://127.0.0.1:$PORT" "$W" "$EU" "$USA" 2> "$W/stderr.log"
R=$?
echo "requests: $(wc -l < "$W/requests.log"); rc_client's log: $W/stderr.log"
grep -iE "WARNING in native method|FATAL|Exception" "$W/stderr.log" | head -5
if grep -qiE "WARNING in native method|FATAL ERROR" "$W/stderr.log"; then echo "FAIL -Xcheck:jni complained"; R=1; fi

# 0.29: the ACHIEVEMENTS page's JSON (Ra.achievementsJson) as the test saved it parses, with every field the page reads;
# the pictures (icon, badge) are file:// URLs of PNGs kept in $W/badges, "" for 900002 (its badge name isn't plain)
python3 -I - "$W" <<'EOF' || R=1
import json, os, sys
from urllib.parse import unquote
w, bad = sys.argv[1], 0
want = {'title', 'icon', 'unlocked', 'total', 'points', 'pointsTotal', 'unsupported', 'list'}
row = {'b', 'id', 'pts', 'title', 'desc', 'prog', 'pct', 'time', 'type', 'rarity', 'badge'}
def kept(u, name):
    p = unquote(u[len('file://'):]) if u.startswith('file:///') else ''
    return p == os.path.join(w, 'badges', name) and open(p, 'rb').read(8) == b'\x89PNG\r\n\x1a\n'
for name, buckets in (('list_loaded.json', [1, 1, 1]), ('list_almost.json', [5, 7, 1]), ('list_waited.json', [7, 1, 2]),
                      ('list_refetch.json', [1, 2, 2])):
    try:
        d = json.load(open(os.path.join(w, name), encoding='utf-8'))
        ok = set(d) == want and len(d['list']) == 3 and all(set(r) == row for r in d['list']) \
            and [r['b'] for r in d['list']] == buckets and d['total'] == 3 \
            and not any(r['id'] >= 101000000 or r['title'].startswith('Warning') for r in d['list'])
        by = {r['id']: r['badge'] for r in d['list']}
        pics = kept(d['icon'], 'g_90000.png') and kept(by[900003], 'b_90003.png') and by[900002] == '' \
            and (kept(by[900001], 'b_90001.png') or name == 'list_refetch.json')
    except Exception as e:
        ok, pics, d = False, False, e
    print(('PASS' if ok else 'FAIL') + ' the page JSON %s parses, groups %s, 3 (no warning entry)' % (name, buckets))
    print(('PASS' if pics else 'FAIL') + ' its pictures are the kept files (%s)' % name)
    bad += (not ok) + (not pics)
sys.exit(1 if bad else 0)
EOF
exit $R
