package com.jack.pordual;

/** BOSS HP (0.38): the bars ScreenView draws over the game, one per boss BossWatch reports, and how each comes and
 *  goes. Plain Java (no Android), tested on the PC's JVM (tests/boss, BossBarsTest) through real fights' readings;
 *  ScreenView only draws what this says. Times are uptime milliseconds.
 *  - A bar pops up (POP_MS) and its fill grows to the boss's HP (FILL_MS, eased).
 *  - A hit leaves the lost stretch pale (`trail`) until TRAIL_WAIT after the last hit, then it drains at 60% of the
 *    bar a second. HP going up (a new phase, a state loaded) moves the bar at once, no pale stretch.
 *  - At 0 HP it says DEFEATED for DEAD_MS, fading over its last FADE_DEAD_MS, then goes; it doesn't come back while
 *    the boss is still there at 0 (a beaten boss's slot can stay until the room is left: the Werewolf's did).
 *  - A boss no longer reported (the fight flag gone, a state loaded, the room left) fades out in FADE_MS. */
final class BossBars {
    static final long POP_MS = 200, FILL_MS = 700, TRAIL_WAIT = 450, DEAD_MS = 2200, FADE_DEAD_MS = 500, FADE_MS = 350;
    /** The pale stretch drains this share of the bar a second. */
    static final float DRAIN = 0.6f;

    static final class Bar {
        final int key; final String name;
        int hp, max;
        float trail;              // the pale stretch's end, in HP: catches up with hp after a hit
        long born, hitAt, deadAt, goneAt;
        Bar(int key, String name, long now) { this.key = key; this.name = name; born = now; }

        /** 0-1: popping up, fading after DEFEATED or once gone. */
        float alpha(long now) {
            float a = Math.min(1f, (now - born) / (float) POP_MS);
            if (goneAt > 0) a *= Math.max(0f, 1f - (now - goneAt) / (float) FADE_MS);
            if (deadAt > 0) a *= Math.max(0f, Math.min(1f, (DEAD_MS - (now - deadAt)) / (float) FADE_DEAD_MS));
            return Math.max(0f, a);
        }
        /** 0-1: the fill growing in as the bar pops up (eased out). */
        float grow(long now) {
            float f = Math.min(1f, Math.max(0f, (now - born) / (float) FILL_MS));
            return 1f - (1f - f) * (1f - f);
        }
        /** The HP's share of the bar and the pale stretch's end, 0-1, as drawn now. */
        float hpShare(long now) { return Math.min(1f, hp / (float) max) * grow(now); }
        float trailShare(long now) { return Math.min(1f, Math.max(hp, trail) / (float) max) * grow(now); }
        String label() { return hp == 0 ? "DEFEATED" : String.valueOf(hp); }
    }

    final java.util.ArrayList<Bar> bars = new java.util.ArrayList<Bar>();
    /** Bosses shown DEFEATED and taken away while still reported at 0 HP. */
    private final java.util.HashSet<Integer> done = new java.util.HashSet<Integer>();
    private long ticked;

    private static int indexOf(int[] a, int n, int v) { for (int i = 0; i < n; i++) if (a[i] == v) return i; return -1; }

    /** This reading's bosses (BossWatch: keys, HP, full HP, names), or nulls for none. */
    void set(int[] keys, int[] hp, int[] max, String[] names, long now) {
        int n = keys == null ? 0 : keys.length;
        for (java.util.Iterator<Integer> it = done.iterator(); it.hasNext(); ) {
            int i = indexOf(keys, n, it.next());
            if (i < 0 || hp[i] > 0) it.remove();   // gone, or back (a state loaded): a bar again
        }
        for (Bar b : bars) {
            int k = indexOf(keys, n, b.key);
            if (k < 0) { if (b.goneAt == 0 && b.deadAt == 0) b.goneAt = now; continue; }
            b.goneAt = 0;
            b.max = Math.max(1, max[k]);
            int h = Math.max(0, hp[k]);
            if (h < b.hp) { if (now - b.hitAt > TRAIL_WAIT) b.trail = b.hp; b.hitAt = now; }
            if (h > b.hp) b.trail = h;
            b.hp = h;
            if (h == 0 && b.deadAt == 0) b.deadAt = now;
            if (h > 0) b.deadAt = 0;
        }
        for (int i = 0; i < n; i++) {
            if (done.contains(keys[i])) continue;
            boolean have = false;
            for (Bar b : bars) if (b.key == keys[i] && b.goneAt == 0) have = true;
            if (have) continue;
            for (java.util.Iterator<Bar> it = bars.iterator(); it.hasNext(); ) if (it.next().key == keys[i]) it.remove();
            Bar b = new Bar(keys[i], names[i], now);
            b.max = Math.max(1, max[i]); b.hp = Math.max(0, hp[i]); b.trail = b.hp;
            if (b.hp == 0) b.deadAt = now;
            bars.add(b);
        }
        drop(now, keys, n);
    }

