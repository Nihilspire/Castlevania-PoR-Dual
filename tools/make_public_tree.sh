#!/bin/bash
# The public copy for GitHub (Nihilspire/Castlevania-PoR-Dual), the Dual only, from a version's source zip:
#   bash tools/make_public_tree.sh 0.22 [out-dir]        (default ~/por-release/tree)
# Then <out-dir>.zip is the release's source zip (the same files under por-dual/).
#
# README.md = the project's RELEASE.md as it is now (the players' page; GitHub shows it), DEVELOPMENT.md = the
# project's README.md (build, test, changes), LICENSE = GPL-3.0. Left out: the Link and Guide apps with their builds,
# tests and icons (the user: "Only include DUAL for now"), RELEASE-discord.txt, out/ (prebuilt, in .gitignore), and
# CLAUDE.md (the sessions' notes, with a Windows path and device serials; the user's "Yes, remove it", Dec 11).
# The source zip is make_source_zip.py's, which refuses keys and passwords; this only takes files away and renames,
# then checks again for key files and the ROM's kinds of files.
set -euo pipefail
V=${1:?version, e.g. 0.22}
OUT=${2:-$HOME/por-release/tree}
HERE=$(cd "$(dirname "$0")/.." && pwd)
ZIP="$HERE/../Portrait of Ruin Dual $V source.zip"
[ -f "$ZIP" ] || { echo "no source zip: $ZIP"; exit 1; }
grep -q "^# Portrait of Ruin Dual $V" "$HERE/RELEASE.md" || { echo "RELEASE.md's title isn't $V"; exit 1; }

rm -rf "$OUT" "$OUT.zip"; mkdir -p "$OUT"
T=$(mktemp -d); unzip -q "$ZIP" -d "$T"
cp -a "$T/por-dual/." "$OUT/"; rm -rf "$T"
cd "$OUT"
rm -rf linkapp guideapp tests/link tests/guide tools/icon/link-lab out
rm -f tools/build_link_apk.sh tools/build_guide_apk.sh tools/guide_page.sh RELEASE-discord.txt CLAUDE.md
# No CLAUDE.md on GitHub, ever (the user, Dec 16: "There should be no claude.md in github ever"): Claude's notes at
# any depth and in any case (CLAUDE.md, CLAUDE.local.md, any claude*.md, a .claude folder) are left out, and the zip
# is checked for them again at the end.
cl=$(find . \( -iname 'claude*.md' -o -iname '.claude' \) -print)
if [ -n "$cl" ]; then
  printf '%s\n' "$cl" | sed 's/^/left out: /'
  printf '%s\n' "$cl" | while IFS= read -r f; do rm -rf -- "$f"; done
fi
mv README.md DEVELOPMENT.md
cp "$HERE/RELEASE.md" README.md
rm -f RELEASE.md
cp app/assets/licenses/GPL-3.0.txt LICENSE

bad=$(find . -type f \( -iname '*.keystore*' -o -iname '*.jks*' -o -iname '*.p12' -o -iname '*.pfx' -o -iname '*.pass' \
  -o -iname '*.keypass' -o -iname '*.nds' -o -iname '*.dss' -o -iname '*.dsv' -o -iname '*.sav' -o -iname '*.bin' \
  -o -iname '*.apk' -o -iname '*.idsig' -o -iname '*.so' -o -iname '*.ppm' -o -iname '*.gif' -o -iname '*.mp4' \) )
[ -z "$bad" ] || { echo "refusing, these shouldn't be public:"; echo "$bad"; exit 1; }
left=$(find . -path ./tools/icon -prune -o -path ./app/res -prune -o -type f -iname '*.png' -print)
[ -z "$left" ] || { echo "refusing, pictures outside the icons (game art?):"; echo "$left"; exit 1; }

P=$(mktemp -d); ln -s "$OUT" "$P/por-dual"
(cd "$P" && zip -qr -X "$OUT.zip" por-dual/ -x 'por-dual/.git/*')
rm -rf "$P"
z=$(unzip -Z1 "$OUT.zip" | grep -iE '(^|/)(claude[^/]*\.md|\.claude)(/|$)' || true)
[ -z "$z" ] || { echo "refusing, Claude's notes in the zip:"; echo "$z"; rm -f "$OUT.zip"; exit 1; }
echo "$OUT: $(find . -type f | wc -l) files; $OUT.zip $(( $(stat -c %s "$OUT.zip") / 1024 )) KB"
