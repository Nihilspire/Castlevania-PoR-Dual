#!/bin/bash
# SELECT's status page (0.61, DOMINUS with LINK PANEL off): StatusPageTest on the plain JVM, selectcheck.py (the real game's SELECT in the
# driver, USA and Europe), statustest.py (status.js against the game's own page, pixel for pixel; MAKE=1 captures the states
# anew, about 3 minutes) and statuspage.py (the page in the panel's place in headless Chromium). About 2 minutes. Run it in
# place: wsl -e bash '<por-dual>/tests/status/status.sh'
set -e
H=$(cd "$(dirname "$0")" && pwd)
PD=$(cd "$H/../.." && pwd)
O=$(mktemp -d)
trap 'rm -rf "$O"' EXIT
J="$PD/app/src/com/jack/pordual"
javac -nowarn --release 8 -encoding UTF-8 -d "$O" "$J/StatusPage.java" "$J/RunWatch.java" "$J/Ds.java" "$H/StatusPageTest.java" 2>&1 | grep -v '^warning\|^[0-9] warning' || true
java -cp "$O" com.jack.pordual.StatusPageTest
[ -n "$JVM_ONLY" ] && exit 0
python3 "$H/selectcheck.py" "$O"
python3 "$H/selectcheck.py" "$O" eu
for r in usa eu; do
    { [ -n "$MAKE" ] || [ ! -f ~/por-work/status/$r/0.bin ]; } && python3 "$H/mkstates.py" $r $([ $r = eu ] && echo 24 || echo 60)
    python3 "$H/statustest.py" $r
done
python3 "$H/statuspage.py"
