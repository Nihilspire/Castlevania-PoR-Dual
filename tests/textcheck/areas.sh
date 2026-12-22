#!/bin/bash
# 0.64: areas.py at every layout textcheck.sh has (the Duo's lower display and ORIGINAL's top, DOMINUS and the drawer on
# the Duo, the Konkr and the Pocket S), NORMAL TAB SIZE, and the short pages at LARGER too; JOBS=4 at a time. PAGE=
# another copy of the panel (to compare its hashes), OUT= where the hashes and logs go, ROM= / RAM= another ROM or dump.
H=$(cd "$(dirname "$0")" && pwd)
export H OUT=${OUT:-~/por-work/textcheck/areas} PAGE=${PAGE:-$H/../../app/assets/link}
mkdir -p "$OUT"; rm -f "$OUT"/*.log "$OUT"/*.json
printf '%s\n' "1100 960 0 0 0" "1651 1080 0 0 0" "768 540 3 1 0" "768 540 3 1 2" "768 1080 3 0 0" "512 640 2 0 0" \
  "384 320 2 1 0" "384 320 2 1 2" "1024 1440 4 0 0" "1024 720 4 1 0" |
  xargs -P ${JOBS:-4} -d '\n' -I{} bash -c 'n=$(echo "{}" | tr " " _); python3 "$H/areas.py" {} "$PAGE" "$OUT/$n.json" > "$OUT/$n.log" 2>&1; echo "exit $?" >> "$OUT/$n.log"'
grep -hv '^exit' "$OUT"/*.log
bad=$(grep -Lx 'exit 0' "$OUT"/*.log | wc -l); echo "runs with faults: $bad"
[ $bad -eq 0 ]
