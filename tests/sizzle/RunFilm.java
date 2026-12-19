package com.jack.pordual;

import java.io.File;
import java.io.PrintWriter;
import java.nio.file.Files;
import java.util.Arrays;
import java.util.List;

/** The 0.59 GIFs' RUN page (tests/sizzle, runfilm.py): the app's own RunWatch over a take's RAM, film frame by film
 *  frame, as MainActivity runs it on the game's frames. KEPT is a file of what the app had kept before the clip
 *  (RunWatch.save's lines: the best run, and the run so far), given to restore(). Each schedule line is
 *  "FILM_FRAME DUMP": DUMP a slice of RAM from 0x020F0000 (game.py's d%04d.bin) read at that frame, or "-". RunWatch
 *  reads every READ_EVERY frames, so a dump is given that many times over. No DEV option as far as it is told.
 *  Usage: RunFilm RAW_DIR SCHEDULE KEPT OUT.json   (OUT: a JSON list, what Native.run() gives at each film frame) */
public class RunFilm {
    public static void main(String[] a) throws Exception {
        File raw = new File(a[0]);
        List<String> sched = Files.readAllLines(new File(a[1]).toPath());
        final byte[] mem = new byte[0x400000];
        RunWatch.Ram ram = new RunWatch.Ram() {
            public byte[] read(int addr, int len) {
                int o = addr - 0x02000000;
                return o < 0 || o + len > mem.length ? null : Arrays.copyOfRange(mem, o, o + len);
            }
        };
        RunWatch w = new RunWatch();
        w.restore(new String(Files.readAllBytes(new File(a[2]).toPath()), "UTF-8"));
        w.begin(0);
        PrintWriter out = new PrintWriter(a[3], "UTF-8");
        out.print("[");
        int i = 0, changes = 0;
        String json = "null";
        for (String line : sched) {
            String[] s = line.trim().split(" ");
            if (s.length < 2) continue;
            if (!s[1].equals("-")) {
                byte[] d = Files.readAllBytes(new File(raw, s[1]).toPath());
                Arrays.fill(mem, (byte) 0);
                System.arraycopy(d, 0, mem, 0xF0000, Math.min(d.length, mem.length - 0xF0000));
                for (int k = 0; k < RunWatch.READ_EVERY; k++) if (w.frame(ram, false)) changes++;
                json = w.json();
            }
            out.print((i++ > 0 ? ",\n" : "\n") + json);
        }
        out.println("\n]");
        out.close();
        System.out.println("RunFilm: " + i + " frames, " + changes + " splits or clears; kept now:");
        System.out.print(w.save());
    }
}
