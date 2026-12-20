#!/bin/bash
# Where the game, the map, the LINK panel and the tab go in every SCREEN LAYOUT, from the app's own layout code (0.60).
# LINK PANEL OFF, and DOMINUS (0.61), are checked by LayoutTest; with the panel on, every state is compared with an older
# release's when its MainActivity.java is given: BASE=~/por-work/src59/MainActivity.java (DOMINUS left out against one
# from before 0.61, which had the panel above the map). A few seconds. Run it in place.
set -e
H=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$H/../.." && pwd)
O=$(mktemp -d)
trap 'rm -rf "$O"' EXIT
mkdir -p "$O/fake/android/graphics" "$O/fake/android/animation" "$O/fake/android/view/animation"
cat > "$O/fake/android/graphics/Point.java" <<'J'
package android.graphics;
public class Point { public int x, y; }
J
cat > "$O/fake/android/view/animation/DecelerateInterpolator.java" <<'J'
package android.view.animation;
public class DecelerateInterpolator {}
J
# a slide runs whole as it starts: five steps, `each` after each one
cat > "$O/fake/android/animation/ValueAnimator.java" <<'J'
package android.animation;
public class ValueAnimator {
    public interface AnimatorUpdateListener { void onAnimationUpdate(ValueAnimator a); }
    public static Runnable each;
    float from, to, at;
    AnimatorUpdateListener l;
    public static ValueAnimator ofFloat(float a, float b) { ValueAnimator v = new ValueAnimator(); v.from = a; v.to = b; return v; }
    public void setDuration(long ms) {}
    public void setInterpolator(Object o) {}
    public void addUpdateListener(AnimatorUpdateListener x) { l = x; }
    public Object getAnimatedValue() { return at; }
    public void cancel() {}
    public void start() { for (int i = 1; i <= 5; i++) { at = from + (to - from) * i / 5f; l.onAnimationUpdate(this); if (each != null) each.run(); } }
}
J
build() {   # MainActivity.java, out dir
    mkdir -p "$2/gen"
    python3 "$H/mkharness.py" "$1" "$2/gen/Act.java"
    # an older release has no sideRect or sideScreen: only its dump is run
    local T="$H/LayoutTest.java"
    if ! grep -q 'sideScreen()' "$1" || ! grep -q 'dominusThree(' "$1"; then
        T="$2/gen/LayoutTest.java"
        python3 - "$H/LayoutTest.java" "$T" <<'P'
import sys
s = open(sys.argv[1], encoding='utf-8').read()
s = s.replace('a.status.shown', 'a.running')
s = s.replace('a.sideScreen()', 'null').replace('Act.dominusThree(q[0], q[1], true)', 'new int[3][4]').replace('Act.sideRect(q[0], q[1], q[2], q[3], 1f)', 'null')
open(sys.argv[2], 'w', encoding='utf-8').write(s)
P
    fi
    javac -nowarn -encoding UTF-8 -d "$2" "$O"/fake/android/*/*.java "$O/fake/android/view/animation/DecelerateInterpolator.java" \
        "$H/Fakes.java" "$2/gen/Act.java" "$ROOT/app/src/com/jack/pordual/TabBox.java" "$T"
}
build "${MA:-$ROOT/app/src/com/jack/pordual/MainActivity.java}" "$O/new"   # MA: another copy, to see the test fail
java -cp "$O/new" com.jack.pordual.LayoutTest
if [ -n "$BASE" ]; then
    build "$BASE" "$O/old"
    java -cp "$O/new" com.jack.pordual.LayoutTest dump > "$O/new.txt"
    java -cp "$O/old" com.jack.pordual.LayoutTest dump > "$O/old.txt"
    if ! grep -q 'dominusThree(' "$BASE"; then
        sed -i '/ DOMINUS /d' "$O/new.txt" "$O/old.txt"; echo "DOMINUS left out: $BASE is from before 0.61"
    fi
    [ -s "$O/new.txt" ] || { echo "FAIL: no dump"; exit 1; }
    if cmp -s "$O/new.txt" "$O/old.txt"; then echo "LINK PANEL ON: $(wc -l < "$O/new.txt") states, all as in $BASE"
    else echo "FAIL: states differ from $BASE"; diff "$O/old.txt" "$O/new.txt" | head -20; exit 1; fi
fi
