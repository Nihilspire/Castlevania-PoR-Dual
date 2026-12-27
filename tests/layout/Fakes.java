package com.jack.pordual;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;

/* Just enough of Android's views, by name, for MainActivity's layout code (mkharness.py) to run on the PC's JVM: a tree of
   views with rectangles, visibility and order. No drawing. */

class Context {}

class View {
    static final int VISIBLE = 0, INVISIBLE = 4, GONE = 8;
    String name = "";
    int l, t, r, b, mw, mh, vis = VISIBLE;
    ViewGroup parent;
    Runnable sized;
    static int nameless;

    View(Context c) {}
    int getWidth() { return r - l; }
    int getHeight() { return b - t; }
    int getMeasuredWidth() { return mw; }
    int getMeasuredHeight() { return mh; }
    void setMeasuredDimension(int w, int h) { mw = w; mh = h; }
    int getVisibility() { return vis; }
    void setVisibility(int v) { vis = v; }
    ViewGroup getParent() { return parent; }
    void requestLayout() { Base.act.dirty = true; }
    void invalidate() {}
    void setBackgroundColor(int c) {}
    void measure(int ws, int hs) { onMeasure(ws, hs); }
    void onMeasure(int ws, int hs) { setMeasuredDimension(MeasureSpec.getSize(ws), MeasureSpec.getSize(hs)); }
    void onLayout(boolean changed, int l, int t, int r, int b) {}
    void layout(int nl, int nt, int nr, int nb) {
        boolean size = nr - nl != r - l || nb - nt != b - t;
        l = nl; t = nt; r = nr; b = nb;
        onLayout(size, l, t, r, b);
        if (size && sized != null) sized.run();
    }

    static final class MeasureSpec {
        static final int EXACTLY = 1 << 30;
        static int makeMeasureSpec(int s, int m) { return s; }
        static int getSize(int s) { return s; }
    }
}

class ViewGroup extends View {
    final List<View> kids = new ArrayList<View>();
    ViewGroup(Context c) { super(c); }
    int getChildCount() { return kids.size(); }
    View getChildAt(int i) { return kids.get(i); }
    int indexOfChild(View v) { return kids.indexOf(v); }
    void addView(View v) { addView(v, kids.size()); }
    void addView(View v, int at) {
        if (v.parent != null) throw new IllegalStateException(v.name + " already has a parent");
        kids.add(at, v); v.parent = this; requestLayout();
    }
    void removeView(View v) { if (kids.remove(v)) { v.parent = null; requestLayout(); } }
}

class FrameLayout extends ViewGroup { FrameLayout(Context c) { super(c); } }
class WebView extends View { WebView(Context c) { super(c); } }
class ScreenView extends View { int frame; boolean solid; ScreenView(Context c) { super(c); } }
class TabView extends View {
    float dens;
    TabView(Context c) { super(c); }
    void place(int x, int h) { int[] q = TabBox.place(x, h, dens); layout(q[0], q[1], q[2], q[3]); }
}

class Prefs {
    final Map<String, Object> m = new HashMap<String, Object>();
    boolean contains(String k) { return m.containsKey(k); }
    int getInt(String k, int d) { return m.containsKey(k) ? (Integer) m.get(k) : d; }
    boolean getBoolean(String k, boolean d) { return m.containsKey(k) ? (Boolean) m.get(k) : d; }
    Prefs edit() { return this; }
    Prefs putInt(String k, int v) { m.put(k, v); return this; }
    Prefs putBoolean(String k, boolean v) { m.put(k, v); return this; }
    void apply() {}
}

/** The status page's own code is tests/status'; here only whether it has one to show (0.61). */
final class StatusPage { boolean shown; }

/** The core's calls the layout makes. */
final class Native {
    static int wide = -1;
    static void wide(int e, int on) { wide = e; }
    static void pause(boolean p) {}
}

/** MainActivity's fields and the calls that leave the layout code. */
class Base extends Context {
    static Act act;
    final Prefs prefs = new Prefs();
    ScreenView game = new ScreenView(this), map = new ScreenView(this);
    WebView menu = new WebView(this), link = new WebView(this);
    TabView tab = new TabView(this);
    Act.Pane topPane, lowPane;
    Object presentation;
    boolean started, running, menuOpen = true, panelOpen, dirty;
    float panelT;
    int keyBits, rebindTarget;
    boolean comboHeld, rwKey, rwCombo;
    final HashSet<Integer> comboDown = new HashSet<Integer>();
    int dw, dh, sw, sh;                  // the main display, the second one (0: none)
    final List<String> said = new ArrayList<String>();
    final Ra ra = new Ra();

    static final class Ra { void resumed() {} }
    static final class Size { void getRealSize(android.graphics.Point p) { p.x = act.dw; p.y = act.dh; } Size getDefaultDisplay() { return this; } }
    Size getWindowManager() { return new Size(); }
    Object secondDisplay() { return sw > 0 ? this : null; }
    void evalLink(String s) { said.add(s); }
    void evalMenu(String s) {}
    void holdRewind() {}
}
