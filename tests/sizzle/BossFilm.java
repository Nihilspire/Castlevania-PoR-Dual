package com.jack.pordual;

import java.io.File;
import java.io.PrintWriter;
import java.nio.file.Files;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;

/** The 0.39 boss GIF (tests/sizzle, bossfilm.py): the app's own BossWatch and BossBars over a take's RAM, film frame
 *  by film frame, as MainActivity.bossFrame and ScreenView.drawBosses use them. Each schedule line is
 *  "FILM_FRAME BOSS_HELP DUMP": DUMP a slice of RAM from 0x020F0000 (game.py's d%04d.bin) read at that frame while the
 *  game runs, or "-". BOSS HELP OFF (2) clears all, as bossReset; otherwise the reader reads, its JSON is what the
 *  panel's Native.boss() gets under HP BAR AND HINTS, and the bars are set to its bosses. The bars tick every frame.
 *  Usage: BossFilm RAW_DIR SCHEDULE OUT.json   (OUT: a JSON list, a frame each:
 *  {"p": the reader's JSON, "b": [[name, label, HP share, pale share, alpha], ...]}, every bar in its row) */
public class BossFilm {
    public static void main(String[] a) throws Exception {
        File raw = new File(a[0]);
        List<String> sched = Files.readAllLines(new File(a[1]).toPath());
        final byte[] mem = new byte[0x400000];
        BossWatch.Ram ram = new BossWatch.Ram() {
            public byte[] read(int addr, int len) {
                int o = addr - 0x02000000;
                return o < 0 || o + len > mem.length ? null : Arrays.copyOfRange(mem, o, o + len);
            }
        };
        BossWatch w = null;
        BossBars bars = new BossBars();
        String json = "[]";
        PrintWriter out = new PrintWriter(a[2], "UTF-8");
        out.print("[");
        int i = 0, reads = 0;
        for (String line : sched) {
            String[] s = line.trim().split(" ");
            if (s.length < 3) continue;
            int f = Integer.parseInt(s[0]), help = Integer.parseInt(s[1]);
            long now = Math.round(f * 1000.0 / 30);
            if (!s[2].equals("-")) {
                if (help == 2) {
                    if (w != null) { w = null; json = "[]"; bars.set(null, null, null, null, now); }
                } else {
                    byte[] d = Files.readAllBytes(new File(raw, s[2]).toPath());
                    Arrays.fill(mem, (byte) 0);
                    System.arraycopy(d, 0, mem, 0xF0000, Math.min(d.length, mem.length - 0xF0000));
                    if (w == null) w = new BossWatch(0);
                    if (w.frame(ram)) json = w.json();
                    bars.set(w.keys, w.hp, w.max, w.names(), now);
                    reads++;
                }
            }
            bars.tick(now);
            out.print(i++ > 0 ? ",\n" : "\n");
            out.print("{\"p\":" + json + ",\"b\":[");
            int k = 0;
            for (BossBars.Bar b : bars.bars)
                out.printf(Locale.ROOT, "%s[\"%s\",\"%s\",%.4f,%.4f,%.4f]", k++ > 0 ? "," : "", b.name.replace("\"", "\\\""),
                           b.label(), b.hpShare(now), b.trailShare(now), b.alpha(now));
            out.print("]}");
        }
        out.println("\n]");
        out.close();
        System.out.println("BossFilm: " + i + " frames, " + reads + " readings");
    }
}
