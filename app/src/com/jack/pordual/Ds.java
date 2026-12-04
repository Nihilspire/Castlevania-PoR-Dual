package com.jack.pordual;

/** Portrait of Ruin (USA, ACBE) constants. Addresses: RAM-MAP.md. */
final class Ds {
    static final int UP = 1, DOWN = 2, LEFT = 4, RIGHT = 8, A = 16, B = 32, X = 64, Y = 128,
            L = 256, R = 512, START = 1024, SELECT = 2048;

    /** "CASTLEVANIA2" + ACBE, revision 0; SHA-1 of the whole 64 MiB file. */
    static final String GAME_CODE = "ACBE";
    static final String ROM_SHA1 = "382602e3615b2282eead584014125e71b5b0f033";
    static final long ROM_SIZE = 64L << 20;

    static final int GAME_STATE = 0x020F6284;   // u8: 2 in play, 7 pause, 8 shop, 9 quest menu, 0x12 file menus
    static final int AREA = 0x02111785;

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
