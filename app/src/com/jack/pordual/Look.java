package com.jack.pordual;

/** SCREEN LOOK (0.66), the pref `screen`: what a DS screen seems to be shown on. The same key, values and picture as our
 *  other Dual and Link apps (the playbook's Screen look). Drawn by Gfx (native/gfx/look.c) on the DS screens, by
 *  assets/link/screen.js on the Link page. This is its plain arithmetic, tested on the PC (tests/look). */
final class Look {
    static final String[] KEYS = { "off", "lcd", "crt", "crtflat" };
    static final int OFF = 0, LCD = 1, CRT = 2, CRTFLAT = 3;

    static int of(String k) { for (int i = 1; i < KEYS.length; i++) if (KEYS[i].equals(k)) return i; return OFF; }

    // CRT has curved glass: the picture's point seen at (x, y), both 0 to 1 across the picture; the shader's own sum
    static float fromX(float x, float y) { float u = x * 2 - 1, v = y * 2 - 1; return u * (1 + 0.028f * v * v) * 0.5f + 0.5f; }
    static float fromY(float x, float y) { float u = x * 2 - 1, v = y * 2 - 1; return v * (1 + 0.045f * u * u) * 0.5f + 0.5f; }
    /** The other way: where the picture's point (x, y) is seen, into at. */
    static void seen(float x, float y, float[] at) {
        float u = x * 2 - 1, v = y * 2 - 1, a = u, b = v;
        for (int i = 0; i < 8; i++) { a = u / (1 + 0.028f * b * b); b = v / (1 + 0.045f * a * a); }
        at[0] = a * 0.5f + 0.5f; at[1] = b * 0.5f + 0.5f;
    }
}
