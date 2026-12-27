package com.jack.pordual;

import android.animation.ValueAnimator;
import android.app.Activity;
import android.app.Presentation;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Path;
import android.hardware.display.DisplayManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.util.Base64;
import android.view.Choreographer;
import android.view.Display;
import android.view.InputDevice;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.LinearLayout;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.io.RandomAccessFile;
import java.nio.IntBuffer;
import java.security.MessageDigest;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/** Portrait of Ruin Dual: the game (the DS lower screen, where it's played) on this display, the DS upper screen
 *  (map and status) with the Link page sliding over it on the second display. */
public class MainActivity extends Activity {
    static final String VERSION = "0.70";
    static final int PICK_ROM = 7, PICK_SAVE = 8, MAKE_SAVE = 9;   // 0.37: SAVE FILE's IMPORT and EXPORT
    static final int SLOT_AUTO = 8, SLOT_QUICK = 7;   // core state slots; the player's are 1-4
    /** SCREENS (0.6): ORIGINAL as on the DS (the map on the top display, the game on the
     *  lower one, 4:3), SWAPPED (the game on top, 4:3), WIDE (the game on top at 16:9, docs/widescreen.md; since
     *  0.36 at its display's shape, wideFit: 16:9 on the Duo, 3:2 on a 960 x 640 screen).
     *  Portrait of Ruin is played on the DS's lower screen.
     *  DOMINUS (0.9 as SINGLE SCREEN, renamed for the Dominus Collection, whose layout it follows):
     *  everything on the main display, the game on the left at 4:3, the DS's other screen (the map) at the top right
     *  and the Link panel, always open, at the bottom right (0.61, as the official collection has its three; the panel
     *  was above the map till then; L2 does nothing); with the panel off the game's status page there, the one SELECT
     *  swaps the map for (StatusPage). A second display stays black.
     *  R2 swaps the DS screens (0.10): ORIGINAL and SWAPPED into each other; in WIDE and DOMINUS
     *  the `swap` pref (WIDE: the game on the lower display, at its shape since 0.36, the map on top; DOMINUS: the map large
     *  on the left, the game in its place). Picking a mode in SETTINGS clears `swap`.
     *  WIDE SINGLE SCREEN (0.11): one display, the game widened to fill it (wideFit); L2 or the pull tab
     *  slides in the Link panel alone, DOMINUS's column wide and the display's height (0.12: in 0.11 it had
     *  the map under it, which R2 shows here); R2 swaps the game for the map, filling the display
     *  (0.12).
     *  In DOMINUS and the drawer the panel draws at 3x (Native.minScale), the size of the lower display's; since 0.40
     *  less on a display under 960 px tall (panelScale), and the drawer at least 256 of its columns wide; since 0.50
     *  4x on one 1280 px tall or more.
     *  With no mode picked, WIDE SINGLE SCREEN when there is one display (0.40, screenMode; Order of Ecclesia Dual 0.9's). */
    static final int SCREEN_ORIGINAL = 0, SCREEN_SWAPPED = 1, SCREEN_WIDE = 2, SCREEN_DOMINUS = 3, SCREEN_WIDE_SINGLE = 4;
    /** WIDE's width (0.36): 3:2 screens are filled as well as 16:9 ones, the shape taken from the display the game
     *  is on (as Secret of Mana Dual 0.39 does): the DS pixels each side (the core's
     *  `extra`) that give the picture the shape of the view it's drawn in, at most 43 (16:9, 342 x 192, which 0.6-0.35
     *  always used) and 0 on a view 4:3 or narrower. The Duo's top display gives 43; its lower one (1280 x 960, WIDE with
     *  R2's swap) 0; the Konkr's 960 x 640 16 (288 x 192, 3:2, 0.2-0.5's default). The core takes any width to 64,
     *  but only the widths in WIDE_FITS are used, each checked over every room (tests/roomscan, SCAN_WIDE): the widest
     *  that fits the view, so a shape between two gets the narrower with thin bars, never a width not checked. A fit
     *  may be up to 2 DS pixels a side wider than the view (thin bars above and below instead): a screen a hair
     *  short of 16:9 or 3:2 (1919 x 1080, 1490 x 1000) keeps that shape rather than dropping to the next. */
    static final int WIDE_MAX = 43;
    static final int[] WIDE_FITS = { 43, 32, 26, 16, 0 };   // 16:9, 5:3, 16:10, 3:2, 4:3
    static int wideFit(float w, float h) {
        if (w <= 0 || h <= 0) return WIDE_MAX;
        float e = (192f * w / h - 256f) / 2f;   // the DS pixels a side that would fill the view exactly
        for (int f : WIDE_FITS) if (f <= e + 2f) return f;
        return 0;
    }
    /** The fit for the game's view as laid out, or before that the display's own shape (landscape). */
    int wideFitNow() {
        if (game != null && game.getWidth() > 0 && game.getHeight() > 0) return wideFit(game.getWidth(), game.getHeight());
        android.graphics.Point p = new android.graphics.Point();
        getWindowManager().getDefaultDisplay().getRealSize(p);
        return wideFit(Math.max(p.x, p.y), Math.min(p.x, p.y));
    }
    /** The width WIDE gives the game now: the fit in WIDE and WIDE SINGLE SCREEN, 0 (4:3) in the others. */
    int wideWanted() { return wideRender() ? wideFitNow() : 0; }
    int wideNow = -1;                   // the width last given to the core
    void applyWide() {
        wideNow = wideWanted();
        Native.wide(wideNow, 1);
    }
    /** The game's view changed size: fit WIDE to it again, and the SETTINGS page's SCREENS row with it. */
    void gameSized() {
        if (prefs == null || wideWanted() == wideNow) return;
        applyWide();
        if (menuOpen) evalMenu("window.refresh&&refresh()");
    }
    /** The usual shape nearest a width's picture (256 + 2 * extra by 192), for SETTINGS' SCREENS row. */
    static String wideShape(int extra) {
        float r = (256f + 2 * extra) / 192f;
        String[] n = { "16:9", "16:10", "5:3", "3:2", "4:3" };
        float[] v = { 16f / 9, 1.6f, 5f / 3, 1.5f, 4f / 3 };
        int best = 0;
        for (int i = 1; i < v.length; i++) if (Math.abs(v[i] - r) < Math.abs(v[best] - r)) best = i;
        return n[best];
    }

    /** The mode picked in SETTINGS, else the default: WIDE with a second display (the Duo), WIDE SINGLE SCREEN on
     *  one (0.40, from Order of Ecclesia Dual 0.9: on a single display, the Konkr's, WIDE left the menu on two thirds
     *  of the screen and the lower screen's third black). With no mode picked it follows the
     *  displays as they come and go. */
    int screenMode() {
        if (prefs.contains("screenMode")) return Math.max(0, Math.min(4, prefs.getInt("screenMode", SCREEN_WIDE)));
        // from 0.3-0.5: WIDESCREEN OFF kept the game on top at 4:3
        if (prefs.contains("wideMode") && prefs.getInt("wideMode", 1) == 0) return SCREEN_SWAPPED;
        return secondDisplay() != null ? SCREEN_WIDE : SCREEN_WIDE_SINGLE;
    }

    /** A display other than this window's that the app can show its lower pane on, or null. */
    Display secondDisplay() {
        DisplayManager dm = displays != null ? displays : (DisplayManager) getSystemService(Context.DISPLAY_SERVICE);
        if (dm == null) return null;
        int mine = getWindowManager().getDefaultDisplay().getDisplayId();
        for (Display d : dm.getDisplays(DisplayManager.DISPLAY_CATEGORY_PRESENTATION))
            if (d.getDisplayId() != mine) return d;
        return null;
    }

    /** R2's swap in WIDE, DOMINUS and WIDE SINGLE SCREEN (ORIGINAL and SWAPPED are each other's swap). */
    boolean swapped() {
        int m = screenMode();
        return (m == SCREEN_WIDE || m == SCREEN_DOMINUS || m == SCREEN_WIDE_SINGLE) && prefs.getBoolean("swap", false);
    }

    /** The game on the lower display, when there is a second display to put it on: ORIGINAL, WIDE swapped. */
    boolean gameBelow() {
        int m = screenMode();
        return presentation != null && (m == SCREEN_ORIGINAL || (m == SCREEN_WIDE && swapped()));
    }

    boolean dominus() { return screenMode() == SCREEN_DOMINUS; }
    boolean wideSingle() { return screenMode() == SCREEN_WIDE_SINGLE; }
    /** All on the main display (DOMINUS, WIDE SINGLE SCREEN): lowPane stays empty. */
    boolean oneDisplay() { return dominus() || wideSingle(); }
    boolean wideRender() { int m = screenMode(); return m == SCREEN_WIDE || m == SCREEN_WIDE_SINGLE; }

    /** SETTINGS > LINK PANEL > LINK PANEL (0.60, ON by default): for play without the panel, which leaves the drawer free
     *  for the DS's other screen. Off: WIDE SINGLE SCREEN's drawer holds the DS screen that
     *  isn't filling the display (sideScreen), DOMINUS has the game's status page in the panel's place (0.61, statusOn),
     *  and the layouts that show both DS screens anyway have no drawer and no tab. The page is asked for nothing and told
     *  nothing meanwhile (LinkBridge), but for the status page, which it draws. */
    boolean linkOn() { return prefs.getBoolean("linkOn", true); }
    /** The game's status page beside its map (0.61, StatusPage): DOMINUS with the LINK panel off. */
    final StatusPage status = new StatusPage();
    boolean statusMode() { return dominus() && !linkOn(); }
    /** It's up: there is one to show (a game, not in the other modes). The panel's page draws it in the panel's place. */
    boolean statusOn() { return statusMode() && running && status.shown; }

    /** The DS screen in WIDE SINGLE SCREEN's drawer with the LINK panel off: the map, or with R2's swap the game; else null. */
    ScreenView sideScreen() { return !wideSingle() || linkOn() ? null : swapped() ? game : map; }
    /** Nothing slides in: DOMINUS, where all is always shown, and with the LINK panel off every layout but WIDE SINGLE SCREEN. */
    boolean noDrawer() { return dominus() || !linkOn() && !wideSingle(); }
    /** The gilt edge round the DS screen in the drawer, in px (the Duo 4, the Konkr 3, the Pocket S 5). */
    int sideFrame() { return panelScale() + 1; }
    /** Where that drawer is on a w x h display: a 4:3 picture pw wide (as wide as the panel: the DS screen at 3x on the
     *  Duo, 2x on the Konkr, 4x on the Pocket S) in an edge f px wide, at the right, halfway down; t: 0 shut to 1 open. */
    static int[] sideRect(int w, int h, int pw, int f, float t) {
        pw = Math.min(pw, Math.min(w - 2 * f, (h - 2 * f) * 4 / 3));
        int bw = pw + 2 * f, bh = pw * 3 / 4 + 2 * f, x = (int) (w - bw * t), y = (h - bh) / 2;
        return new int[] { x, y, x + bw, y + bh };
    }

    /** R2: the DS screens trade places (in WIDE SINGLE SCREEN the map takes the game's place). */
    void swapScreens() {
        int m = screenMode();
        if (m == SCREEN_ORIGINAL || m == SCREEN_SWAPPED)
            prefs.edit().putInt("screenMode", m == SCREEN_ORIGINAL ? SCREEN_SWAPPED : SCREEN_ORIGINAL).apply();
        else
            prefs.edit().putBoolean("swap", !prefs.getBoolean("swap", false)).apply();
        arrangeViews();
    }

    /** The Link panel's pixel scale on one display (DOMINUS, the WIDE SINGLE SCREEN drawer): the page is made for
     *  320 rows, the Duo's lower display at 3x, so the display's height / 320, at most 4 (the Duo's 1080: 3, as
     *  0.11-0.39 always used; the Konkr's 640: 2; a 1440p screen such as the Pocket S's: 4). 0.40, from Order of
     *  Ecclesia Dual 0.9: at 3x the Konkr's drawer was 128 columns wide, so on its small screen the panel's text was
     *  cramped and cut off. 0.50, one step more, to 4x:
     *  0.40-0.49 stopped at 3, 1 dp a page pixel on the Pocket S's density 3.0 against 1.30-1.33 on the Duo
     *  and the Konkr, so its tab bands were 42 dp and its quest rows 11 (docs/touch-targets.md). At 4 its drawer is the
     *  Duo's page, 256 x 360, in the same 1024 px. */
    int panelScale() {
        int h = topPane != null ? topPane.getHeight() : 0;
        if (h <= 0) {
            android.graphics.Point p = new android.graphics.Point();
            getWindowManager().getDefaultDisplay().getRealSize(p);
            h = Math.min(p.x, p.y);
        }
        return Math.max(1, Math.min(4, h / 320));
    }
    /** The drawer's width is at least this many of the panel's columns (the Duo's drawer: 768 px at 3x). */
    static final int PANEL_COLS = 256;

    /** THE END's small box (0.44, the Dual Playbook's "Single screen: the end card shrinks after it's signed", as
     *  Wario Land 2 Dual's PanelGeom.compactW/H): 4:3, 30% of the display's height and at most a third of its
     *  width; {width, height}. The Duo's 1920 x 1080: 432 x 324; the Konkr's 960 x 640: 256 x 192. */
    static int[] compactSize(int w, int h) {
        int ch = Math.max(1, Math.min(Math.round(h * 0.3f), Math.round(w / 3f * 3f / 4f)));
        return new int[] { Math.round(ch * 4f / 3f), ch };
    }
    /** THE END's card is the small box (setPanelCompact); only in WIDE SINGLE SCREEN with the drawer open. */
    boolean panelCompact;

    /** The page's SAVE asks for the small box, its tap for the whole drawer again (LinkBridge.panelCompact). */
    void setPanelCompact(boolean on) {
        if (on && !(linkOn() && wideSingle() && panelOpen)) on = false;
        if (panelCompact == on && !panelFull) return;
        panelCompact = on;
        panelFull = false;   // 0.57: SAVE on the pad goes straight to the box
        sizePanel();
    }
    /** The drawer shut, or gone with a mode change, while the box was up: the page shuts the card (onPanelShut). */
    void dropCompact() {
        if (!panelCompact) return;
        panelCompact = false;
        evalLink("window.onPanelShut&&onPanelShut()");
    }

