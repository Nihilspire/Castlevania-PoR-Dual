#!/bin/bash
# 0.27: the releases (Ds.region) and each release's own save states (Ds.swapStates) on the PC
# (RegionStatesTest.java). A second. Run it in place: wsl -e bash '<por-dual>/tests/region/region.sh'
set -e
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
O=$(mktemp -d)
trap 'rm -rf "$O"' EXIT
# the plain JVM, no android.jar: Ds uses nothing of Android's
javac -nowarn --release 8 -encoding UTF-8 -d "$O" \
  "$ROOT/app/src/com/jack/pordual/Ds.java" "$ROOT/tests/region/RegionStatesTest.java"
java -cp "$O" com.jack.pordual.RegionStatesTest
