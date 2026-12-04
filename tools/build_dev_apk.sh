#!/bin/bash
# Builds "Portrait of Ruin Dual X.Y DEV.apk": the DEV build (docs/roomscan.md), package com.jack.pordual.dev,
# label "PoR Dual DEV", installs beside the release with its own saves. SETTINGS has a DEV row for GOD MODE
# and PHASE. The release sources and the release build are never touched: the app is copied to the cache
# tree and changed there (tools/make_dev_app.py); the library is built with DEV=1 (-DPOR_DEV) into
# out/android-dev. Signed with the Dual's key (tools/pordual.keystore; never print its password).
# Same tools as tools/build_apk.sh.
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd)
C=$HOME/.cache/por-dual-build
ANDROID_JAR=${ANDROID_JAR:-$HOME/src/platforms/android-33/android.jar}
VER=$(grep -o 'VERSION = "[^"]*"' "$ROOT/app/src/com/jack/pordual/MainActivity.java" | cut -d'"' -f2)
CODE=$(echo "$VER" | awk -F. '{print $1*1000+$2}')
echo "Portrait of Ruin Dual $VER DEV (versionCode $CODE)"

# the app, copied and made DEV
S=$C/dev/app
rm -rf "$C/dev"; mkdir -p "$C/dev"
cp -r "$ROOT/app" "$S"
sed -i "s/android:versionName=\"[^\"]*\"/android:versionName=\"$VER-dev\"/; s/android:versionCode=\"[^\"]*\"/android:versionCode=\"$CODE\"/" "$S/AndroidManifest.xml"
sed -i "s/var VERSION = '[^']*'/var VERSION = '$VER'/" "$S/assets/link/app.js"
python3 "$ROOT/tools/make_dev_app.py" "$S"

# assets the core needs at run time, and the licences (as build_apk.sh)
A=$S/assets
mkdir -p "$A/system" "$A/licenses"
SD=$HOME/src/seedlessds
cp "$SD/app/src/main/assets/nds_bios_arm9_replacement.bin" "$SD/app/src/main/assets/nds_bios_arm7_replacement.bin" "$A/system/"
python3 - "$SD/app/src/main/assets/game_database.xml" "$A/system/game_database.xml" <<'PY'
import re, sys
src = open(sys.argv[1], encoding='utf-8').read()
head = src[:src.index('<cartridge')]
ents = re.findall(r"(  <cartridge title='ACB[EJP]'>.*?</cartridge>\n)", src, re.S)
tail = src[src.rindex('</cartridge>') + len('</cartridge>\n'):]
open(sys.argv[2], 'w', encoding='utf-8').write(head + ''.join(ents) + tail)
PY
cp "$SD/LICENSE" "$A/licenses/GPL-3.0.txt"
cp "$SD/app/src/main/assets/licenses/BIOS-BSD-2-Clause.txt" "$A/licenses/"
cp "$SD/app/src/main/assets/licenses/Lua-MIT.txt" "$A/licenses/"
cp "$SD/app/src/main/assets/licenses/melonDS-game-database.txt" "$A/licenses/"
cp "$ROOT/CREDITS.md" "$A/licenses/CREDITS.md"

# the DEV library
(cd "$C" && make -f native/Makefile TARGET=android DEV=1 -j12 android)
LIB=$C/out/android-dev/libpordual.so
nm -D "$LIB" 2>/dev/null | grep -q Java_com_jack_pordual_Native_dev || llvm-nm -D "$LIB" | grep -q Java_com_jack_pordual_Native_dev

B=$C/apk-dev; rm -rf "$B"; mkdir -p "$B/gen" "$B/classes" "$B/lib/arm64-v8a"
aapt package -f -m -J "$B/gen" -M "$S/AndroidManifest.xml" -S "$S/res" -A "$S/assets" -I "$ANDROID_JAR" \
    --rename-manifest-package com.jack.pordual.dev -F "$B/res.apk"
find "$B/gen" "$S/src" -name '*.java' -printf '"%p"\n' > "$B/sources.txt"
if ! javac -nowarn --release 8 -encoding UTF-8 -cp "$ANDROID_JAR" -d "$B/classes" @"$B/sources.txt" > "$B/javac.log" 2>&1; then
  grep -v "^Note:" "$B/javac.log"; echo "javac failed"; exit 1
fi
dalvik-exchange --dex --min-sdk-version=26 --output="$B/classes.dex" "$B/classes"
cp "$B/res.apk" "$B/unsigned.apk"
cp "$LIB" "$B/lib/arm64-v8a/"
(cd "$B" && aapt add unsigned.apk classes.dex >/dev/null && aapt add -0 so unsigned.apk lib/arm64-v8a/libpordual.so >/dev/null)
zipalign -f -p 16 "$B/unsigned.apk" "$B/aligned.apk"

KS=$ROOT/tools/pordual.keystore
OUT="$ROOT/../Portrait of Ruin Dual $VER DEV.apk"
apksigner sign --ks "$KS" --ks-pass "file:$KS.pass" --ks-key-alias pordual --out "$OUT" "$B/aligned.apk"
apksigner verify "$OUT" && ls -la "$OUT"
aapt dump badging "$OUT" | grep -E "^package|application-label:" || true
python3 "$ROOT/tools/romcheck_apk.py" "$OUT" "${POR_ROM:-$HOME/por-work/rom.nds}"