    /** THE END's signing pad is up (0.57: the whole display to sign on, not only the panel's part
     *  of it): the panel covers the display it's on, over the map or the game, in every SCREENS mode. */
    boolean panelFull;

    /** The page's pad opens and folds (LinkBridge.panelFull). */
    void setPanelFull(boolean on) {
        if (on && (menuOpen || !linkOn() || !(dominus() || panelOpen))) on = false;
        if (panelFull == on) return;
        panelFull = on;
        if (on) panelCompact = false;
        sizePanel();
    }
    /** The pad folded by a key or by the pause menu: the page goes back to the card, its ink kept (onPadShut). */
    void dropFull() {
        if (!panelFull) return;
        panelFull = false;
        sizePanel();
        evalLink("window.onPadShut&&onPadShut()");
    }
    /** The panel laid out again. Beside the game on one display (lowPane a third of it) the pad needs the game's part
     *  of the row too: topPane steps aside for it. Its views keep their sizes meanwhile (gone, they aren't laid out). */
    void sizePanel() {
        if (topPane == null) return;
        topPane.setVisibility(panelFull && presentation == null && !oneDisplay() ? View.GONE : View.VISIBLE);
        infoPane().requestLayout();
    }
    /** BACK and PAUSE MENU: the signing pad folds first (0.57), then the panel shuts, then the menu opens. */
    void stepBack() { if (panelFull) dropFull(); else if (panelOpen) setPanel(false); else openMenu(); }

    /** DOMINUS on a w x h window: { game, panel, map } as left, top, right, bottom (0.61: laid out as the official
     *  Dominus Collection does it, the map at the top right in one half of the column beside the game, and the Link
     *  panel in the other half, at the bottom right). The game gets 60% of the width at most (4:3, as tall as
     *  fits: 1152 x 864 of the Duo's 1920 x 1080, 4.5x; 0.9-0.10 gave it two thirds, 5x, and the panel a column too narrow
     *  to read at 3x), the column on its right the rest: the map in its upper half (720 x 540 there), the panel in the
     *  lower (768 x 540: a 256 x 180 page at 3x; the page has a layout for one so short). Swapped, the game and the map
     *  trade rectangles. WIDE SINGLE SCREEN's drawer is this column, or PANEL_COLS of the panel's columns if wider (0.40). */
    static int[][] dominusRects(int w, int h) {
        int gw = Math.min(h * 4 / 3, w * 3 / 5);
        return new int[][] { { 0, 0, gw, h }, { gw, h / 2, w, h }, { gw, 0, w, h / 2 } };
    }

    /** DOMINUS with the LINK panel off, as the official collection has it (0.61): the game on two thirds of the width, the
     *  map and the status page a quarter of its size each beside it, the three edge to edge and centred on the display
     *  (the Duo: 1280 x 960, 5x, and 640 x 480 twice, 2.5x). No status page (the other modes, or no game): the map alone,
     *  halfway down. */
    static int[][] dominusThree(int w, int h, boolean page) {
        int bh = Math.min(h, w / 2), bw = bh * 2, x = (w - bw) / 2, y = (h - bh) / 2, gw = bh * 4 / 3, half = bh / 2;
        int my = page ? y : y + (bh - half) / 2;
        return new int[][] { { x, y, x + gw, y + bh }, { x + gw, y + half, x + bw, y + bh }, { x + gw, my, x + bw, my + half } };
    }

    /** BORDERS beside one-screen rooms and full-screen pages (0.4):
     *  the core's styles 3 gilded frame, 1 stone with a gold edge, 4 the room mirrored and dimmed. */
    static final int[] BORDER_STYLE = { 3, 1, 4 };
    int borderMode() { return Math.max(0, Math.min(BORDER_STYLE.length - 1, prefs.getInt("borderMode", 0))); }

    final Handler ui = new Handler(Looper.getMainLooper());
    SharedPreferences prefs;
    File romFile, stateDir;
    /** The game's battery save, User/backup/rom.dsv as the core names it, and the saves SAVE FILE replaced (0.37). */
    File saveDir;

    /** topPane: the main (top) display, with the menu over it; lowPane: the second (lower) display, or beside
     *  the game on one display. The game, the map and the Link panel go in them by SCREENS (arrangeViews). */
    Pane topPane, lowPane;
    ScreenView game, map;
    WebView menu, link;
    TabView tab;
    Presentation presentation;
    DisplayManager displays;

    volatile boolean running;      // the core's loop is up
    boolean started, menuOpen = true, panelOpen;
    float panelT;                  // 0 shut, 1 open
    Thread emuThread;

    int keyBits, axisBits, touchX, touchY;
    boolean touchDown;
    final int[] gameBuf = new int[(256 + 2 * 64) * 192], mapBuf = new int[256 * 192], info = new int[3];

