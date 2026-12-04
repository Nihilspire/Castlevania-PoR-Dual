#!/bin/bash
# SETTINGS > CONTROLLER BUTTONS (0.21): Keymap.java on the PC (KeymapTest.java), then the menu page in headless
# Chromium (tests/menutest.py, which walks the CONTROLLER BUTTONS page too). A few seconds.
set -e
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
ANDROID_JAR=${ANDROID_JAR:-$HOME/src/platforms/android-33/android.jar}
O=$(mktemp -d)
trap 'rm -rf "$O"' EXIT
javac -nowarn --release 8 -encoding UTF-8 -cp "$ANDROID_JAR" -d "$O" \
  "$ROOT/app/src/com/jack/pordual/Keymap.java" "$ROOT/app/src/com/jack/pordual/Ds.java" "$ROOT/tests/keymap/KeymapTest.java"
# the plain JVM, no android.jar: Keymap must use nothing of Android's but constants
java -cp "$O" com.jack.pordual.KeymapTest
cd "$ROOT" && python3 tests/menutest.py
