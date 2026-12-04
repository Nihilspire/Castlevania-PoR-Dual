#!/bin/bash
# The panel's tabs under a finger (0.26): tabtap.py at every layout and TAB SIZE, from two saves (a new game's
# entrance and the 1000% file). About a minute each. Run in place: wsl -e bash '<por-dual>/tests/tabtap/tabtap.sh'
P=$(cd "$(dirname "$0")/../.." && pwd)
cd "$P"
D=~/por-work/dumps
O=~/por-work/tabtap
mkdir -p "$O"
fail=0
for ram in save35480_keep newgame_entrance; do
  echo "== $ram"
  mkdir -p "$O/$ram"
  python3 tests/tabtap/tabtap.py ~/por-work/rom.nds "$D/$ram.bin" "$O/$ram" || fail=$((fail+1))
done
echo "runs failed: $fail"
[ $fail -eq 0 ]
