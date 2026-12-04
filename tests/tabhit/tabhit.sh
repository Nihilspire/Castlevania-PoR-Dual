#!/bin/bash
# The pull tab's tap area (0.25): TabBox.java on the PC (TabHitTest.java). A second.
# Run it in place: wsl -e bash '<por-dual>/tests/tabhit/tabhit.sh'
set -e
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
O=$(mktemp -d)
trap 'rm -rf "$O"' EXIT
# the plain JVM, no android.jar: TabBox uses nothing of Android's
javac -nowarn --release 8 -encoding UTF-8 -d "$O" \
  "$ROOT/app/src/com/jack/pordual/TabBox.java" "$ROOT/tests/tabhit/TabHitTest.java"
java -cp "$O" com.jack.pordual.TabHitTest
