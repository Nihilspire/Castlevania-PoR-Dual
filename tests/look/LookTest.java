package com.jack.pordual;
/** Look.java's sums: the shader's own bend, there and back, the corners on black, the pref's words. */
public final class LookTest {
    public static void main(String[] a) {
        float[] at = new float[2]; double worst = 0; int bad = 0;
        for (int i = 0; i <= 100; i++) for (int j = 0; j <= 100; j++) {
            float x = i / 100f, y = j / 100f; Look.seen(x, y, at);
            worst = Math.max(worst, Math.max(Math.abs(Look.fromX(at[0], at[1]) - x), Math.abs(Look.fromY(at[0], at[1]) - y)));
        }
        double u = -0.8, v = 0.6;       // BODY: b = c * (1 + vec2(.028, .045) * c.yx * c.yx)
        if (Math.abs(Look.fromX(.1f, .8f) - (u * (1 + .028 * v * v) / 2 + .5)) > 1e-6 || Math.abs(Look.fromY(.1f, .8f) - (v * (1 + .045 * u * u) / 2 + .5)) > 1e-6) bad++;
        if (Look.fromX(0, 0) >= 0 || Look.fromY(1, 1) <= 1 || Look.fromX(.5f, .5f) != .5f) bad++;
        String[] k = { "off", "lcd", "crt", "crtflat", "x", null }; int[] want = { 0, 1, 2, 3, 0, 0 };
        for (int i = 0; i < k.length; i++) if (Look.of(k[i]) != want[i]) bad++;
        System.out.println((bad == 0 && worst < 1e-5 ? "PASS" : "FAIL") + " Look: there and back within " + worst + ", " + bad + " wrong");
        if (bad > 0 || worst >= 1e-5) System.exit(1);
    }
}
