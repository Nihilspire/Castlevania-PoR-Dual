package com.jack.pordual;

/** The game's status page beside its map (0.61; the user: "Here is how the official DOMINUS layouts. You can see MAP is
 *  upper right and half the size of the gap to the right of the GAME window. In our DOMINUS, Move link panel to bottom
 *  right. If LINK is switched off, replace that with the other menu that shows in select.").
 *
 *  SELECT swaps the DS's upper screen between the map and a page of the pair's stats, their gear and the last enemy hit.
 *  The game draws one of the two at a time, so with both shown the app draws the status page itself (status.js, from the
 *  ROM and this memory) and keeps the game on its map: a SELECT in play is kept from the game (it has nothing left to
 *  swap), and one the game already took (a state saved on the status page, a file loaded on it) is put back by a SELECT
 *  of the app's own.
 *
 *  Plain Java, no Android: tested on the PC's JVM (tests/status, StatusPageTest). Once a frame. */
final class StatusPage {
    interface Ram { byte[] read(int addr, int len); }

    /** The game's state, its mode byte, the page the upper screen shows (0 the map, 1 the status) and the flags with which
     *  SELECT does nothing (the test at 0x02055914 in USA's arm9). Europe's are RunWatch.EU_SHIFT on. */
    static final int STATE = 0x020F6284, MODE = 0x02111F51, PAGE = 0x02111F4C, FLAGS = 0x0211174C, BUSY = 0x80103140;
    static final int PLAY = 2;
    static final int GONE = 30;              // frames out of a game before the page goes: not between two rooms
    static final int HOLD = 4, AGAIN = 60;   // the app's SELECT: frames held, and from one to the next

    /** Set as a game starts: Europe's RAM. */
    int shift;
    /** There is a page to show: in a game, and not in the other modes, where SELECT has none. */
    volatile boolean shown;
    private int out, wait, hold;

    void clear() { shown = false; out = wait = hold = 0; }

    /** In a game: play, the pause menu, a shop, and what comes between (TargetWatch's states). */
    static boolean inGame(int state) { return state == 2 || state == 7 || state == 8 || state == 9; }

    /** One frame with the page wanted (DOMINUS, the LINK panel off, no menu of the app's up): the keys the game gets. */
    int frame(Ram ram, int keys) {
        byte[] s = ram.read(STATE + shift, 1), f = ram.read(FLAGS + shift, 4), m = ram.read(PAGE + shift, MODE + 1 - PAGE);
        if (s == null || s.length < 1 || f == null || f.length < 4 || m == null || m.length < MODE + 1 - PAGE) { clear(); return keys; }
        int state = s[0] & 0xFF, mode = m[MODE - PAGE] & 0xFF;
        if (inGame(state)) { shown = mode == 0; out = 0; }
        else if (shown && ++out > GONE) clear();
        if (!shown || state != PLAY) { wait = hold = 0; return keys; }
        keys &= ~Ds.SELECT;
        int flags = f[0] & 0xFF | (f[1] & 0xFF) << 8 | (f[2] & 0xFF) << 16 | (f[3] & 0xFF) << 24;
        if (hold > 0) { hold--; return keys | Ds.SELECT; }
        if (wait > 0) wait--;
        else if (m[0] == 1 && (flags & BUSY) == 0) { hold = HOLD - 1; wait = AGAIN; return keys | Ds.SELECT; }
        return keys;
    }
}
