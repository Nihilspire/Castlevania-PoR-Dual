#!/bin/bash
# Builds "Portrait of Ruin Dual X.Y.apk" (no Gradle, no NDK): libpordual.so (SeedlessDS-Core + our JNI),
# the Java host, the menu and the Link page.
# VERSION in MainActivity.java is the one source of truth (versionCode = major*1000+minor).
# Needs: tools/setup_toolchain.sh run once; aapt zipalign apksigner dalvik-exchange javac keytool; android.jar (API 33).
# Signing: tools/pordual.keystore, password in tools/pordual.keystore.pass (made on the first build). Never print it.
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd)
C=$HOME/.cache/por-dual-build
ANDROID_JAR=${ANDROID_JAR:-$HOME/src/platforms/android-33/android.jar}
VER=$(grep -o 'VERSION = "[^"]*"' "$ROOT/app/src/com/jack/pordual/MainActivity.java" | cut -d'"' -f2)
CODE=$(echo "$VER" | awk -F. '{print $1*1000+$2}')
echo "Portrait of Ruin Dual $VER (versionCode $CODE)"
sed -i "s/android:versionName=\"[^\"]*\"/android:versionName=\"$VER\"/; s/android:versionCode=\"[^\"]*\"/android:versionCode=\"$CODE\"/" "$ROOT/app/AndroidManifest.xml"
sed -i "s/var VERSION = '[^']*'/var VERSION = '$VER'/" "$ROOT/app/assets/link/app.js"

# assets the core needs at run time, and the licences (GPL-3.0 core: source goes with any shared APK)
A=$ROOT/app/assets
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
cp "$ROOT/native/rcheevos/LICENSE" "$A/licenses/rcheevos-MIT.txt"   # 0.28: RetroAchievements
cp "$ROOT/CREDITS.md" "$A/licenses/CREDITS.md"

# the native library
bash "$ROOT/tools/build_native.sh" android
mkdir -p "$ROOT/out/android"
cp "$C/out/android/libpordual.so" "$ROOT/out/android/"

B=$C/apk; rm -rf "$B"; mkdir -p "$B/gen" "$B/classes" "$B/lib/arm64-v8a"
[ -f "$ROOT/app/res/mipmap-mdpi/ic_launcher.png" ] || python3 "$ROOT/tools/make_icon.py"
aapt package -f -m -J "$B/gen" -M "$ROOT/app/AndroidManifest.xml" -S "$ROOT/app/res" -A "$ROOT/app/assets" -I "$ANDROID_JAR" -F "$B/res.apk"
find "$B/gen" "$ROOT/app/src" -name '*.java' -printf '"%p"\n' > "$B/sources.txt"
if ! javac -nowarn --release 8 -encoding UTF-8 -cp "$ANDROID_JAR" -d "$B/classes" @"$B/sources.txt" > "$B/javac.log" 2>&1; then
  grep -v "^Note:" "$B/javac.log"; echo "javac failed"; exit 1
fi
dalvik-exchange --dex --min-sdk-version=26 --output="$B/classes.dex" "$B/classes"
cp "$B/res.apk" "$B/unsigned.apk"
cp "$ROOT/out/android/libpordual.so" "$B/lib/arm64-v8a/"
(cd "$B" && aapt add unsigned.apk classes.dex >/dev/null && aapt add -0 so unsigned.apk lib/arm64-v8a/libpordual.so >/dev/null)
zipalign -f -p 16 "$B/unsigned.apk" "$B/aligned.apk"

KS=${KS:-$ROOT/tools/pordual.keystore}
ALIAS=${KS_ALIAS:-pordual}
if [ ! -f "$KS" ] && [ "$KS" = "$ROOT/tools/pordual.keystore" ]; then
  [ -f "$KS.pass" ] || { head -c 18 /dev/urandom | base64 | tr -d '/+=' > "$KS.pass"; chmod 600 "$KS.pass"; }
  P=$(cat "$KS.pass")
  keytool -genkeypair -keystore "$KS" -storetype PKCS12 -storepass "$P" -keypass "$P" -alias pordual \
    -keyalg RSA -keysize 2048 -validity 20000 -dname "CN=Portrait of Ruin Dual, O=Jack" >/dev/null 2>&1
  unset P
  echo "made a new signing key: $KS (password in its .pass file; back both up)"
fi
OUT="$ROOT/../Portrait of Ruin Dual $VER.apk"
apksigner sign --ks "$KS" --ks-pass "file:$KS.pass" --ks-key-alias "$ALIAS" --out "$OUT" "$B/aligned.apk"
apksigner verify "$OUT" && ls -la "$OUT"
# nothing from the game in the APK: random pieces of the ROM must not appear in any entry
python3 "$ROOT/tools/romcheck_apk.py" "$OUT" "${POR_ROM:-$HOME/por-work/rom.nds}"
