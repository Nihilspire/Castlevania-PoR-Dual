package com.jack.pordual;

/** JNI over SeedlessDS-Core (native/porjni.c). run() blocks on the emulation thread until quit(). */
final class Native {
    static { System.loadLibrary("pordual"); }

    static native boolean init(String root, int apiLevel);
    static native boolean run(String romPath, int stateSlot, long config);
    static native void quit();
    static native void pause(boolean paused);
    static native void applyConfig(long bits);
    static native void volume(int level);
    /** keys: bit 0 up, 1 down, 2 left, 3 right, 4 A, 5 B, 6 X, 7 Y, 8 L, 9 R, 10 start, 11 select. */
    static native void input(int keys, boolean touch, int x, int y);
    /** extra pixels each side of the play screen (0 = off); screen 1 = the DS lower screen. */
    static native void wide(int extra, int screen);
    /** Border style beside one-screen rooms and full-screen pages (core styles: 1 stone, 3 gilded, 4 room mirrored). */
    static native void border(int style);
    /** game: play screen (up to (256+2*64)*192), other: DS upper screen 256*192, info[0] = game width. */
    static native int frame(int[] game, int[] other, int[] info);
    static native byte[] ram(int addr, int len);
    /** REWIND (0.24, core/rewind.c): on, a state every `every` frames, the history's budget in MB; held; its numbers
     *  into out (12): states held, KB, a state's bytes, the last take's us, the mean us, the mean step's bytes, the
     *  budget, on, the last step (1 back, 0 at the oldest, -1 nothing kept), rewinding, steps, takes. The core acts
     *  on them at its next frame boundary. */
    static native void rewind(boolean on, int every, int mb);
    static native void rewindHold(boolean held);
    static native void rewindInfo(int[] out);
    /** RetroAchievements, softcore only (0.28, native/ra.c; Ra.java drives it). raInit: the client (no network
     *  until a login); text in and out as UTF-8 bytes. raLogin: a password (token false) only passes through to
     *  rc_client; keep the token raUser gives back. raLoad hashes the ROM: call it off the UI thread. raNext: the
     *  next request { id, url, post or null, content type or null }, or null after waitMs; raReply answers it
     *  (status -2: nothing came back). raPoll: "type\x1fid\x1fpoints\x1ftitle\x1fdescription\x1fframe" or null.
     *  raUser "user\x1ftoken\x1fpoints"; raGame "id\x1ftitle\x1funlocked\x1ftotal\x1fhash" (empty if none). */
    static native boolean raInit();
    static native void raLogin(byte[] user, byte[] secret, boolean token);
    static native void raLogout();
    static native void raLoad(String romPath);
    static native void raUnload();
    static native void raReset();
    static native void raIdle();
    static native String[] raNext(int waitMs);
    static native void raReply(int id, int status, byte[] body);
    static native byte[] raPoll();
    static native byte[] raUser();
    static native byte[] raGame();
    /** 0.29, the ACHIEVEMENTS page: the set's whole list (native/ra.h por_ra_list), empty if no set is loaded. */
    static native byte[] raList();
    static native String raUserAgent();
    static native void stateSave(int slot);
    static native void stateLoad(int slot);
    static native boolean stateBusy();
    static native boolean stateShot(int slot, int[] out);

    /** 0.66, the graphics modes and SCREEN LOOK (native/gfxjni.c; Gfx.java's thread but the first, which any thread may
     *  call). gfxCapture: the core hands over each frame's layers. gfxInit, then gfxModes before the first mode: null, or
     *  why it can't. gfxDraw: modes bit 0 sharp, 1 smooth, 2 light; the look over it (Look, 0 none); the picture's width
     *  in DS pixels, the surface's size, seconds since the last, `again` even if it's the frame drawn last; 0 nothing
     *  new, 1 or 2 drawn, -1 it can't draw this one. gfxLook: a look over pw x 192 finished pixels. */
    static native void gfxCapture(boolean on);
    static native String gfxInit();
    static native String gfxModes();
    static native int gfxDraw(int modes, int look, int pw, int w, int h, float dt, boolean again);
    static native boolean gfxLook(int look, int[] px, int pw, boolean smooth, int w, int h);
    static native void gfxGone();
}