    /** Before drawing: the pale stretches drain; bars done with go. */
    void tick(long now) {
        float dt = Math.min(100f, Math.max(0f, now - ticked)) / 1000f;
        ticked = now;
        for (Bar b : bars)
            if (now - b.hitAt > TRAIL_WAIT && b.trail > b.hp) b.trail = Math.max(b.hp, b.trail - b.max * DRAIN * dt);
        drop(now, null, -1);
    }

    /** Faded out, or shown DEFEATED long enough (n < 0: the last reading's bosses not known, kept done). */
    private void drop(long now, int[] keys, int n) {
        for (java.util.Iterator<Bar> it = bars.iterator(); it.hasNext(); ) {
            Bar b = it.next();
            if (b.goneAt > 0 && now - b.goneAt > FADE_MS) it.remove();
            else if (b.deadAt > 0 && now - b.deadAt > DEAD_MS) { it.remove(); if (n < 0 || indexOf(keys, n, b.key) >= 0) done.add(b.key); }
        }
        if (n == 0) done.clear();
    }

    boolean isEmpty() { return bars.isEmpty(); }
    int size() { return bars.size(); }

    /** Where the bars go across the picture, in DS pixels from its left: right of the partner's portrait (DS x 184
     *  in the middle 256) to 4 px short of the edge, at most 124 wide, at least 48. {left, right}. */
    static float[] across(float picW) {
        float ex = Math.max(0f, Math.round((picW - 256f) / 2f));
        float right = picW - 4f, left = Math.max(ex + 184f, right - 124f);
        if (right - left < 48f) left = right - 48f;
        return new float[] { left, right };
    }
    /** Each bar's box: 17 DS px tall, 2 apart, from 4 down. */
    static final float TOP = 4f, ROW = 17f, GAP = 2f;
    /** Below the bars: where the OSD's box may start (36 DS px with none or one, under two or three). */
    static float osdTop(int bars) { return osdTop(bars, false); }

    /** PLANNER's pin (0.47, ScreenView.drawPin; Order of Ecclesia Dual 0.18's): a box PIN tall in the bars' column, its
     *  top TOP with no fight. */
    static final float PIN = 21f;
    /** The pin's top under `bars` bars all shown: the most it goes down. (Not an overload of pinTop(long): an int
     *  time would pick it.) */
    static float pinLowest(int bars) { return TOP + (ROW + GAP) * bars; }
    /** The pin's top now (0.47; the user: "Check to see interaction when a boss HP bar is also up"): under the lowest bar
     *  shown, each bar holding its row by its alpha, so the pin slides down as a bar pops up (POP_MS) and back up as the
     *  bottom one fades (FADE_MS, or FADE_DEAD_MS after DEFEATED) instead of jumping a row when a bar is dropped
     *  (Ecclesia's 0.18 counts the bars). A bar shown whole is never under it: bar i holds TOP + (ROW + GAP) * i to
     *  ROW below that, and the pin starts GAP under its foot. A bar fading out above one still shown keeps its row (the
     *  bars below don't move up until it's dropped), so the pin doesn't either. */
    float pinTop(long now) {
        float top = TOP;
        for (int i = 0; i < bars.size(); i++) {
            float a = Math.max(0f, Math.min(1f, bars.get(i).alpha(now)));
            top = Math.max(top, TOP + (ROW + GAP) * (i + a));
        }
        return top;
    }
    /** Where the OSD's box may start with the pin up too: under the pin at its lowest (36 DS px or more). The OSD is
     *  centred and wide enough to reach the bars' column at every width (BOSS HINT IN THE LINK PANEL is ~170 DS px). */
    static float osdTop(int bars, boolean pin) { return Math.max(36f, pinLowest(bars) + (pin ? PIN + GAP : 0f) + 4f); }
}