    // ------------------------------------------------------------------ lifecycle

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        requestWindowFeature(Window.FEATURE_NO_TITLE);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON | WindowManager.LayoutParams.FLAG_FULLSCREEN);
        prefs = getSharedPreferences("pordual", MODE_PRIVATE);
        keys.load(prefs.getString("keyBinds", ""));
        keys.loadCombos(prefs.getString("comboBinds", ""));   // 0.23; before it, none: the defaults
        romFile = new File(getFilesDir(), "rom.nds");
        stateDir = new File(getFilesDir(), "User/savestates");
        saveDir = new File(getFilesDir(), "User/backup");
        installSystemFiles();
        // API level > 28 makes the core use ASharedMemory for its memory mirrors (its /dev/ashmem path is for old Android).
        Native.init(getFilesDir().getAbsolutePath(), Math.max(29, Build.VERSION.SDK_INT));
        // RetroAchievements (0.28): the client (no network); a saved token logs in if RETROACHIEVEMENTS is on
        ra = new Ra(raCore, raStore, raUi, "PoRDual/" + VERSION + " (Android " + Build.VERSION.RELEASE + ")");
        ra.images(new File(getFilesDir(), "ra-badges"), Ra.IMAGE_BASE);   // 0.29: RA's badges, fetched once a set loads
        ra.start();

        game = new ScreenView(this);
        game.touch = new ScreenView.Touch() { public void touch(boolean d, int x, int y) { touchDown = d; touchX = x; touchY = y; } };
        // 0.36: WIDE's width follows the shape of the view the game is drawn in (a layout, R2's swap, a display)
        game.addOnLayoutChangeListener(new View.OnLayoutChangeListener() {
            public void onLayoutChange(View v, int l, int t, int r, int b, int ol, int ot, int or, int ob) {
                if (r - l != or - ol || b - t != ob - ot) gameSized();
            }
        });
        map = new ScreenView(this);
        menu = web("file:///android_asset/menu/index.html", new Host(), "Host");
        link = web("file:///android_asset/link/index.html", new LinkBridge(), "Native");
        tab = new TabView(this);
        tab.setOnClickListener(new View.OnClickListener() { public void onClick(View v) { setPanel(!panelOpen); } });

        topPane = new Pane(this);
        lowPane = new Pane(this);
        topPane.addView(menu);
        for (View v : new View[] { topPane, lowPane, game, map, menu, link, tab }) v.setDefaultFocusHighlightEnabled(false);

        displays = (DisplayManager) getSystemService(Context.DISPLAY_SERVICE);
        displays.registerDisplayListener(new DisplayManager.DisplayListener() {
            public void onDisplayAdded(int id) { layoutScreens(); }
            public void onDisplayRemoved(int id) { layoutScreens(); }
            public void onDisplayChanged(int id) { lowPane.requestLayout(); topPane.requestLayout(); }
        }, ui);
        layoutScreens();
        applySettings();
        planLoad();   // PLANNER's target and its count (0.47), and the pin over the game
        runLoad();    // the other modes' runs and best times (0.56)
        Choreographer.getInstance().postFrameCallback(frameLoop);
        ui.postDelayed(raTick, 1000);
    }

    @Override protected void onResume() {
        super.onResume();
        resumed = true;
        immersive();
        if (started && !menuOpen) Native.pause(false);
    }

    @Override protected void onPause() {
        super.onPause();
        stickX = stickY = 0;   // 0.56
        resumed = false;
        comboHeld = false; comboDown.clear();   // their keys' ups may never come
        rwKey = rwCombo = false; holdRewind();
        if (running) {
            Native.stateSave(SLOT_AUTO);   // CONTINUE comes back here
            Native.pause(true);
        }
    }

    @Override protected void onDestroy() {
        if (presentation != null) presentation.dismiss();
        if (running) Native.quit();
        if (gfx != null) gfx.finish();
        super.onDestroy();
    }

    @Override public void onWindowFocusChanged(boolean f) {
        super.onWindowFocusChanged(f);
        if (f) immersive();
    }

    void immersive() {
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN
                | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN);
    }

    /** The core's BIOS replacements (BSD-2-Clause, from SeedlessDS) and game database entry, from the APK. */
    void installSystemFiles() {
        String[][] files = { { "system/nds_bios_arm9_replacement.bin", "system/nds_bios_arm9_replacement.bin" },
                             { "system/nds_bios_arm7_replacement.bin", "system/nds_bios_arm7_replacement.bin" },
                             { "system/game_database.xml", "game_database.xml" } };
        for (String[] f : files) {
            File out = new File(getFilesDir(), f[1]);
            if (out.exists() && prefs.getString("sysVersion", "").equals(VERSION)) continue;
            out.getParentFile().mkdirs();
            try (InputStream in = getAssets().open(f[0]); OutputStream o = new FileOutputStream(out)) {
                byte[] buf = new byte[65536];
                for (int n; (n = in.read(buf)) > 0; ) o.write(buf, 0, n);
            } catch (Exception e) { /* the core falls back to its own BIOS handling */ }
        }
        prefs.edit().putString("sysVersion", VERSION).apply();
    }

    // ------------------------------------------------------------------ screens

    /** With a second display, lowPane goes there; otherwise it sits beside topPane on the one display. */
    void layoutScreens() {
        Display target = secondDisplay();
        if (presentation != null && (target == null || presentation.getDisplay().getDisplayId() != target.getDisplayId())) {
            if (lowPane.getParent() != null) ((ViewGroup) lowPane.getParent()).removeView(lowPane);
            presentation.dismiss();
            presentation = null;
        }
        if (presentation != null) {          // the same second display: keep its window
            arrangeViews();
            return;
        }
        if (lowPane.getParent() != null) ((ViewGroup) lowPane.getParent()).removeView(lowPane);
        if (topPane.getParent() != null) ((ViewGroup) topPane.getParent()).removeView(topPane);
        if (target != null) {
            try {
                presentation = new LowerPresentation(this, target);
                // The lower display can be touched but never takes key focus, so the controller stays with the game.
                presentation.getWindow().addFlags(WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE);
                presentation.setContentView(lowPane);
                presentation.show();
                setContentView(topPane);
                arrangeViews();
                return;
            } catch (Exception e) {
                presentation = null;
                if (lowPane.getParent() != null) ((ViewGroup) lowPane.getParent()).removeView(lowPane);
            }
        }
        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setBackgroundColor(0xFF000000);
        row.addView(topPane, new LinearLayout.LayoutParams(0, -1, 2f));
        row.addView(lowPane, new LinearLayout.LayoutParams(0, -1, 1f));
        setContentView(row);
        arrangeViews();
    }

    /** Puts the game and the map on their displays for SCREENS. The Link panel and its tab always go with the
     *  map, so the panel never covers the game; the menu stays over the top display. DOMINUS puts all
     *  three on the top display (Pane.onLayout places them) and leaves lowPane empty: on a second display
     *  black, beside the game on one display hidden; WIDE SINGLE SCREEN the same, the panel (or with it off the
     *  other DS screen) in the drawer. */
    void arrangeViews() {
        boolean one = oneDisplay();
        boolean below = gameBelow();
        ScreenView top = below ? map : game, low = below ? game : map;
        Pane info = below || one ? topPane : lowPane;
        Pane lowHome = one ? topPane : lowPane;
        lowPane.setVisibility(one && presentation == null ? View.GONE : View.VISIBLE);
        if (!(top.getParent() == topPane && low.getParent() == lowHome && link.getParent() == info)) {
            for (View v : new View[] { game, map, link, tab })
                if (v.getParent() != null) ((ViewGroup) v.getParent()).removeView(v);
            topPane.addView(top, 0);
            int at = 1;
            if (one) topPane.addView(low, at++); else lowPane.addView(low, 0);
            if (info == lowPane) at = 1;
            info.addView(link, at);
            info.addView(tab, at + 1);
        }
        ScreenView side = sideScreen(), full = side == game ? map : game;
        if (side != null && topPane.indexOfChild(side) < topPane.indexOfChild(full)) {   // 0.60: the drawer's over the other
            topPane.removeView(side);
            topPane.addView(side, topPane.indexOfChild(full) + 1);
        }
        if (noDrawer() && panelOpen) { panelOpen = false; panelT = 0; if (slide != null) slide.cancel(); }
        if (!wideSingle()) dropCompact();   // 0.44: the small box is WIDE SINGLE SCREEN's alone
        if (panelFull && !dominus() && !panelOpen) dropFull();
        sizePanel();                        // 0.57: the pad up as a display or the mode changes
        topPane.requestLayout();
        lowPane.requestLayout();
        evalLink("window.relayout&&relayout()");   // Native.minScale and fixed() follow the mode
    }

    /** The pane the Link panel is in. */
    Pane infoPane() { return link.getParent() == topPane ? topPane : lowPane; }

    final class LowerPresentation extends Presentation {
        LowerPresentation(Context c, Display d) { super(c, d); }
        @Override public boolean dispatchKeyEvent(KeyEvent e) { return MainActivity.this.dispatchKeyEvent(e); }
        @Override public boolean dispatchGenericMotionEvent(MotionEvent e) {
            return (e.getSource() & InputDevice.SOURCE_JOYSTICK) == InputDevice.SOURCE_JOYSTICK
                    ? MainActivity.this.dispatchGenericMotionEvent(e) : super.dispatchGenericMotionEvent(e);
        }
        @Override public void onBackPressed() { MainActivity.this.dispatchKeyEvent(new KeyEvent(KeyEvent.ACTION_DOWN, KeyEvent.KEYCODE_BACK)); }
    }

    /** One display's view: a DS screen fills it; where the map is, the Link page slides in from the right over
     *  most of it with the tab on its edge; on the top display the menu covers it all. */
    final class Pane extends FrameLayout {
        Pane(Context c) { super(c); setBackgroundColor(0xFF000000); }
        int panelW() { return Math.max(1, (int) (getWidth() * 0.86f)); }
        /** DOMINUS's top display: the game, the panel and the map side by side, the panel always shown. */
        boolean split() { return this == topPane && dominus(); }
        /** WIDE SINGLE SCREEN's top display: the game fills it, DOMINUS's column slides in over it. */
        boolean drawer() { return this == topPane && wideSingle(); }
        int[] rectOf(View v, int w, int h) {
            if (v == link && panelFull) return new int[] { 0, 0, w, h };   // 0.57: the signing pad
            int[][] r = dominusRects(w, h);
            if (drawer()) {
                // the panel alone, the column's width and the display's height; the game, or with R2 the
                // map, fills the display under it
                // at least PANEL_COLS of the panel's columns (0.40: the Konkr's 960 x 640, 512 px at 2x; the Duo 768)
                if (v == link && panelCompact) {   // 0.44: THE END saved, the small box at the right edge
                    int[] s = compactSize(w, h);
                    int x = (int) (w - s[0] * panelT), y = (h - s[1]) / 2;
                    return new int[] { x, y, x + s[0], y + s[1] };
                }
                int dw = Math.min(w, Math.max(r[1][2] - r[1][0], PANEL_COLS * panelScale()));
                ScreenView side = sideScreen();
                if (side != null && v == side) return sideRect(w, h, dw, sideFrame(), panelT);   // 0.60: the LINK panel off
                int x = side != null ? w : (int) (w - dw * panelT);
                if (v == link) return new int[] { x, 0, x + dw, h };
                return new int[] { 0, 0, w, h };
            }
            boolean sw = swapped();
            if (!linkOn()) r = dominusThree(w, h, statusOn());   // 0.61
            if (v == game) return r[sw ? 2 : 0];
            if (v == link) return r[1];
            if (v == map) return r[sw ? 0 : 2];
            return new int[] { 0, 0, w, h };
        }
        @Override protected void onLayout(boolean changed, int l, int t, int r, int b) {
            int w = r - l, h = b - t;
            boolean on = linkOn();
            ScreenView side = this == topPane ? sideScreen() : null;
            for (ScreenView s : new ScreenView[] { game, map })
                if (s.getParent() == this) { s.frame = s == side ? sideFrame() : 0; s.solid = s == side; }
            if (split()) {
                for (int i = 0; i < getChildCount(); i++) {
                    View v = getChildAt(i);
                    if (v == tab) { tab.setVisibility(View.INVISIBLE); tab.layout(0, 0, 0, 0); continue; }
                    int[] q = rectOf(v, w, h);
                    v.layout(q[0], q[1], q[2], q[3]);
                    if (v == link) link.setVisibility(on || statusOn() ? View.VISIBLE : View.INVISIBLE);
                    else if (v == map || v == game) v.setVisibility(View.VISIBLE);
                }
                return;
            }
            if (drawer()) {
                int[] lq = rectOf(side != null ? side : link, w, h);   // what slides in
                boolean sw = swapped();
                for (int i = 0; i < getChildCount(); i++) {
                    View v = getChildAt(i);
                    if (v == tab) {
                        tab.place(lq[0], h);
                        tab.setVisibility(started && !menuOpen && !panelFull ? View.VISIBLE : View.INVISIBLE);
                        tab.invalidate();
                        continue;
                    }
                    int[] q = rectOf(v, w, h);
                    v.layout(q[0], q[1], q[2], q[3]);
                    if (v == link) link.setVisibility(on && panelT > 0f ? View.VISIBLE : View.INVISIBLE);
                    else if (v == side) side.setVisibility(panelT > 0f ? View.VISIBLE : View.INVISIBLE);
                    else if (v == game) game.setVisibility(sw ? View.INVISIBLE : View.VISIBLE);
                    else if (v == map) map.setVisibility(sw ? View.VISIBLE : View.INVISIBLE);
                }
                return;
            }
            if (map.getParent() == this && map.getVisibility() != View.VISIBLE) map.setVisibility(View.VISIBLE);
            if (game.getParent() == this && game.getVisibility() != View.VISIBLE) game.setVisibility(View.VISIBLE);
            int pw = panelW();
            int x = (int) (w - pw * panelT);
            for (int i = 0; i < getChildCount(); i++) {
                View v = getChildAt(i);
                if (v == link) {
                    link.layout(panelFull ? 0 : x, 0, panelFull ? w : x + pw, h);
                    link.setVisibility(on && panelT > 0f ? View.VISIBLE : View.INVISIBLE);
                } else if (v == tab) {
                    tab.place(x, h);
                    tab.setVisibility(on && started && !menuOpen && !panelFull ? View.VISIBLE : View.INVISIBLE);
                    tab.invalidate();
                } else {
                    v.layout(0, 0, w, h);
                }
            }
        }
        @Override protected void onMeasure(int ws, int hs) {
            setMeasuredDimension(MeasureSpec.getSize(ws), MeasureSpec.getSize(hs));
            int w = getMeasuredWidth(), h = getMeasuredHeight();
            boolean sp = split() || drawer();
            for (int i = 0; i < getChildCount(); i++) {
                View v = getChildAt(i);
                if (v == tab) continue;      // placed by onLayout
                int cw = v == link && !panelFull ? Math.max(1, (int) (w * 0.86f)) : w, ch = h;
                if (sp) { int[] q = rectOf(v, w, h); cw = Math.max(1, q[2] - q[0]); ch = Math.max(1, q[3] - q[1]); }
                v.measure(MeasureSpec.makeMeasureSpec(cw, MeasureSpec.EXACTLY), MeasureSpec.makeMeasureSpec(ch, MeasureSpec.EXACTLY));
            }
        }
    }

    /** The panel's pull tab: a brown leather tab with a gilded double edge and gilt corner scrolls, and a gold
     *  arrow (left when the panel is shut, right when open). Drawn, not taken from the game. Since 0.25 the view is
     *  the tap area (TabBox: an unseen margin left, above and below) and the tab is drawn inside it at 0.24's size. */
    final class TabView extends View {
        final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
        final Path body = new Path(), line = new Path();
        final android.graphics.RectF r = new android.graphics.RectF();
        int ox, oy, dw = 1, dh = 1;          // the drawn tab inside the view
        int densOf = Integer.MIN_VALUE;      // the display id dens was read for
        float dens = 1f;
        TabView(Context c) { super(c); }
        /** Px per dp on the display the tab is on now (the Duo's two differ: 2.31 on top, 2.0 below). */
        float density() {
            Display d = getDisplay();
            if (d == null) return getResources().getDisplayMetrics().density;
            if (d.getDisplayId() != densOf) {
                android.util.DisplayMetrics m = new android.util.DisplayMetrics();
                d.getRealMetrics(m);
                dens = m.density > 0f ? m.density : 1f;
                densOf = d.getDisplayId();
            }
            return dens;
        }
        /** Lays the tab out against the panel's left edge x in a pane h tall. */
        void place(int x, int h) {
            int[] b = TabBox.place(x, h, density());
            ox = b[4] - b[0]; oy = b[5] - b[1]; dw = Math.max(1, b[6] - b[4]); dh = Math.max(1, b[7] - b[5]);
            layout(b[0], b[1], b[2], b[3]);
        }
        @Override protected void onDraw(Canvas c) {
            c.save();
            c.translate(ox, oy);
            c.clipRect(0, 0, dw, dh);        // as 0.24's view clipped it: half the gilded edge's stroke is outside
            drawTab(c);
            c.restore();
        }
        void drawTab(Canvas c) {
            float w = dw, h = dh, u = w / 16f, rad = w * 0.42f;
            // body: rounded on the left (outer) side, square where it meets the panel
            body.reset();
            body.moveTo(w, 0); body.lineTo(rad, 0);
            r.set(0, 0, rad * 2, rad * 2); body.arcTo(r, 270, -90);
            body.lineTo(0, h - rad);
            r.set(0, h - rad * 2, rad * 2, h); body.arcTo(r, 180, -90);
            body.lineTo(w, h); body.close();
            p.setStyle(Paint.Style.FILL);
            p.setShader(new android.graphics.LinearGradient(0, 0, w, 0,
                    new int[] { 0xFF2A140A, 0xFF5A3218, 0xFF6E4020, 0xFF3A1E0E }, new float[] { 0f, 0.35f, 0.6f, 1f },
                    android.graphics.Shader.TileMode.CLAMP));
            p.setAlpha(panelOpen ? 255 : 235);
            c.drawPath(body, p);
            p.setShader(null);
            p.setAlpha(255);
            // gilded double edge: a bright outer line, a darker inner one
            p.setStyle(Paint.Style.STROKE);
            p.setStrokeWidth(u * 1.4f);
            p.setColor(0xFFE2B95A);
            c.drawPath(body, p);
            float in = u * 2.6f;
            line.reset();
            line.moveTo(w, in); line.lineTo(rad, in);
            r.set(in, in, rad * 2 - in, rad * 2 - in); line.arcTo(r, 270, -90);
            line.lineTo(in, h - rad);
            r.set(in, h - rad * 2 + in, rad * 2 - in, h - in); line.arcTo(r, 180, -90);
            line.lineTo(w, h - in);
            p.setStrokeWidth(u * 0.7f);
            p.setColor(0xFF9A7428);
            c.drawPath(line, p);
            // gilt studs near the top and bottom: a diamond with a fine line to the edge
            for (int k = 0; k < 2; k++) {
                float cy0 = k == 0 ? h * 0.2f : h * 0.8f, sx = w * 0.56f, d = u * 2f;
                Path dm = new Path();
                dm.moveTo(sx, cy0 - d); dm.lineTo(sx + d, cy0); dm.lineTo(sx, cy0 + d); dm.lineTo(sx - d, cy0); dm.close();
                p.setStyle(Paint.Style.FILL);
                p.setColor(0xFFE2B95A);
                c.drawPath(dm, p);
                p.setStyle(Paint.Style.STROKE);
                p.setStrokeWidth(u * 0.5f);
                p.setColor(0xFF9A7428);
                c.drawLine(sx + d * 1.4f, cy0, w, cy0, p);
                c.drawLine(sx - d * 1.4f, cy0, w * 0.3f, cy0, p);
            }
            // the arrow: gold with a dark edge
            Path a = new Path();
            float cx = w * 0.56f, cy = h / 2f, s = w * 0.2f;
            if (panelOpen) { a.moveTo(cx - s, cy - s * 1.6f); a.lineTo(cx + s, cy); a.lineTo(cx - s, cy + s * 1.6f); }
            else { a.moveTo(cx + s, cy - s * 1.6f); a.lineTo(cx - s, cy); a.lineTo(cx + s, cy + s * 1.6f); }
            a.close();
            p.setStyle(Paint.Style.FILL);
            p.setShader(new android.graphics.LinearGradient(0, cy - s * 1.6f, 0, cy + s * 1.6f,
                    0xFFFFE08A, 0xFFB8862E, android.graphics.Shader.TileMode.CLAMP));
            c.drawPath(a, p);
            p.setShader(null);
            p.setStyle(Paint.Style.STROKE);
            p.setStrokeWidth(u * 0.6f);
            p.setColor(0xFF3A1E0E);
            c.drawPath(a, p);
        }
    }

    ValueAnimator slide;

    void setPanel(boolean open) {
        if (!started && open) return;
        if (noDrawer()) return;   // DOMINUS: always shown there, L2 does nothing; 0.60: nor with the LINK panel off
        if (open && panelFull) return;   // 0.57: open already, its signing pad up
        if (!open && (panelCompact || panelFull)) {
            // 0.44: the small box goes at once (a slide would grow it to the whole drawer first), and the card with it;
            // 0.57: the signing pad too, its card and ink kept for the next opening
            if (slide != null) slide.cancel();
            panelOpen = false; panelT = 0;
            panelFull = false;
            sizePanel();
            evalLink("window.onPanel&&onPanel(false)");
            dropCompact();
            return;
        }
        panelOpen = open;
        if (slide != null) slide.cancel();
        slide = ValueAnimator.ofFloat(panelT, open ? 1f : 0f);
        slide.setDuration(260);
        slide.setInterpolator(new android.view.animation.DecelerateInterpolator());
        slide.addUpdateListener(new ValueAnimator.AnimatorUpdateListener() {
            public void onAnimationUpdate(ValueAnimator a) { panelT = (Float) a.getAnimatedValue(); infoPane().requestLayout(); }
        });
        slide.start();
        if (linkOn()) evalLink("window.onPanel&&onPanel(" + open + ")");   // 0.60: else the drawer is a DS screen
    }

    // ------------------------------------------------------------------ the core

    final Choreographer.FrameCallback frameLoop = new Choreographer.FrameCallback() {
        public void doFrame(long t) {
            Choreographer.getInstance().postFrameCallback(this);
            ra.pump();   // RetroAchievements' events (unlocks, login, the set) as messages
            if (!running) return;
            if (rwKey || rwCombo) rewindMsg();
            boolean cur = cursorFrame();   // 0.56: the Sisters by pad
            Native.input(menuOpen ? 0 : statusFrame(keyBits | axisBits), cur || touchDown && !menuOpen, cur ? cursor.tx : touchX, cur ? cursor.ty : touchY);
            Native.frame(gameBuf, mapBuf, info);
            int w = info[0];
            // 0.55: a game just started (START GAME, CONTINUE, a state loaded) has no picture until the core's first
            // frame, and Native.frame leaves info alone: in a new window that's 0 wide, and createBitmap closed the app
            if (w <= 0) return;
            game.extra = (w - 256) / 2;
            game.shift = info[1];
            game.hud = info[2];   // 0.48: the HUD's move in the wide picture
            game.set(gameBuf, w);
            map.set(mapBuf, 256);
            gfxFrame(w);
            bossFrame();
            runFrame();
            planFrame();
        }
    };

    // ------------------------------------------------------------------ the graphics modes and SCREEN LOOK (0.66)

    /** The graphics modes and the screen filters, each with a switch of its own (0.66, from a test branch; its 3D view is
     *  benched: native/gfx/por_gl.c). SETTINGS > PICTURE > GRAPHICS: prefs gfxSharp and gfxLight, both off at
     *  first (the test branch's gfxView and 0.66's gfxSmooth are ignored). Behind a code on the launcher in 0.67 and 0.68;
     *  since 0.69 plain rows there, without SMOOTH ART, which didn't look good. SCREEN LOOK: the pref `screen` (Look.KEYS), off at first. With none
     *  on, nothing here runs and the screens are drawn as ever (docs/gfx-modes.md). */
    Gfx gfx;
    int gfxModes, gfxLook;
    boolean gfxNoModes, gfxDead;    // the modes can't run on this GPU; nothing can

    int lookNow() { return Gfx.can() && !gfxDead ? Look.of(prefs.getString("screen", "off")) : 0; }
    boolean gfxCan() { return Gfx.can() && !gfxDead && !gfxNoModes; }

    void gfxSettings() {
        gfxModes = !gfxCan() ? 0 : (prefs.getBoolean("gfxSharp", false) ? Gfx.SHARP : 0)
            | (prefs.getBoolean("gfxLight", false) ? Gfx.LIGHT : 0);
        int look = lookNow();
        if (look != gfxLook) evalLink("window.onScreen&&onScreen('" + Look.KEYS[look] + "')");
        gfxLook = look;
        Native.gfxCapture(gfxModes != 0);
        if (gfxModes == 0 && gfxLook == 0) gfxShot(Gfx.GAME, null);
        if (gfxLook == 0) gfxShot(Gfx.MAP, null);
    }

    void gfxFrame(int w) {
        if (gfxModes == 0 && gfxLook == 0) return;
        if (gfx == null) {
            gfx = new Gfx(ui, new Gfx.Out() {
                public void picture(int which, Gfx.Shot s) {
                    boolean on = gfxLook != 0 || gfxModes != 0 && which == Gfx.GAME;
                    gfxShot(which, on ? s : null);
                    if (!on && s != null) gfx.give(s);
                }
                public void failed(String why, boolean all) {
                    if (all) gfxDead = true; else gfxNoModes = true;
                    gfxSettings();
                    game.showOsd("GRAPHICS CAN'T RUN HERE");
                }
            });
            gfx.start();
        }
        // a screen that's hidden (the drawer in, the other one shown) isn't drawn
        if (game.isShown()) gfx.frame(Gfx.GAME, gfxModes, gfxLook, game.smooth, gameBuf, w, game.picW(), game.picH());
        if (gfxLook != 0 && map.isShown()) gfx.frame(Gfx.MAP, 0, gfxLook, map.smooth, mapBuf, 256, map.picW(), map.picH());
    }

    void gfxShot(int which, Gfx.Shot s) {
        ScreenView v = which == Gfx.MAP ? map : game;
        if (s == null) {
            if (gfx != null) gfx.forget(which);
            if (!v.hasShot()) return;
        }
        Gfx.Shot done = v.shot(s);
        if (done != null && gfx != null) gfx.give(done);
    }

    /** DOMINUS with the LINK panel off (0.61): the keys for the game this frame, SELECT kept from it while both its upper
     *  pages are up, and the layout made again as the status page comes and goes. */
    int statusFrame(int keys) {
        if (!statusMode()) { status.clear(); return keys; }
        boolean was = status.shown;
        keys = status.frame(statusRam, keys);
        if (status.shown != was) { topPane.requestLayout(); evalLink("window.relayout&&relayout()"); }
        return keys;
    }
    final StatusPage.Ram statusRam = new StatusPage.Ram() { public byte[] read(int a, int n) { return Native.ram(a, n); } };

    // ------------------------------------------------------------------ the other modes (0.56)

    /** The modes unlocked after the ending (0.56): nothing drops in them, nobody talks and nothing is mastered, so the
     *  panel's own tabs have nothing to show there. It has a run timer with splits instead, the mode's enemies
     *  and the map. RunWatch reads the mode and the run on the frames (when each boss
     *  fell, the best of each mode), kept in the preferences; the panel's RUN page shows it (LinkBridge.run). */
    final RunWatch run = new RunWatch();
    boolean altMode;

    void runLoad() { synchronized (run) { run.restore(prefs.getString("runs", "")); } }

    void runFrame() {
        String keep = null;
        boolean alt;
        synchronized (run) {
            if (run.frame(runRam, devUsed)) keep = run.save();
            alt = run.alt();
        }
        if (keep != null) prefs.edit().putString("runs", keep).apply();
        if (alt != altMode) { altMode = alt; planPush(); }   // no drops there: the tracked one's pin goes, and comes back
    }
    final RunWatch.Ram runRam = new RunWatch.Ram() { public byte[] read(int a, int n) { return Native.ram(a, n); } };

    /** The battery save replaced (SAVE FILE's import and PUT BACK): its slots hold other runs. The bests stay. */
    void runsForget() {
        String keep;
        synchronized (run) { run.forgetRuns(); keep = run.save(); }
        prefs.edit().putString("runs", keep).apply();
    }

    /** The Sisters' mode is fought by touch, so there, and only there, a cursor is drawn over the game for play on a
     *  controller: the right stick moves it and R is the touch (0.56). SisterCursor moves it
     *  and makes the touch; R is whatever key has R (and still goes to the game, which has no use for it there). */
    final SisterCursor cursor = new SisterCursor();
    float stickX, stickY;
    boolean cursorSaid;

    /** SETTINGS > GAMEPLAY > SISTERS ON CONTROLLER (0.60, ON by default): the cursor above, for those who would rather
     *  touch the screen. Off: no cursor and no touch from R, only the finger's. */
    boolean sisterPad() { return prefs.getBoolean("sisterPad", true); }

    /** One frame of it; whether it has the touch. A finger on the screen comes first. */
    boolean cursorFrame() {
        boolean on = run.sisters() && !menuOpen && !touchDown && sisterPad();
        long now = android.os.SystemClock.uptimeMillis();
        cursor.step(now, on, run.lead, stickX, stickY, (keyBits & Ds.R) != 0);
        game.setCursor(cursor.alpha(now), cursor.x, cursor.y, cursor.lead, cursor.down);
        if (on && !cursorSaid && rightStick()) { cursorSaid = true; game.showOsd("RIGHT STICK AIMS, R TOUCHES"); }
        return cursor.down;
    }

    /** Each pad's right stick (SisterCursor.stick): found once a pad; {} none. */
    final android.util.SparseArray<int[]> sticks = new android.util.SparseArray<int[]>();
    int[] stickOf(InputDevice d) {
        if (d == null) return NO_STICK;
        int[] s = sticks.get(d.getId());
        if (s == null) {
            s = SisterCursor.stick(least(d, MotionEvent.AXIS_Z), least(d, MotionEvent.AXIS_RZ),
                                   least(d, MotionEvent.AXIS_RX), least(d, MotionEvent.AXIS_RY));
            if (s == null) s = NO_STICK;
            sticks.put(d.getId(), s);
        }
        return s;
    }
    static final int[] NO_STICK = {};
    static float least(InputDevice d, int axis) {
        InputDevice.MotionRange r = d.getMotionRange(axis, InputDevice.SOURCE_JOYSTICK);
        return r == null ? Float.NaN : r.getMin();
    }
    boolean rightStick() {
        for (int id : InputDevice.getDeviceIds()) {
            InputDevice d = InputDevice.getDevice(id);
            if (d != null && (d.getSources() & InputDevice.SOURCE_JOYSTICK) == InputDevice.SOURCE_JOYSTICK && stickOf(d).length == 2) return true;
        }
        return false;
    }

    // ------------------------------------------------------------------ PLANNER (0.47)

    /** The drop planner of Dawn of Sorrow's and Order of Ecclesia's Duals (0.47). It is a tab there; here it starts from
     *  the drop itself, so it needs none. A drop tapped on DROPS (app.js "PLANNER") makes that item
     *  the target and hands it over (LinkBridge.planSet: its enemies, name, odds); TargetWatch counts its enemies'
     *  kills on the frames and sees a copy come, kept in the preferences across sessions; the panel reads the count
     *  (LinkBridge.plan) and the target goes over the game (ScreenView.setPin), where it stays with the panel shut,
     *  under the boss bars in a fight (BossBars.pinTop). Order of Ecclesia Dual 0.18's, on Portrait of Ruin's own kill
     *  counts. 0.47-0.51 showed it only after PIN TO GAME (pref planPin); since 0.52 whenever there's a target, so
     *  TRACK is the one tap it takes: STOP on the panel takes it away. */
    final TargetWatch plan = new TargetWatch();
    volatile String planName = "", planOdds = "";
    final TargetWatch.Ram planRam = new TargetWatch.Ram() { public byte[] read(int a, int n) { return Native.ram(a, n); } };

    void planLoad() {
        java.util.ArrayList<Integer> es = new java.util.ArrayList<Integer>();
        for (String p : prefs.getString("planEnemies", "").split(";")) {
            try { if (p.length() > 0) es.add(Integer.parseInt(p)); }
            catch (NumberFormatException e) { /* a damaged entry: left out */ }
        }
        int[] ids = new int[es.size()];
        for (int i = 0; i < ids.length; i++) ids[i] = es.get(i);
        synchronized (plan) {
            plan.restore(prefs.getInt("planG", -1), ids, prefs.getInt("planKills", 0), prefs.getInt("planHeld", 0), prefs.getInt("planGot", -1));
        }
        planName = prefs.getString("planName", "");
        planOdds = prefs.getString("planOdds", "");
        planPush();
    }

    void planSave() {
        synchronized (plan) {
            prefs.edit().putInt("planG", plan.g).putString("planEnemies", plan.enemies()).putInt("planKills", plan.kills)
                 .putInt("planHeld", plan.held).putInt("planGot", plan.got)
                 .putString("planName", planName).putString("planOdds", planOdds).apply();
        }
    }

    void planFrame() {
        boolean ch;
        synchronized (plan) { ch = plan.frame(planRam); }
        if (ch) { planSave(); planPush(); }
    }

    /** A state loaded by the app (a slot, QUICK LOAD, LOAD's pages): the counter's next read counts nothing. */
    void planLoaded() {
        synchronized (plan) { plan.loaded(); }
        synchronized (run) { run.loaded(); }   // 0.56: nor is it this run going on
    }

    /** The pin's lines to the game's view: the target's, none without one (0.52: no PIN to wait for). UI thread. */
    void planPush() {
        if (game == null) return;
        String[] lines = null;
        boolean held = false, got = false;
        synchronized (plan) {
            // 0.56: not in the other modes (nothing drops there); 0.60: nor with the LINK panel off, where STOP is (the
            // target stays and its kills still count)
            if (plan.g >= 0 && planName.length() > 0 && !altMode && linkOn()) {
                int h = Math.max(0, plan.heldNow >= 0 ? plan.heldNow : plan.held);
                held = h > 0;
                got = plan.got >= 0 && h > plan.held;
                lines = new String[] { planName, h > 0 ? "HELD " + h : "NOT HELD",
                        got ? "GOT ONE AFTER " + plan.got + (plan.got == 1 ? " KILL" : " KILLS") : "KILLED " + plan.kills, planOdds };
            }
        }
        game.setPin(lines, held, got);
    }

    /** The target's count now, for the panel: {"g","kills","held","got","heldNow"}. */
    String planJson() {
        synchronized (plan) {
            return "{\"g\":" + plan.g + ",\"kills\":" + plan.kills + ",\"held\":" + plan.held + ",\"got\":" + plan.got
                 + ",\"heldNow\":" + plan.heldNow + "}";
        }
    }

    /** A new target from the panel: {"g":id,"name":"...","odds":"...","enemies":[id,...]}, g -1 none. UI thread. */
    void planSetNow(String json) {
        try {
            JSONObject o = new JSONObject(json);
            int g = o.optInt("g", -1);
            JSONArray es = o.optJSONArray("enemies");
            int n = es == null || g < 0 ? 0 : es.length();
            int[] ids = new int[n];
            for (int i = 0; i < n; i++) ids[i] = es.getInt(i);
            int heldNow = -1;
            synchronized (plan) {
                if (running && g >= 0) heldNow = TargetWatch.heldOf(planRam, g, plan.shift);
                plan.set(g, ids, heldNow);
            }
            planName = g >= 0 ? o.optString("name", "") : "";
            planOdds = g >= 0 ? o.optString("odds", "") : "";
        } catch (org.json.JSONException e) {
            return;   // not a target: nothing changes
        }
        planSave();
        planPush();
    }

    // ------------------------------------------------------------------ BOSS HP (0.38)

    /** A boss fight (0.38): the boss's HP as a bar over the game, and on the panel a hint on how to beat it.
     *  BossWatch reads the fight every other frame (the 28 KB of entity slots only in a boss's room, 4 bytes of
     *  flags elsewhere); the bars go over the game (ScreenView.setBosses), the bosses to the panel, whose boss page
     *  takes it over while the fight is on (0.39; LinkBridge.boss, read by its poll). SETTINGS > BOSS HELP: HP BAR AND
     *  HINTS (0), HP BAR ONLY (1), OFF (2). */
    static final int BOSS_ALL = 0, BOSS_BAR = 1, BOSS_OFF = 2;
    int bossHelp() { return Math.max(0, Math.min(2, prefs.getInt("bossHelp", BOSS_ALL))); }
    BossWatch boss;
    int bossTick, bossShift;
    volatile String bossJson = "[]";
    final BossWatch.Ram bossRam = new BossWatch.Ram() { public byte[] read(int a, int n) { return Native.ram(a, n); } };

    void bossFrame() {
        int help = bossHelp();
        if (help == BOSS_OFF) { if (boss != null) bossReset(); return; }
        if ((++bossTick & 1) != 0) return;
        if (boss == null) boss = new BossWatch(bossShift);
        boolean was = boss.keys.length > 0;
        if (boss.frame(bossRam)) bossJson = boss.json();
        game.setBosses(boss.keys, boss.hp, boss.max, boss.names());
        // a fight starts in WIDE SINGLE SCREEN: the panel is a drawer over the game, so it doesn't open itself there
        if (!was && boss.keys.length > 0 && help == BOSS_ALL && wideSingle() && !panelOpen && linkOn()) game.showOsd("BOSS HINT IN THE LINK PANEL");
    }

    /** No bosses: a new game, a ROM changed, BOSS HELP turned off. */
    void bossReset() {
        boss = null;
        bossJson = "[]";
        bossShift = Ds.region(romCode()) == 1 ? BossWatch.EU_SHIFT : 0;   // Europe's RAM, as the panel's POR.ramAddr
        if (game != null) game.setBosses(null, null, null, null);
    }

    void startGame(final int slot) {
        if (!romOk()) { evalMenu("window.say&&say('PICK YOUR PORTRAIT OF RUIN ROM FIRST')"); return; }
        if (started) { closeMenu(); return; }
        started = true;
        running = true;
        devUsed = false;
        ffOn = false;            // a game starts at normal speed (Ds.config(false, ...) below)
        rwKey = rwCombo = false; Native.rewindHold(false);
        bossReset();             // BOSS HP (0.38): the last game's bars gone, this ROM's addresses
        synchronized (plan) {    // PLANNER (0.47): this ROM's addresses; the first read takes the counts as they are
            plan.shift = bossShift;
            plan.begin();
        }
        synchronized (run) { run.begin(bossShift); }   // 0.56
        status.shift = bossShift; status.clear();      // 0.61
        altMode = cursorSaid = false;
        gfxShot(Gfx.GAME, null); gfxShot(Gfx.MAP, null);   // the last game's pictures
        applySettings();        // REWIND's setting too (Native.rewind); the core frees the last game's history
        // RetroAchievements (0.28): logged in and the set for this ROM asked for; START GAME starts its progress
        // again, a state brings back its own as it loads
        ra.gameStart(romFile.getAbsolutePath(), romKey(), slot < 0, Ds.region(romCode()) == 0 ? RA_USA_HINT : "");
        emuThread = new Thread(new Runnable() { public void run() {
            android.os.Process.setThreadPriority(android.os.Process.THREAD_PRIORITY_URGENT_DISPLAY);
            Native.run(romFile.getAbsolutePath(), slot, Ds.config(false, threads3d()));
            running = false;
            ui.post(new Runnable() { public void run() { started = false; ra.gameOver(); openMenu(); } });
        } }, "core");
        emuThread.start();
        closeMenu();
    }

    static int threads3d() {
        int c = Runtime.getRuntime().availableProcessors();
        return c >= 6 ? 4 : c >= 4 ? 3 : 2;
    }

    void applySettings() {
        applyWide();   // WIDE and WIDE SINGLE SCREEN fitted to the game's view (0.36; 16:9 before), the rest 4:3
        Native.border(BORDER_STYLE[borderMode()]);
        game.smooth = prefs.getBoolean("smooth", false);
        map.smooth = game.smooth;
        gfxSettings();   // 0.66
        // REWIND (0.24): a state every 2 frames (so going back runs at twice the speed), 64 MB of history (over a
        // minute of play in the tests); off frees it all
        Native.rewind(rewindOn(), REWIND_EVERY, REWIND_MB);
        holdRewind();
        if (topPane != null) arrangeViews();
        planPush();   // 0.60: the pin goes with the LINK panel
    }

    static final int REWIND_EVERY = 2, REWIND_MB = 64;

    boolean rewindOn() { return prefs.getBoolean("rewind", true); }

    /** SETTINGS > TAB SIZE (0.26, as Shantae's LINK BUTTONS): the panel's tabs NORMAL, LARGE or LARGER
     *  (0-2); the page asks Native.tabSize() when it lays out, which applySettings' arrangeViews makes it do. */
    int tabSize() { return Math.max(0, Math.min(2, prefs.getInt("tabSize", 0))); }

    /** SETTINGS > HIGHLIGHT LAST KILL (0.34, ON by default): the panel's DROPS tab picks the enemy just
     *  killed and scrolls its card into view; the page asks Native.followKills() at each kill. */
    boolean followKills() { return prefs.getBoolean("followKills", true); }

    /** SETTINGS > HELD DROPS IN GREEN (0.34, ON by default): a DROPS card's drop you hold or wear
     *  has its name in green; the page asks Native.markHeld() as it draws DROPS. */
    boolean markHeld() { return prefs.getBoolean("markHeld", true); }

    void openMenu() {
        menuOpen = true;
        rebindTarget = -1;
        keyBits = 0;
        comboHeld = false; comboDown.clear();   // a key let go in the menu (or while a row waits) mustn't leave one held
        rwKey = rwCombo = false; holdRewind();  // before the pause, so QUIT TO TITLE finds the sound back on
        if (running) Native.pause(true);
        if (panelOpen) { panelOpen = false; panelT = 0; }
        dropCompact();   // 0.44: the menu shuts the drawer, and THE END's small box with it
        dropFull();      // 0.57: and the signing pad
        menu.setVisibility(View.VISIBLE);
        infoPane().requestLayout();
        evalMenu("window.show&&show(" + started + ")");
    }

    void closeMenu() {
        menuOpen = false;
        rebindTarget = -1;
        menu.setVisibility(View.GONE);
        evalMenu("window.sleep&&sleep()");   // the launcher's night scene stops animating while hidden
        infoPane().requestLayout();
        if (running) { Native.pause(false); ra.resumed(); }
        if (dominus() && linkOn()) evalLink("window.onPanel&&onPanel(true)");
    }

    // ------------------------------------------------------------------ input

    /** Which key does what (SETTINGS > CONTROLLER BUTTONS, 0.21); the defaults are 0.1-0.20's fixed keys. */
    final Keymap keys = new Keymap();
    /** The function waiting for its new key (the menu's CONTROLLER BUTTONS page), or -1. */
    volatile int rebindTarget = -1;
    /** The key just bound: its release and repeats are swallowed, and a second press within 250 ms (a pad sending
     *  a trigger as a key and as an axis) too, so it doesn't also work the menu. */
    int swallowCode = -1;
    long swallowUntil;
    /** One-shot functions (menu, panel, swap, quick save and load): the last press, for the 250 ms rule. */
    final long[] shotAt = new long[Keymap.COUNT];

    @Override public boolean dispatchKeyEvent(KeyEvent e) {
        int code = e.getKeyCode();
        if (code == KeyEvent.KEYCODE_VOLUME_UP || code == KeyEvent.KEYCODE_VOLUME_DOWN || code == KeyEvent.KEYCODE_VOLUME_MUTE)
            return super.dispatchKeyEvent(e);
        boolean down = e.getAction() == KeyEvent.ACTION_DOWN;
        if (code == swallowCode) {
            // held on after binding, its repeats mustn't work the menu either (a repeat of the new A would pick
            // the row again and start another rebind)
            if (!down) { swallowCode = -1; return true; }
            if (e.getRepeatCount() > 0 || android.os.SystemClock.uptimeMillis() < swallowUntil) return true;
            swallowCode = -1;
        }
        if (rebindTarget >= 0 && menuOpen) {
            // the next key pressed is the function's; BACK (and Esc) cancel. The OK press that asked for it
            // ends here too: its release comes after the page has asked.
            if (down && e.getRepeatCount() == 0) {
                if (code == KeyEvent.KEYCODE_BACK || code == KeyEvent.KEYCODE_ESCAPE) {
                    rebindTarget = -1;
                    swallow(code);
                    evalMenu("window.onRebind&&onRebind(-1)");
                } else capture(code);
            }
            return true;
        }
        if (comboKey(code, down, e.getRepeatCount())) return true;
        int f = keys.function(code);
        if (menuOpen) {
            if (!down) return true;
            String nav = null;
            if (f == Keymap.UP) nav = "up"; else if (f == Keymap.DOWN) nav = "down";
            else if (f == Keymap.LEFT) nav = "left"; else if (f == Keymap.RIGHT) nav = "right";
            else if (f == Keymap.A || f == Keymap.START) nav = "ok";
            else if (f == Keymap.B || f == Keymap.MENU || code == KeyEvent.KEYCODE_BACK || code == KeyEvent.KEYCODE_ESCAPE) nav = "back";
            // 0.58: A and B once a press. Held, A's repeats would answer SURE? (a card deleted, a state loaded), B's run
            // through every page. The directions still repeat.
            if (e.getRepeatCount() > 0 && ("ok".equals(nav) || "back".equals(nav))) return true;
            if (nav != null) evalMenu("window.pad&&pad('" + nav + "')");
            return true;
        }
        if (code == KeyEvent.KEYCODE_BACK) {   // never bound: always the panel first, then the menu
            if (down && e.getRepeatCount() == 0) stepBack();   // 0.57: one step a press, a held one's repeats aren't more
            return true;
        }
        if (f < 0) return super.dispatchKeyEvent(e);
        act(f, down, e.getRepeatCount());
        return true;
    }

    void swallow(int code) { swallowCode = code; swallowUntil = android.os.SystemClock.uptimeMillis() + 250; }

    // Combos (0.23, as Secret of Mana Dual 0.23 / 0.29: quick save and load, fast forward and rewind by two keys at
    // once, each remapped on the CONTROLLER BUTTONS page): while the COMBO KEY is held, a combo's key does the combo
    // instead of its own job, until it is let go. The COMBO KEY's own job (L3's: QUICK SAVE) is done when it is let
    // go with no combo made; one that is a DS button goes to the game as ever. Only in play: in the menu a combo's
    // key or the COMBO KEY let go only ends what it began.
    boolean comboHeld, comboUsed;
    final java.util.HashSet<Integer> comboDown = new java.util.HashSet<Integer>();
    /** The last time each combo was made: a pad may send a trigger as a key and as an axis for one press. */
    final long[] comboAt = new long[Keymap.COMBO_NAMES.length];
    volatile boolean ffOn;

    /** A key or trigger went down or up, out of a rebind: true if the combos took it. */
    boolean comboKey(int code, boolean down, int repeat) {
        if (!down && comboDown.remove(code)) {                // a combo's key let go: it did only its combo
            if (rwCombo && keys.comboOf(code) == Keymap.C_REWIND) { rwCombo = false; holdRewind(); }
            return true;
        }
        int ck = keys.comboKey();
        if (menuOpen) {
            if (!down && code == ck) comboHeld = false;
            return false;
        }
        if (code == ck) {
            int f = keys.function(code);
            boolean dsKey = f >= 0 && f < Keymap.DS.length;
            if (down) {
                if (repeat == 0) { comboHeld = true; comboUsed = false; }
                return !dsKey;                // a DS button goes to the game; any other job waits for the release
            }
            boolean tap = comboHeld && !comboUsed;
            comboHeld = false;
            if (rwCombo) { rwCombo = false; holdRewind(); }   // REWIND's combo ends with either key
            if (dsKey) return false;
            // its own job, as a press of it would do; REWIND is held, so it has none done on a release
            if (tap && f >= 0 && f != Keymap.REWIND) act(f, true, 0);
            return true;
        }
        if (comboHeld && down) {
            int c = keys.comboOf(code);
            if (c >= 0) {
                if (repeat == 0) { comboUsed = true; comboDown.add(code); combo(c); }
                return true;
            }
        }
        return false;
    }

    /** A combo made (Keymap.C_*). Slot 1 is the SAVE STATES page's first card, saved over without asking, as the
     *  quick keys do with theirs. */
    void combo(int c) {
        // REWIND is held: a second press is harmless, and quick taps to go back a little must each count
        if (c == Keymap.C_REWIND) { if (running) { rwCombo = true; rewindStart(); } return; }
        long t = android.os.SystemClock.uptimeMillis();
        if (t - comboAt[c] < 250) return;
        comboAt[c] = t;
        if (!running) return;
        if (c == Keymap.C_FAST) toggleFast();
        else if (c == Keymap.C_SAVE1) saveSlot(1, "SAVED TO SLOT 1");
        else if (c == Keymap.C_LOAD1) loadSlot(1, "LOADED SLOT 1", "SLOT 1 IS EMPTY");
    }

    // REWIND (0.24): held by its key (CONTROLLER BUTTONS, none at first) or its combo
    // (L3 & X); the core (core/rewind.c) goes one state (2 frames) back at each frame boundary while it's held, with
    // the sound stopped, and play goes on from there when it's let go.
    boolean rwKey, rwCombo;
    String rwMsg = "";
    long rwMsgAt;
    final int[] rwInfo = new int[12];

    void rewindStart() {
        rwMsg = rewindOn() ? "REWIND" : "REWIND IS OFF";
        rwMsgAt = android.os.SystemClock.uptimeMillis();
        game.showOsd(rwMsg);
        holdRewind();
    }

    /** The core told whether REWIND is held now (only in play, with the setting on). */
    void holdRewind() {
        boolean held = (rwKey || rwCombo) && running && !menuOpen && rewindOn();
        Native.rewindHold(held);
    }

    /** While held, each frame: REWIND, or NO FURTHER BACK once the core is at its oldest state (once it has seen
     *  the hold: its last step is from this hold). The message is kept up while it's held. */
    void rewindMsg() {
        if (!rewindOn()) return;
        Native.rewindInfo(rwInfo);
        if (rwInfo[9] == 0) return;
        String m = rwInfo[8] <= 0 ? "NO FURTHER BACK" : "REWIND";
        long t = android.os.SystemClock.uptimeMillis();
        if (!m.equals(rwMsg) || t - rwMsgAt > 1000) { rwMsg = m; rwMsgAt = t; game.showOsd(m); }
    }

    /** Fast forward on or off (the FAST FORWARD button and the combo both switch it and neither is held down, as in
     *  Secret of Mana Dual since 0.29): the core's own, x2 with frames skipped (Ds.config). */
    void toggleFast() {
        if (!running) return;
        ffOn = !ffOn;
        Native.applyConfig(Ds.config(ffOn, threads3d()));
        game.showOsd(ffOn ? "FAST FORWARD" : "NORMAL SPEED");
    }

    /** Saves state slot n and says so once the core has written it (it saves at its next frame boundary). */
    void saveSlot(final int n, final String said) {
        final File f = new File(stateDir, "rom_" + n + ".dss");
        final long before = f.exists() ? f.lastModified() : -1;
        Native.stateSave(n);
        final long t0 = android.os.SystemClock.uptimeMillis();
        ui.postDelayed(new Runnable() { public void run() {
            boolean written = f.exists() && f.lastModified() != before && !Native.stateBusy();
            if (written) game.showOsd(said);
            else if (android.os.SystemClock.uptimeMillis() - t0 > 4000) game.showOsd("SAVE FAILED");
            else ui.postDelayed(this, 100);
        } }, 100);
    }

    void loadSlot(int n, String said, String empty) {
        if (!new File(stateDir, "rom_" + n + ".dss").exists()) { game.showOsd(empty); return; }
        Native.stateLoad(n);
        planLoaded();
        game.showOsd(said);
    }

    /** The key pressed while CONTROLLER BUTTONS waits: bound, saved, the page told (onRebind(-2): refused, a
     *  combo's key the same as the COMBO KEY). */
    void capture(int code) {
        int f = rebindTarget;
        rebindTarget = -1;
        if (f < 0) return;
        swallow(code);
        boolean ok = keys.assignRow(code, f);
        prefs.edit().putString("keyBinds", keys.save()).putString("comboBinds", keys.saveCombos()).apply();
        keyBits = 0;
        evalMenu("window.onRebind&&onRebind(" + (ok ? f : -2) + ")");
    }

    /** A function's key went down or up, in play. The DS buttons are held; the rest act once a press. */
    void act(int f, boolean down, int repeat) {
        if (f < Keymap.DS.length) {
            int bit = Keymap.DS[f];
            if (down) keyBits |= bit; else keyBits &= ~bit;
            return;
        }
        if (f == Keymap.REWIND) {                // 0.24: held, not once a press
            if (repeat != 0 || down == rwKey) return;
            rwKey = down;
            if (down && running) rewindStart(); else holdRewind();
            return;
        }
        if (!down || repeat != 0) return;
        // a pad may send a trigger as a key and as an axis for one press: a second within 250 ms is that
        long t = android.os.SystemClock.uptimeMillis();
        if (t - shotAt[f] < 250) return;
        shotAt[f] = t;
        switch (f) {
            case Keymap.MENU: stepBack(); break;
            case Keymap.PANEL: setPanel(!panelOpen); break;          // nothing in DOMINUS (setPanel)
            case Keymap.SWAP: swapScreens(); break;
            // 0.23: the quick keys say what they did, as the combos do
            case Keymap.QSAVE: if (running) saveSlot(SLOT_QUICK, "QUICK SAVED"); break;
            case Keymap.QLOAD: if (running) loadSlot(SLOT_QUICK, "QUICK LOADED", "NO QUICK SAVE YET"); break;
            case Keymap.FAST: toggleFast(); break;
        }
    }

    /** A trigger read as an axis went down or up: as its key would (the combos first). */
    void trigger(int code, boolean down) {
        if (comboKey(code, down, 0)) return;
        int f = keys.function(code);
        if (f >= 0) act(f, down, 0);
    }

    /** The page's name for a key Keymap doesn't name. */
    static final Keymap.Namer KEY_NAMER = new Keymap.Namer() {
        public String name(int code) {
            return KeyEvent.keyCodeToString(code).replace("KEYCODE_", "").replace('_', ' ');
        }
    };

    boolean l2, r2;

    @Override public boolean dispatchGenericMotionEvent(MotionEvent e) {
        if ((e.getSource() & InputDevice.SOURCE_JOYSTICK) != InputDevice.SOURCE_JOYSTICK || e.getAction() != MotionEvent.ACTION_MOVE)
            return super.dispatchGenericMotionEvent(e);
        int[] rs = stickOf(e.getDevice());   // 0.56: the right stick, the Sisters' cursor
        stickX = rs.length == 2 ? e.getAxisValue(rs[0]) : 0;
        stickY = rs.length == 2 ? e.getAxisValue(rs[1]) : 0;
        float x = e.getAxisValue(MotionEvent.AXIS_HAT_X), y = e.getAxisValue(MotionEvent.AXIS_HAT_Y);
        float sx = e.getAxisValue(MotionEvent.AXIS_X), sy = e.getAxisValue(MotionEvent.AXIS_Y);
        if (Math.abs(sx) > Math.abs(x)) x = sx;
        if (Math.abs(sy) > Math.abs(y)) y = sy;
        int b = 0;
        if (x < -0.5f) b |= Ds.LEFT; else if (x > 0.5f) b |= Ds.RIGHT;
        if (y < -0.5f) b |= Ds.UP; else if (y > 0.5f) b |= Ds.DOWN;
        if (menuOpen) {
            if (b != axisBits && b != 0) {
                String nav = (b & Ds.UP) != 0 ? "up" : (b & Ds.DOWN) != 0 ? "down" : (b & Ds.LEFT) != 0 ? "left" : "right";
                evalMenu("window.pad&&pad('" + nav + "')");
            }
            axisBits = b;
        } else axisBits = b;
        // Most pads report L2 and R2 as axes: they do what the L2 and R2 keys are bound to (0.21; by default
        // the Link panel, nothing in DOMINUS, and the screen swap, 0.10). The stick and hat stay the D-pad.
        boolean nl2 = Math.max(e.getAxisValue(MotionEvent.AXIS_LTRIGGER), e.getAxisValue(MotionEvent.AXIS_BRAKE)) > 0.5f;
        boolean nr2 = Math.max(e.getAxisValue(MotionEvent.AXIS_RTRIGGER), e.getAxisValue(MotionEvent.AXIS_GAS)) > 0.5f;
        if (rebindTarget >= 0 && menuOpen) {
            if (nl2 && !l2) capture(KeyEvent.KEYCODE_BUTTON_L2);
            else if (nr2 && !r2) capture(KeyEvent.KEYCODE_BUTTON_R2);
        } else if (!menuOpen) {
            if (nl2 != l2) trigger(KeyEvent.KEYCODE_BUTTON_L2, nl2);
            if (nr2 != r2) trigger(KeyEvent.KEYCODE_BUTTON_R2, nr2);
        } else {
            // in the menu a trigger let go still ends a combo it made, or the COMBO KEY's hold
            if (l2 && !nl2) comboKey(KeyEvent.KEYCODE_BUTTON_L2, false, 0);
            if (r2 && !nr2) comboKey(KeyEvent.KEYCODE_BUTTON_R2, false, 0);
        }
        l2 = nl2; r2 = nr2;
        return true;
    }

    // ------------------------------------------------------------------ ROM

    boolean romOk() { return romFile.length() == Ds.ROM_SIZE && prefs.getBoolean("romOk", false); }

    /** The release in rom.nds (0.27): its game code, "ACBE" for any ROM picked before 0.27 (USA was all it took). */
    String romCode() { return prefs.getString("romCode", Ds.GAME_CODES[0]); }

    void pickRom() {
        Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT);
        i.addCategory(Intent.CATEGORY_OPENABLE);
        i.setType("*/*");
        try { startActivityForResult(i, PICK_ROM); } catch (Exception ex) {
            Intent g = new Intent(Intent.ACTION_GET_CONTENT); g.setType("*/*"); g.addCategory(Intent.CATEGORY_OPENABLE);
            try { startActivityForResult(g, PICK_ROM); } catch (Exception ignored) {}
        }
    }

    /** Copied to a temporary file and checked (size, game code, SHA-1); a wrong file never replaces a good one. */
    @Override protected void onActivityResult(int req, int res, Intent data) {
        super.onActivityResult(req, res, data);
        if (res != RESULT_OK || data == null || data.getData() == null) return;
        if (req == PICK_SAVE) { importSaveFrom(data.getData()); return; }
        if (req == MAKE_SAVE) { exportSaveTo(data.getData()); return; }
        if (req != PICK_ROM) return;
        final Uri uri = data.getData();
        evalMenu("window.say&&say('CHECKING THE ROM...')");
        new Thread(new Runnable() { public void run() {
            String msg;
            File tmp = new File(getFilesDir(), "rom.nds.tmp");
            try (InputStream in = getContentResolver().openInputStream(uri); OutputStream o = new FileOutputStream(tmp)) {
                MessageDigest sha = MessageDigest.getInstance("SHA-1");
                byte[] buf = new byte[1 << 16];
                byte[] head = new byte[16];
                long n = 0;
                for (int r; (r = in.read(buf)) > 0; ) {
                    if (n < 16) System.arraycopy(buf, 0, head, (int) n, (int) Math.min(16 - n, r));
                    o.write(buf, 0, r); sha.update(buf, 0, r); n += r;
                }
                String code = new String(head, 12, 4, "US-ASCII");
                StringBuilder hex = new StringBuilder();
                for (byte x : sha.digest()) hex.append(String.format("%02x", x));
                int reg = Ds.region(code);
                if (reg < 0 || n != Ds.ROM_SIZE) {
                    tmp.delete();
                    msg = "NOT PORTRAIT OF RUIN (USA OR EUROPE): THAT FILE IS " + (code.matches("[A-Z0-9]{4}") ? code : "NOT A DS ROM");
                } else {
                    if (romFile.exists() && !romFile.delete()) throw new Exception("can't replace");
                    if (!tmp.renameTo(romFile)) throw new Exception("rename");
                    boolean exact = Ds.ROM_SHA1S[reg].equals(hex.toString());
                    Ds.swapStates(stateDir, romCode(), code);   // each release its own states (0.27)
                    prefs.edit().putBoolean("romOk", true).putBoolean("romExact", exact).putString("romCode", code).apply();
                    msg = "ROM READY: " + Ds.REGION_NAMES[reg] + (exact ? "" : " (A DIFFERENT DUMP: SOME PANEL DATA MAY BE OFF)");
                }
            } catch (Exception ex) {
                tmp.delete();
                msg = "COULD NOT READ THAT FILE";
            }
            final String m = msg;
            ui.post(new Runnable() { public void run() { evalMenu("window.say&&say(" + JSONObject.quote(m) + ");window.refresh&&refresh()"); evalLink("window.romChanged&&romChanged()"); } });
        } }).start();
    }

    // ------------------------------------------------------------------ SAVE FILE (0.37)
    // A way in and out for the game's own save. The launcher's SAVE FILE page: IMPORT a
    // .sav / .dsv / .duc from another emulator or a flash cart (SaveFile.read checks it), EXPORT the save in use as a
    // raw .sav, PUT BACK the last save replaced. Only while no game runs: the core reads rom.dsv as a game starts and
    // writes into it while it runs (and flushes it before Native.run returns, so `running` false = written).
    // Save states hold the battery save as it was when they were made (Ds.config's bit 25), so a state made before the
    // save changed would bring the old one back into the game: `saveChangedAt` marks CONTINUE and LOAD to ask first.

    boolean saveIdle() { return !started && !running; }

    /** False, and the menu says so, while a game runs or is still closing (QUIT TO TITLE: the core flushes the save as
     *  it stops). */
    boolean saveIdleOrSay() {
        if (saveIdle()) return true;
        sayMenu("THE GAME IS STILL CLOSING: TRY AGAIN IN A MOMENT");
        return false;
    }

    void pickSave() {
        if (!saveIdleOrSay()) return;
        Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT);
        i.addCategory(Intent.CATEGORY_OPENABLE);
        i.setType("*/*");
        try { startActivityForResult(i, PICK_SAVE); } catch (Exception ex) {
            Intent g = new Intent(Intent.ACTION_GET_CONTENT); g.setType("*/*"); g.addCategory(Intent.CATEGORY_OPENABLE);
            try { startActivityForResult(g, PICK_SAVE); } catch (Exception e2) { sayMenu("THIS DEVICE HAS NO FILE PICKER"); }
        }
    }

    /** The name a raw .sav is offered under: the ROM's own No-Intro name, which emulators look for beside the ROM. */
    String saveName() {
        return Ds.region(romCode()) == 1 ? "Castlevania - Portrait of Ruin (Europe) (En,Fr,De,Es,It).sav"
                                         : "Castlevania - Portrait of Ruin (USA).sav";
    }

    void makeSave() {
        if (!saveIdleOrSay()) return;
        Intent i = new Intent(Intent.ACTION_CREATE_DOCUMENT);
        i.addCategory(Intent.CATEGORY_OPENABLE);
        i.setType("application/octet-stream");
        i.putExtra(Intent.EXTRA_TITLE, saveName());
        try { startActivityForResult(i, MAKE_SAVE); } catch (Exception ex) { sayMenu("THIS DEVICE HAS NO FILE PICKER"); }
    }

    void sayMenu(String m) { evalMenu("window.say&&say(" + JSONObject.quote(m) + ");window.refresh&&refresh()"); }

    /** The picked file is read and checked off the UI thread; it goes in on the UI thread, where a game starts, so
     *  none can start halfway. */
    void importSaveFrom(final Uri uri) {
        sayMenu("CHECKING THE SAVE FILE...");
        new Thread(new Runnable() { public void run() {
            SaveFile.Read r;
            try (InputStream in = getContentResolver().openInputStream(uri)) {
                byte[] b = SaveFile.readAll(in, SaveFile.MAX_FILE);
                r = b == null ? SaveFile.refuse("THAT FILE IS FAR TOO BIG FOR A SAVE") : SaveFile.read(b);
            } catch (Exception ex) {
                r = SaveFile.refuse("COULD NOT READ THAT FILE");
            }
            final SaveFile.Read got = r;
            ui.post(new Runnable() { public void run() {
                String msg;
                if (got.error != null) msg = got.error + ": NOTHING CHANGED";
                else if (!saveIdle()) msg = "A GAME IS RUNNING: NOTHING CHANGED";
                else try {
                    boolean had = new File(saveDir, SaveFile.CUR).exists();
                    long now = System.currentTimeMillis();
                    SaveFile.install(saveDir, got.raw, now);
                    prefs.edit().putLong("saveChangedAt", now).apply();
                    runsForget();   // 0.56
                    msg = "SAVE FILE IMPORTED (" + got.kind + ", " + SaveFile.slotWords(got.games())
                        + "). CHOOSE START GAME TO PLAY IT" + (had ? " · THE ONE IT REPLACED IS KEPT" : "");
                } catch (Exception ex) {
                    msg = "COULD NOT IMPORT IT: NOTHING CHANGED";
                }
                sayMenu(msg);
            } });
        } }).start();
    }

    /** The save in use is read on the UI thread (no game running), then written to the picked place off it. */
    void exportSaveTo(final Uri uri) {
        byte[] got = null;
        try { if (saveIdle()) got = SaveFile.export(saveDir); } catch (Exception e) { got = null; }
        if (got == null) { sayMenu(saveIdle() ? "NO SAVE FILE YET: NOTHING WRITTEN" : "A GAME IS RUNNING: NOTHING WRITTEN"); return; }
        final byte[] raw = got;
        new Thread(new Runnable() { public void run() {
            String msg;
            try {
                OutputStream o;
                try { o = getContentResolver().openOutputStream(uri, "wt"); }
                catch (Exception e) { o = getContentResolver().openOutputStream(uri, "w"); }
                if (o == null) throw new Exception("no stream");
                try { o.write(raw); } finally { o.close(); }
                msg = "SAVE FILE EXPORTED: A RAW .SAV (64 KB) THAT OTHER EMULATORS TAKE";
            } catch (Exception ex) {
                msg = "COULD NOT WRITE THE SAVE FILE THERE";
            }
            sayMenu(msg);
        } }).start();
    }

    void putBackSave() {
        if (!saveIdleOrSay()) return;
        try {
            long now = System.currentTimeMillis();
            File last = SaveFile.lastReplaced(saveDir);
            String when = saveDate(last), games = SaveFile.slotWords(last);
            SaveFile.putBack(saveDir, now);
            prefs.edit().putLong("saveChangedAt", now).apply();
            runsForget();   // 0.56
            sayMenu("THE SAVE CHANGED " + when + (games.isEmpty() ? "" : " (" + games + ")") + " IS BACK · THE ONE IT REPLACED IS KEPT");
        } catch (Exception e) {
            sayMenu("COULD NOT PUT IT BACK: NOTHING CHANGED");
        }
    }

    static String saveDate(File f) {
        if (f == null) return "";
        return new SimpleDateFormat("MMM d HH:mm", Locale.US).format(new Date(f.lastModified())).toUpperCase(Locale.US);
    }

    /** A state made before the save file last changed (SAVE FILE): it holds the old save. */
    boolean stateOld(File f) { return f.exists() && f.lastModified() < prefs.getLong("saveChangedAt", 0); }

    /** The menu's view of the save (Host.info's "saveFile"): in use, when it last changed and which slots hold a game;
     *  the same for the last one replaced. */
    JSONObject saveJson() throws Exception {
        JSONObject s = new JSONObject();
        File cur = new File(saveDir, SaveFile.CUR), last = SaveFile.lastReplaced(saveDir);
        boolean has = cur.isFile() && cur.length() > 0;
        s.put("has", has);
        if (has) { s.put("date", saveDate(cur)); s.put("games", SaveFile.slotWords(cur)); }
        if (last != null) { s.put("back", saveDate(last)); s.put("backGames", SaveFile.slotWords(last)); }
        return s;
    }

    String romB64(int off, int len) {
        if (!romOk() || off < 0 || len <= 0 || len > (8 << 20)) return "";
        try (RandomAccessFile f = new RandomAccessFile(romFile, "r")) {
            if (off >= f.length()) return "";
            byte[] b = new byte[(int) Math.min(len, f.length() - off)];
            f.seek(off);
            f.readFully(b);
            return Base64.encodeToString(b, Base64.NO_WRAP);
        } catch (Exception e) { return ""; }
    }

    // ------------------------------------------------------------------ save states (the player's slots 1-4)

    JSONArray slotsJson() throws Exception {
        JSONArray a = new JSONArray();
        SimpleDateFormat fmt = new SimpleDateFormat("MMM d HH:mm", Locale.US);
        for (int n = 1; n <= 4; n++) {
            File f = new File(stateDir, "rom_" + n + ".dss");
            JSONObject o = new JSONObject();
            o.put("n", n);
            o.put("used", f.exists());
            o.put("date", f.exists() ? fmt.format(new Date(f.lastModified())).toUpperCase(Locale.US) : "EMPTY");
            o.put("old", stateOld(f));   // 0.37: made before SAVE FILE changed the save: LOAD asks first
            a.put(o);
        }
        return a;
    }

    String thumb(int n) {
        if (!new File(stateDir, "rom_" + n + ".dss").exists()) return "";
        int[] px = new int[256 * 192];
        if (!Native.stateShot(n, px)) return "";
        Bitmap bm = Bitmap.createBitmap(256, 192, Bitmap.Config.ARGB_8888);
        bm.copyPixelsFromBuffer(IntBuffer.wrap(px));
        ByteArrayOutputStream bo = new ByteArrayOutputStream();
        bm.compress(Bitmap.CompressFormat.PNG, 100, bo);
        return "data:image/png;base64," + Base64.encodeToString(bo.toByteArray(), Base64.NO_WRAP);
    }

    // ------------------------------------------------------------------ pages

    private WebView web(String url, Object bridge, String name) {
        WebView w = new WebView(this);
        WebSettings s = w.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(true);
        s.setTextZoom(100);
        w.setBackgroundColor(0xFF000000);
        w.setWebViewClient(new WebViewClient() {
            @Override public boolean onRenderProcessGone(WebView view, android.webkit.RenderProcessGoneDetail d) {
                view.reload();
                return true;
            }
        });
        w.setWebChromeClient(new WebChromeClient());
        w.setVerticalScrollBarEnabled(false);
        w.setHorizontalScrollBarEnabled(false);
        w.setOverScrollMode(View.OVER_SCROLL_NEVER);
        w.setFocusable(false);
        w.setFocusableInTouchMode(false);
        w.setLongClickable(false);
        w.setOnLongClickListener(new View.OnLongClickListener() { public boolean onLongClick(View v) { return true; } });
        w.addJavascriptInterface(bridge, name);
        w.loadUrl(url);
        return w;
    }

    // ---- the signed THE END cards (0.54): the panel's page keeps them (its localStorage) and hands them over ready to
    // draw (LinkBridge.saveCards); the launcher's SIGNED CARDS page reads them (Host.cards). One file, files/cards.json.
    private String cardsJson;       // null until read
    private int cardsCount;
    private final Object cardsLock = new Object();

    String cards() {
        synchronized (cardsLock) {
            if (cardsJson == null) setCards(readText(new File(getFilesDir(), "cards.json")));
            return cardsJson;
        }
    }
    int cardCount() { synchronized (cardsLock) { cards(); return cardsCount; } }
    /** Takes a list of cards; anything else counts as none. */
    private void setCards(String s) {
        try { cardsCount = new JSONArray(s).length(); cardsJson = s; }
        catch (Exception e) { cardsCount = 0; cardsJson = "[]"; }
    }
    void keepCards(String s) {
        synchronized (cardsLock) {
            if (s == null || s.equals(cards())) return;
            try { new JSONArray(s); } catch (Exception e) { return; }
            setCards(s);
            writeCards();   // failed: shown until the app closes; the page hands them over again
        }
        evalMenu("window.refresh&&refresh()");
    }
    private boolean writeCards() {
        File f = new File(getFilesDir(), "cards.json"), t = new File(getFilesDir(), "cards.json.tmp");
        try {
            FileOutputStream o = new FileOutputStream(t);
            try { o.write(cardsJson.getBytes("UTF-8")); } finally { o.close(); }
            if (t.renameTo(f)) return true;
        } catch (Exception e) { /* below */ }
        t.delete();
        return false;
    }
    /** SIGNED CARDS' DELETE (0.58): the card signed at that time out of the list and its file, for good. The panel's page
     *  keeps the cards too and hands them over each time it starts: it drops its copy now, and the times deleted are kept
     *  (pref cardsGone, LinkBridge.goneCards), so a copy it still had wouldn't bring the card back. */
    boolean dropCard(final long at) {
        synchronized (cardsLock) {
            String was = cards();
            try {
                JSONArray a = new JSONArray(was), left = new JSONArray(), gone = new JSONArray(goneCards());
                for (int i = 0; i < a.length(); i++) if (a.getJSONObject(i).optLong("at") != at) left.put(a.get(i));
                if (left.length() == a.length()) return false;
                setCards(left.toString());
                if (!writeCards()) { setCards(was); return false; }
                prefs.edit().putString("cardsGone", gone.put(at).toString()).apply();
            } catch (Exception e) { setCards(was); return false; }
        }
        evalLink("window.dropCard&&dropCard(" + at + ")");
        return true;
    }
    String goneCards() { return prefs.getString("cardsGone", "[]"); }
    private static String readText(File f) {
        try {
            byte[] b = new byte[(int) f.length()];
            java.io.DataInputStream in = new java.io.DataInputStream(new java.io.FileInputStream(f));
            try { in.readFully(b); } finally { in.close(); }
            return new String(b, "UTF-8");
        } catch (Exception e) { return "[]"; }
    }

    void evalMenu(final String js) { ui.post(new Runnable() { public void run() { menu.evaluateJavascript(js, null); } }); }
    void evalLink(final String js) { ui.post(new Runnable() { public void run() { link.evaluateJavascript(js, null); } }); }

    /** window.Host for the launcher and pause menu (assets/menu). */
    final class Host {
        @JavascriptInterface public String info() {
            try {
                JSONObject o = new JSONObject();
                o.put("version", VERSION);
                o.put("rom", romOk());
                o.put("romExact", prefs.getBoolean("romExact", false));
                int reg = Ds.region(romCode());
                o.put("romRegion", reg >= 0 ? Ds.REGION_NAMES[reg] : "");
                o.put("started", started);
                o.put("canContinue", new File(stateDir, "rom_" + SLOT_AUTO + ".dss").exists() && romOk());
                o.put("continueOld", stateOld(new File(stateDir, "rom_" + SLOT_AUTO + ".dss")));   // 0.37
                o.put("saveFile", saveJson());   // 0.37: SAVE FILE
                o.put("slots", slotsJson());
                o.put("screenMode", screenMode());
                if (wideRender()) o.put("wideShape", wideShape(wideFitNow()));   // 0.36: SCREEN LAYOUT: WIDE 16:9 / 3:2 / ...
                o.put("borderMode", borderMode());
                o.put("smooth", prefs.getBoolean("smooth", false));
                o.put("gfxCan", gfxCan());             // 0.66: GRAPHICS
                o.put("gfxSharp", prefs.getBoolean("gfxSharp", false));
                o.put("gfxLight", prefs.getBoolean("gfxLight", false));
                o.put("lookCan", Gfx.can() && !gfxDead);   // 0.66: SCREEN LOOK
                o.put("screen", Look.KEYS[lookNow()]);
                o.put("rewind", rewindOn());
                o.put("tabSize", tabSize());
                o.put("followKills", followKills());   // 0.34
                o.put("markHeld", markHeld());         // 0.34
                o.put("bossHelp", bossHelp());         // 0.38
                o.put("linkOn", linkOn());             // 0.60
                o.put("sisterPad", sisterPad());       // 0.60
                o.put("second", presentation != null);
                o.put("dominus", dominus());
                o.put("wideSingle", wideSingle());
                o.put("swap", swapped());
                o.put("ra", raJson());   // 0.28
                o.put("cards", cardCount());   // 0.54: SIGNED CARDS
                return o.toString();
            } catch (Exception e) { return "{}"; }
        }
        @JavascriptInterface public void pickRom() { ui.post(new Runnable() { public void run() { MainActivity.this.pickRom(); } }); }
        /** SAVE FILE (0.37): IMPORT (a file picker), EXPORT (a place to write it), PUT BACK the last one replaced. */
        @JavascriptInterface public void importSave() { ui.post(new Runnable() { public void run() { pickSave(); } }); }
        @JavascriptInterface public void exportSave() { ui.post(new Runnable() { public void run() { makeSave(); } }); }
        @JavascriptInterface public void putBackSave() { ui.post(new Runnable() { public void run() { MainActivity.this.putBackSave(); } }); }
        @JavascriptInterface public void start(final boolean cont) { ui.post(new Runnable() { public void run() { startGame(cont ? SLOT_AUTO : -1); } }); }
        @JavascriptInterface public void resume() { ui.post(new Runnable() { public void run() { if (started) closeMenu(); } }); }
        @JavascriptInterface public void save(final int n) { if (running) Native.stateSave(n); }
        @JavascriptInterface public void load(final int n) {
            ui.post(new Runnable() { public void run() {
                if (!new File(stateDir, "rom_" + n + ".dss").exists()) return;
                if (running) { Native.stateLoad(n); planLoaded(); closeMenu(); } else startGame(n);
            } });
        }
        @JavascriptInterface public boolean busy() { return Native.stateBusy(); }
        @JavascriptInterface public String thumb(int n) { return MainActivity.this.thumb(n); }
        @JavascriptInterface public void set(String k, boolean v) {
            prefs.edit().putBoolean(k, v).apply();
            ui.post(new Runnable() { public void run() { applySettings(); } });
        }
        @JavascriptInterface public void setInt(String k, int v) {
            SharedPreferences.Editor ed = prefs.edit().putInt(k, v);
            if ("screenMode".equals(k)) ed.putBoolean("swap", false);   // a mode picked in SETTINGS comes plain
            ed.apply();
            ui.post(new Runnable() { public void run() { applySettings(); } });
        }
        /** SCREEN LOOK (0.66): one of Look.KEYS. */
        @JavascriptInterface public void setScreen(String k) {
            prefs.edit().putString("screen", Look.KEYS[Look.of(k)]).apply();
            ui.post(new Runnable() { public void run() { applySettings(); } });
        }
        @JavascriptInterface public void panel() { ui.post(new Runnable() { public void run() { closeMenu(); setPanel(true); } }); }
        @JavascriptInterface public void quit() {
            ui.post(new Runnable() { public void run() { if (running) { Native.stateSave(SLOT_AUTO); Native.pause(false); Native.quit(); } } });
        }
        @JavascriptInterface public void exitApp() { ui.post(new Runnable() { public void run() { finish(); } }); }
        /** SETTINGS > CONTROLLER BUTTONS (0.21): the functions in order with their keys; wait for function i's
         *  next key (window.onRebind(i) when it's bound, onRebind(-1) when BACK cancels); stop waiting; the
         *  defaults back. */
        @JavascriptInterface public String binds() { return keys.describe(KEY_NAMER); }
        @JavascriptInterface public void rebind(int i) { if (i >= 0 && i < Keymap.ROWS) rebindTarget = i; }
        @JavascriptInterface public void cancelRebind() { rebindTarget = -1; }
        @JavascriptInterface public void resetBinds() {
            keys.defaults();
            prefs.edit().remove("keyBinds").remove("comboBinds").apply();
        }
        /** SETTINGS > RETROACHIEVEMENTS (0.28): on or off, LOG IN (a dialog of the app's own), LOG OUT. */
        @JavascriptInterface public void raOn(final boolean on) { ui.post(new Runnable() { public void run() { ra.setOn(on); } }); }
        @JavascriptInterface public void raLogin() { ui.post(new Runnable() { public void run() { showRaLogin(); } }); }
        @JavascriptInterface public void raLogout() { ui.post(new Runnable() { public void run() { ra.logout(); } }); }
        /** SIGNED CARDS (0.54): the signed THE END cards, newest first (app.js cardView), as JSON. */
        @JavascriptInterface public String cards() { return MainActivity.this.cards(); }
        /** Its DELETE (0.58): the card signed at that time (its `at`); false if it couldn't. */
        @JavascriptInterface public boolean dropCard(String at) {
            try { return MainActivity.this.dropCard(Long.parseLong(at)); } catch (NumberFormatException e) { return false; }
        }
        /** The ACHIEVEMENTS page (0.29): the loaded set's whole list as JSON (Ra.achievementsJson), or "null". */
        @JavascriptInterface public String raList() { return ra == null ? "null" : ra.achievementsJson(); }
    }

    /** window.Native for the Link page (assets/link). */
    final class LinkBridge {
        @JavascriptInterface public String ram(int addr, int len) {
            if (!running) return "";
            byte[] b = Native.ram(addr, len);
            StringBuilder s = new StringBuilder(b.length * 2);
            for (byte x : b) { s.append(Character.forDigit((x >> 4) & 15, 16)); s.append(Character.forDigit(x & 15, 16)); }
            return s.toString();
        }
        @JavascriptInterface public String rom(int off, int len) { return romB64(off, len); }
        @JavascriptInterface public boolean romReady() { return romOk(); }
        /** 0.60: never with the LINK panel off, so the page reads nothing then and asks for nothing. */
        @JavascriptInterface public boolean playing() { return running && !menuOpen && linkOn(); }
        @JavascriptInterface public boolean dual() { return true; }
        @JavascriptInterface public String version() { return VERSION; }
        @JavascriptInterface public void panel(final boolean open) { ui.post(new Runnable() { public void run() { if (linkOn()) setPanel(open); } }); }
        /** The page's smallest pixel scale: 3 in DOMINUS and the WIDE SINGLE SCREEN drawer (a 768-px column on
         *  the Duo's 1920 x 1080, ~400 ppi like its lower display, where the panel draws at 3x by width). */
        @JavascriptInterface public int minScale() { return oneDisplay() ? panelScale() : 0; }
        /** The game's status page instead of the panel (0.61): 0 no, 1 as it is, 2 smoothed (as the DS screens beside it). */
        @JavascriptInterface public int statusPage() { return !statusOn() ? 0 : game.smooth ? 2 : 1; }
        /** SCREEN LOOK (0.66) as the page opens; window.onScreen(k) when it changes. */
        @JavascriptInterface public String screen() { return Look.KEYS[lookNow()]; }
        /** The panel can't be shut (DOMINUS): no back button in its text box. */
        @JavascriptInterface public boolean fixed() { return dominus(); }
        /** SETTINGS > TAB SIZE (0.26): 0 NORMAL, 1 LARGE, 2 LARGER. */
        @JavascriptInterface public int tabSize() { return MainActivity.this.tabSize(); }
        /** SETTINGS > HIGHLIGHT LAST KILL (0.34): DROPS picks the enemy just killed. */
        @JavascriptInterface public boolean followKills() { return MainActivity.this.followKills(); }
        /** SETTINGS > HELD DROPS IN GREEN (0.34): DROPS shows drops you hold in green. */
        @JavascriptInterface public boolean markHeld() { return MainActivity.this.markHeld(); }
        /** BOSS HP (0.38): the bosses fought now, [{"id":138,"n":0,"hp":450,"max":600},...] (BossWatch.json), or []
         *  unless SETTINGS > BOSS HELP has the tips. */
        @JavascriptInterface public String boss() { return bossHelp() == BOSS_ALL && linkOn() ? bossJson : "[]"; }
        /** The BOSS page may open the panel itself as a fight starts: not where it's a drawer over the game (WIDE
         *  SINGLE SCREEN: an OSD says the tip is there instead). */
        @JavascriptInterface public boolean bossOpens() { return !wideSingle(); }
        /** The panel open now (0.38): a fight opening it shuts it again only if it opened it. */
        @JavascriptInterface public boolean panelOpen() { return panelOpen && linkOn(); }
        /** The panel is a drawer over the game, open (0.44, WIDE SINGLE SCREEN): THE END's SAVE shrinks it. */
        @JavascriptInterface public boolean panelOn() { return wideSingle() && panelOpen && linkOn(); }
        /** THE END's small box (0.44): on after SAVE, off when it's tapped or the card closes. */
        @JavascriptInterface public void panelCompact(final boolean on) { ui.post(new Runnable() { public void run() { setPanelCompact(on); } }); }
        /** THE END's signing pad (0.57): the panel over its whole display while it's up. */
        @JavascriptInterface public void panelFull(final boolean on) { ui.post(new Runnable() { public void run() { setPanelFull(on); } }); }
        /** THE END's signed cards (0.54), for the launcher's SIGNED CARDS; there, the page has no THE END tab. */
        @JavascriptInterface public void saveCards(String json) { keepCards(json); }
        /** The ones the app has: the page adds its own to them before saveCards. */
        @JavascriptInterface public String signedCards() { return cards(); }
        /** The times of those deleted in SIGNED CARDS (0.58): the page drops its copies. */
        @JavascriptInterface public String goneCards() { return MainActivity.this.goneCards(); }
        /** THE END card's mark (0.16): a DEV option was on in this game. Always false in the release. */
        @JavascriptInterface public boolean devUsed() { return devUsed; }
        /** The other modes' run (0.56), as RunWatch has it (RunWatch.json), or null in the main game. */
        @JavascriptInterface public String run() { synchronized (run) { return run.json(); } }
        /** A pad with a right stick is there (and SISTERS ON CONTROLLER is on, 0.60): RUN says how it plays the Sisters. */
        @JavascriptInterface public boolean rightStick() { return sisterPad() && MainActivity.this.rightStick(); }
        /** PLANNER (0.47): the target's count, as the app counts it on the frames (TargetWatch). */
        @JavascriptInterface public String plan() { return planJson(); }
        /** PLANNER: a new target (its count from 0; over the game at once), from TRACK on DROPS' enemy page, or none
         *  (STOP); JSON as planSetNow takes it. */
        @JavascriptInterface public void planSet(final String json) { ui.post(new Runnable() { public void run() { planSetNow(json); } }); }
        /** PLANNER's RESET: the count from 0, what you hold now the start. */
        @JavascriptInterface public void planReset() {
            ui.post(new Runnable() { public void run() { synchronized (plan) { plan.reset(); } planSave(); planPush(); } });
        }
        /** PLANNER: the target's name and odds at your LCK now, for the pin, as they change (a ring, LCK going up). */
        @JavascriptInterface public void planInfo(final String name, final String odds) {
            ui.post(new Runnable() { public void run() {
                if (name.equals(planName) && odds.equals(planOdds)) return;
                synchronized (plan) { if (plan.g < 0) return; }
                planName = name; planOdds = odds; planSave(); planPush();
            } });
        }
    }

    /** Set by the DEV build only (tools/make_dev_app.py): GOD or PHASE on at any time since the game started. */
    boolean devUsed;

    // ------------------------------------------------------------------ RetroAchievements (0.28, softcore only)

    /** Ra.java drives native/ra.c: the login, the set at each game, the network, the messages. */
    Ra ra;
    /** The Activity is in front (rc_client's pings and retries run from raTick while not in play). */
    boolean resumed;
    static final String RA_USA_HINT = "RetroAchievements has Portrait of Ruin's set for the Europe ROM only: "
            + "CHANGE ROM to a Europe one to earn them.";

    /** The ROM in play: its release and its file, so a set isn't fetched again for the same ROM. */
    String romKey() { return romCode() + ":" + romFile.length() + ":" + romFile.lastModified(); }

    final Ra.Core raCore = new Ra.Core() {
        public boolean init() { return Native.raInit(); }
        public void login(byte[] u, byte[] s, boolean token) { Native.raLogin(u, s, token); }
        public void logout() { Native.raLogout(); }
        public void load(String rom) { Native.raLoad(rom); }
        public void unload() { Native.raUnload(); }
        public void reset() { Native.raReset(); }
        public void idle() { Native.raIdle(); }
        public String[] next(int ms) { return Native.raNext(ms); }
        public void reply(int id, int status, byte[] body) { Native.raReply(id, status, body); }
        public byte[] poll() { return Native.raPoll(); }
        public byte[] user() { return Native.raUser(); }
        public byte[] game() { return Native.raGame(); }
        public byte[] list() { return Native.raList(); }
        public String agentClause() { return Native.raUserAgent(); }
    };

    final Ra.Store raStore = new Ra.Store() {
        public boolean flag(String k) { return prefs.getBoolean(k, false); }
        public void flag(String k, boolean v) { prefs.edit().putBoolean(k, v).apply(); }
        public String str(String k) { return prefs.getString(k, null); }
        public void str(String k, String v) {
            if (v == null) prefs.edit().remove(k).apply(); else prefs.edit().putString(k, v).apply();
        }
    };

    final Ra.Ui raUi = new Ra.Ui() {
        /** Cards over the game: only while a game runs (the menu says the rest). */
        public void card(String head, String title, String desc, String image) {
            if (running) game.showCard(head, title, desc, image);
        }
        public void say(String m) { evalMenu("window.say&&say(" + JSONObject.quote(m) + ")"); }
        public void refresh() { evalMenu("window.refresh&&refresh()"); }
    };

    /** Once a second: rc_client's pings and retries while no frames run (the menu, paused, no game). */
    final Runnable raTick = new Runnable() { public void run() {
        if (!(running && !menuOpen && resumed)) ra.idle();
        ui.postDelayed(this, 1000);
    } };

    android.app.AlertDialog raDialog;

    /** SETTINGS > RETROACHIEVEMENTS > LOG IN: the player's RetroAchievements.org name and password, typed here (the
     *  password field never reaches the menu page). The password goes to Ra.login once and the field is cleared. */
    void showRaLogin() {
        if (raDialog != null) return;
        float dp = getResources().getDisplayMetrics().density;
        int pad = (int) (20 * dp);
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(pad, pad / 2, pad, 0);
        android.widget.TextView note = new android.widget.TextView(this);
        note.setText("Your RetroAchievements.org account. The password is sent once, to retroachievements.org, and "
                + "not kept: the app keeps the login token it gets back. Softcore only.");
        note.setPadding(0, 0, 0, pad / 2);
        final android.widget.EditText name = new android.widget.EditText(this);
        name.setHint("User name");
        name.setSingleLine(true);
        name.setInputType(android.text.InputType.TYPE_CLASS_TEXT | android.text.InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS);
        name.setAutofillHints(View.AUTOFILL_HINT_USERNAME);
        name.setText(ra.savedName());
        final android.widget.EditText pass = new android.widget.EditText(this);
        pass.setHint("Password");
        pass.setSingleLine(true);
        pass.setInputType(android.text.InputType.TYPE_CLASS_TEXT | android.text.InputType.TYPE_TEXT_VARIATION_PASSWORD);
        pass.setAutofillHints(View.AUTOFILL_HINT_PASSWORD);
        box.addView(note);
        box.addView(name);
        box.addView(pass);
        final android.app.AlertDialog d = new android.app.AlertDialog.Builder(this,
                android.R.style.Theme_DeviceDefault_Dialog_Alert)
                .setTitle("RetroAchievements")
                .setView(box)
                .setPositiveButton("Log in", null)
                .setNegativeButton("Cancel", null)
                .create();
        d.setOnShowListener(new android.content.DialogInterface.OnShowListener() {
            public void onShow(android.content.DialogInterface di) {
                d.getButton(android.app.AlertDialog.BUTTON_POSITIVE).setOnClickListener(new View.OnClickListener() {
                    public void onClick(View v) {
                        String n = name.getText().toString().trim();
                        android.text.Editable e = pass.getText();
                        if (n.isEmpty() || e.length() == 0) return;
                        char[] pw = new char[e.length()];
                        e.getChars(0, e.length(), pw, 0);
                        e.clear();
                        ra.login(n, pw);   // wipes pw
                        d.dismiss();
                    }
                });
                (name.length() == 0 ? name : pass).requestFocus();
            }
        });
        d.setOnDismissListener(new android.content.DialogInterface.OnDismissListener() {
            public void onDismiss(android.content.DialogInterface di) {
                pass.getText().clear();
                raDialog = null;
                immersive();
            }
        });
        d.getWindow().setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_STATE_VISIBLE);
        raDialog = d;
        d.show();
    }

    /** The menu's view of RetroAchievements (Host.info's "ra"). */
    JSONObject raJson() throws Exception {
        JSONObject r = new JSONObject();
        if (ra == null) return r;
        r.put("on", ra.on());
        String[] u = ra.userInfo();
        r.put("user", u != null ? u[0] : "");
        r.put("points", u != null ? u[1] : "");
        r.put("saved", ra.savedName());
        r.put("state", ra.user == Ra.USER_LOGGING_IN ? "busy" : ra.user == Ra.USER_FAILED ? "failed"
                : ra.user == Ra.USER_IN ? "in" : "none");
        r.put("err", ra.userErr);
        String[] g = ra.gameInfo();
        if (g != null) { r.put("game", g[0]); r.put("unlocked", g[1]); r.put("total", g[2]); }
        r.put("loading", ra.game == Ra.GAME_LOADING);
        r.put("noSet", ra.game == Ra.GAME_NO_SET);
        r.put("gameErr", ra.game == Ra.GAME_FAILED ? ra.gameErr : "");
        return r;
    }
}
