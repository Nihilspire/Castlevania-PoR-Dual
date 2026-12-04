package com.jack.pordual;

/** Portrait of Ruin (USA, ACBE) constants. Addresses: RAM-MAP.md. */
final class Ds {
    static final int UP = 1, DOWN = 2, LEFT = 4, RIGHT = 8, A = 16, B = 32, X = 64, Y = 128,
            L = 256, R = 512, START = 1024, SELECT = 2048;

    /** The releases played (0.27): "CASTLEVANIA2" + the game code, revision 0, and the SHA-1 of the whole 64 MiB
     *  file: USA (ACBE) and Europe (ACBP, research/europe-support.md; the core and the panel find which from the
     *  ROM). The same index in each. */
    static final String[] GAME_CODES = {"ACBE", "ACBP"};
    static final String[] ROM_SHA1S = {"382602e3615b2282eead584014125e71b5b0f033",
                                       "26fe05fa12019facea91556e4e6b00ba6989e15d"};
    static final String[] REGION_NAMES = {"USA", "EUROPE"};
    static final long ROM_SIZE = 64L << 20;

    /** The index of a game code in GAME_CODES, or -1. */
    static int region(String code) {
        for (int i = 0; i < GAME_CODES.length; i++) if (GAME_CODES[i].equals(code)) return i;
        return -1;
    }

    /** Each release keeps its own save states (0.27): a state is one release's memory, and the core names them after
     *  the ROM file (rom_N.dss in User/savestates), the same for both. Going from release `from` to `to` puts the
     *  slots of the one going out (1-4, quick, CONTINUE, the autosave: every rom_*) in User/savestates-<from> and
     *  brings back the other's from User/savestates-<to>. The battery save (rom.dsv) stays: Europe reads a USA file
     *  as it is. Only with no game running (the launcher's CHANGE ROM). Returns false if a file didn't move.
     *  tests/region/RegionStatesTest.java. */
    static boolean swapStates(java.io.File stateDir, String from, String to) {
        if (from.equals(to)) return true;
        java.io.File user = stateDir.getParentFile();
        java.io.File away = new java.io.File(user, "savestates-" + from), back = new java.io.File(user, "savestates-" + to);
        if (!away.isDirectory() && !away.mkdirs()) return false;
        if (!stateDir.isDirectory() && !stateDir.mkdirs()) return false;
        boolean ok = true;
        java.io.File[] out = stateDir.listFiles();
        if (out != null) for (java.io.File f : out)
            if (f.isFile() && f.getName().startsWith("rom_")) ok &= f.renameTo(new java.io.File(away, f.getName()));
        java.io.File[] in = back.listFiles();
        if (in != null) for (java.io.File f : in)
            if (f.isFile()) ok &= f.renameTo(new java.io.File(stateDir, f.getName()));
        return ok;
    }

    static final int GAME_STATE = 0x020F6284;   // u8: 2 in play, 7 pause, 8 shop, 9 quest menu, 0x12 file menus (USA)
    static final int AREA = 0x02111785;         // (USA; Europe's RAM is 0x3520 on, app/assets/link/por.js)

    /** Core config bits (SeedlessDS DsSettings.pack): sound on, no frame skip, audio latency 3,
     *  fast forward x2 when bit 29 is set, 3D threads, backup kept in states. */
    static long config(boolean ff, int threads3d) {
        long v = 0;
        v |= (3L & 3L) << 8;           // audio latency
        v |= (2L & 15L) << 12;         // fast-forward speed
        v |= ((long) threads3d & 15L) << 16;
        v |= (2L & 7L) << 32;          // autofire speed
        v |= (1L & 3L) << 37;          // mic level
        v |= (1L & 15L) << 43;         // slot 2: none
        v |= 0x80000000L;              // sound
        v |= 0x2000000L;               // battery save inside states
        if (ff) v |= 0x20000000L;
        return v;
    }
}
