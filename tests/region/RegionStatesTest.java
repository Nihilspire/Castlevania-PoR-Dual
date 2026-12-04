package com.jack.pordual;

import java.io.File;
import java.io.FileOutputStream;
import java.nio.file.Files;
import java.util.Arrays;
import java.util.TreeMap;

/** 0.27: Ds.region and Ds.swapStates on the plain JVM (region.sh). Each release keeps its own save states:
 *  switching release moves the going-out release's rom_* files aside and brings the other's back; the battery
 *  save and anything not a state stays; switching back restores exactly what was there; a first switch to a
 *  release never seen brings nothing. */
public class RegionStatesTest {
    static int fails = 0;

    static void need(boolean c, String what) {
        if (!c) { System.out.println("FAIL: " + what); fails++; }
    }

    static void put(File f, String body) throws Exception {
        f.getParentFile().mkdirs();
        try (FileOutputStream o = new FileOutputStream(f)) { o.write(body.getBytes("UTF-8")); }
    }

    /** name -> contents of every file in a folder (none: empty). */
    static TreeMap<String, String> list(File d) throws Exception {
        TreeMap<String, String> m = new TreeMap<>();
        File[] fs = d.listFiles();
        if (fs != null) for (File f : fs) if (f.isFile()) m.put(f.getName(), new String(Files.readAllBytes(f.toPath()), "UTF-8"));
        return m;
    }

    public static void main(String[] a) throws Exception {
        need(Ds.region("ACBE") == 0 && Ds.region("ACBP") == 1, "region codes");
        need(Ds.region("ACBJ") == -1 && Ds.region("") == -1, "other codes refused");
        need(Ds.GAME_CODES.length == Ds.ROM_SHA1S.length && Ds.GAME_CODES.length == Ds.REGION_NAMES.length, "tables line up");
        for (String s : Ds.ROM_SHA1S) need(s.matches("[0-9a-f]{40}"), "a SHA-1: " + s);

        File root = Files.createTempDirectory("porstates").toFile();
        File user = new File(root, "User"), states = new File(user, "savestates"), backup = new File(user, "backup");
        // USA in play: slots 1, 3, quick (7), CONTINUE (8), autosave (9), the core's temp, the battery save
        String[] usa = {"rom_1.dss", "rom_3.dss", "rom_7.dss", "rom_8.dss", "rom_9.dss"};
        for (String n : usa) put(new File(states, n), "usa " + n);
        put(new File(states, "_savestate_temp.dss"), "temp");
        put(new File(backup, "rom.dsv"), "battery");
        TreeMap<String, String> usaBefore = list(states);

        // USA -> Europe, a first time: the USA states go aside, none come back, the rest stays
        need(Ds.swapStates(states, "ACBE", "ACBP"), "the first switch moved every file");
        TreeMap<String, String> now = list(states);
        need(now.keySet().equals(new java.util.TreeSet<>(Arrays.asList("_savestate_temp.dss"))), "Europe starts with no states: " + now.keySet());
        need(list(new File(user, "savestates-ACBE")).size() == usa.length, "the USA states aside: " + list(new File(user, "savestates-ACBE")).keySet());
        need(list(backup).equals(new TreeMap<String, String>() {{ put("rom.dsv", "battery"); }}), "the battery save untouched");

        // Europe plays: slot 2 and the autosave
        put(new File(states, "rom_2.dss"), "eu rom_2.dss");
        put(new File(states, "rom_9.dss"), "eu rom_9.dss");
        TreeMap<String, String> euBefore = list(states);

        // Europe -> USA: USA's back exactly, Europe's aside
        need(Ds.swapStates(states, "ACBP", "ACBE"), "the switch back moved every file");
        need(list(states).equals(usaBefore), "USA's states back as they were: " + list(states));
        need(list(new File(user, "savestates-ACBE")).isEmpty(), "nothing left aside for USA");
        need(list(new File(user, "savestates-ACBP")).size() == 2, "Europe's two aside");

        // USA -> Europe again: Europe's back exactly
        need(Ds.swapStates(states, "ACBE", "ACBP"), "the third switch moved every file");
        need(list(states).equals(euBefore), "Europe's states back as they were: " + list(states));

        // the same release again (a new dump of it): nothing moves
        need(Ds.swapStates(states, "ACBP", "ACBP"), "the same release");
        need(list(states).equals(euBefore), "the same release moves nothing");

        // no states folder yet (a first ROM ever, Europe): fine, nothing moves
        File root2 = Files.createTempDirectory("porstates").toFile();
        File states2 = new File(new File(root2, "User"), "savestates");
        need(Ds.swapStates(states2, "ACBE", "ACBP"), "a first ROM with no states folder");
        need(states2.isDirectory() && list(states2).isEmpty(), "the states folder made, empty");

        System.out.println(fails == 0 ? "PASS" : "FAILED: " + fails);
        System.exit(fails == 0 ? 0 : 1);
    }
}
