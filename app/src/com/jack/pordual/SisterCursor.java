package com.jack.pordual;

/** The Sisters' mode by pad (0.56; the user: "Sisters requires touch controls. Would it be possible, ONLY in sisters
 *  mode to have DUEL draw a cursor on game screen that can be controlled with right stick, that would simulate touch
 *  when R is press?"): a point on the DS screen that the right stick moves, and the touch that R makes there. Plain Java,
 *  no Android, timed in milliseconds so a display's rate doesn't matter: tested on the PC's JVM (tests/altmode,
 *  SisterCursorTest). MainActivity feeds it each frame and gives its touch to the core; ScreenView draws it.
 *
 *  What the game does with a touch there (research/alt-modes.md): Stella's blade follows it and cuts only while it moves;
 *  Loretta's ice comes beside her, towards it, for as long as it is held. R does nothing of its own in that mode.
 *  - R held: the touch is where the cursor is, and goes with it.
 *  - Stella, R pressed with the stick still: one short stroke across the cursor, so a tap cuts. It is played to its end
 *    even if R is let go sooner, each the other way from the last. The stick moving takes over from it.
 *  - Loretta: a tap holds the touch HOLD ms at least, long enough for her ice.
 *  - Two touches are UP ms apart at least, so the game sees the second as a new one. */
final class SisterCursor {
    static final int STELLA = 2, LORETTA = 3;
    static final float W = 256, H = 192;
    /** Full tilt, in DS pixels a second: the screen's width in a little over half a second. */
    static final float SPEED = 460;
    static final float DEAD = 0.18f, CURVE = 1.7f;
    static final int STROKE = 110;          // ms
    static final float REACH = 15;          // a stroke goes this far either side of the cursor
    static final int HOLD = 110, TAP = 34, UP = 50, SHOW = 4000, FADE = 500;
    static final int MAX_DT = 50;

    float x = W / 2, y = H / 2;
    /** The touch now. */
    boolean down;
    int tx, ty;
    /** The character the cursor is drawn for. */
    int lead;

    private long last = -1, used = Long.MIN_VALUE / 2, pressAt, upAt = Long.MIN_VALUE / 2;
    private boolean on, was, owed, stroking;
    private int dir = 1;

    /** One frame. on: the Sisters in play, the menu shut, no finger on the screen; sx, sy: the stick, -1 to 1; r: R held. */
    void step(long now, boolean on, int lead, float sx, float sy, boolean r) {
        long dt = last < 0 ? 0 : Math.max(0, Math.min(MAX_DT, now - last));
        last = now;
        if (!on) { off(now, r); return; }
        this.on = true;
        this.lead = lead;
        float m = (float) Math.sqrt(sx * sx + sy * sy);
        boolean moved = m > DEAD;
        if (moved) {
            float v = (float) Math.pow(Math.min(1, (m - DEAD) / (1 - DEAD)), CURVE) * SPEED * dt / 1000f;
            x = clamp(x + sx / m * v, W);
            y = clamp(y + sy / m * v, H);
            used = now;
        }
        if (r) used = now;
        if (r && !was) owed = true;          // a press waits for the gap after the last touch
        was = r;
        if (owed && !down && now - upAt >= UP) {
            owed = false;
            down = true;
            pressAt = now;
            stroking = lead != LORETTA && !moved;
            if (stroking) dir = -dir;
        }
        if (down) {
            long held = now - pressAt;
            if (stroking && moved && r) stroking = false;   // the stick leads the blade itself
            if (!r && held >= (lead == LORETTA ? HOLD : stroking ? STROKE : TAP)) { down = stroking = false; upAt = now; }
            float off = stroking ? dir * REACH * (2f * Math.min(1f, held / (float) STROKE) - 1f) : 0;
            // a stroke at the screen's side keeps its length: it is moved in, not cut short
            float cx = stroking ? Math.max(REACH, Math.min(W - 1 - REACH, x)) : x;
            tx = Math.round(clamp(cx + off, W));
            ty = Math.round(clamp(y, H));
        }
    }

    /** Not the Sisters in play: no touch, nothing drawn; the cursor stays where it was. */
    private void off(long now, boolean r) {
        if (down) upAt = now;
        down = stroking = owed = false;
        was = r;                             // R held as play comes back isn't a press
        on = false;
    }

    private static float clamp(float v, float size) { return Math.max(0, Math.min(size - 1, v)); }

    /** How strongly to draw it: 1 while in use, fading once left alone SHOW ms, 0 not drawn. */
    float alpha(long now) {
        if (!on) return 0;
        long t = now - used;
        if (t < SHOW) return 1;
        return t >= SHOW + FADE ? 0 : 1 - (t - SHOW) / (float) FADE;
    }

    /** The right stick's two axes of a pad, from each candidate's least value (NaN: the pad hasn't it): Z and RZ where they
     *  go below zero (most pads), else RX and RY; null: no right stick. The same numbers as MotionEvent's. */
    static final int AXIS_Z = 11, AXIS_RX = 12, AXIS_RY = 13, AXIS_RZ = 14;
    static int[] stick(float minZ, float minRz, float minRx, float minRy) {
        if (minZ < -0.5f && minRz < -0.5f) return new int[] { AXIS_Z, AXIS_RZ };
        if (minRx < -0.5f && minRy < -0.5f) return new int[] { AXIS_RX, AXIS_RY };
        return null;
    }
}
