package com.jack.pordual;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Rect;
import android.graphics.RectF;
import android.view.MotionEvent;
import android.view.View;

import java.nio.IntBuffer;

/** One DS screen drawn as large as fits, in its own shape (no stretch), on black.
 *  The play screen may be wide (256 + 2*extra); touches on its middle 256 go to the DS. */
final class ScreenView extends View {
    interface Touch { void touch(boolean down, int x, int y); }

    private Bitmap bmp;
    private int srcW, srcH = 192;
    private final Paint paint = new Paint();
    private final Rect src = new Rect();
    private final RectF dst = new RectF();
    Touch touch;
    /** Extra pixels each side in the picture (the middle 256 are the DS screen). */
    int extra;
    /** At a room's end the picture is drawn from a view moved this far right:
     *  picture column x is DS screen column x - extra + shift. */
    int shift;
    /** 0.48: how far the HUD moved in the picture (0 or less), to sit at its left edge: in the HUD's corner (DS rows
     *  0-33, columns 0-191) picture column x is DS screen column x - extra - hud. */
    int hud;
    static final int HUD_ROWS = 34, HUD_COLS = 192;   // the core's gpu2d/wide.h POR_HUD_ROWS / POR_HUD_COLS
    boolean smooth;
    /** 0.60: this screen is the drawer (MainActivity.sideScreen): a gilt edge this many px wide round the picture, and
     *  every touch on it stays here, never going on to the game under it. */
    int frame;
    boolean solid;
    private final Paint frameLine = new Paint();
    /** A short message over the top of the picture for 1.5 s (0.23: the combos, quick save and load, fast forward). */
    private volatile String osd = "";
    private volatile long osdUntil;
    private final Paint osdText = new Paint(Paint.ANTI_ALIAS_FLAG), osdBox = new Paint();

    ScreenView(Context c) {
        super(c);
        setBackgroundColor(0xFF000000);
        paint.setFilterBitmap(false);
        setDefaultFocusHighlightEnabled(false);
        osdText.setColor(0xFFE8C15A);              // the launcher's gold
        osdText.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);
        osdText.setLetterSpacing(0.08f);
        osdBox.setColor(0xC00A0920);               // the launcher's night blue
    }

    void showOsd(String text) {
        osd = text;
        osdUntil = android.os.SystemClock.uptimeMillis() + 1500;
        postInvalidate();
        postInvalidateDelayed(1550);               // gone even while no frame comes (paused)
    }

    private void drawOsd(Canvas c) {
        String t = osd;
        if (t.isEmpty() || android.os.SystemClock.uptimeMillis() >= osdUntil || dst.height() <= 0) return;
        float px = dst.height() / 192f;            // one DS pixel
        osdText.setTextSize(11 * px);
        float tw = osdText.measureText(t), pad = 6 * px;
        // below the boss bars when there are two or three (0.38), and below PLANNER's pin (0.47)
        float cx = (dst.left + dst.right) / 2f, top = dst.top + BossBars.osdTop(bossBars.size(), pin != null) * px;
        c.drawRect(cx - tw / 2f - pad, top, cx + tw / 2f + pad, top + 19 * px, osdBox);
        c.drawText(t, cx - tw / 2f, top + 14 * px, osdText);
    }

    // RetroAchievements' cards (0.28): an unlock, the set loaded, offline and back, one at a time for CARD_MS at the
    // foot of the picture: a small heading, the title in gold, the description under it (up to three lines).
    static final long CARD_MS = 4500;
    private final java.util.ArrayDeque<String[]> cards = new java.util.ArrayDeque<String[]>();
    private String[] card;
    private long cardUntil;
    private final Paint cardHead = new Paint(Paint.ANTI_ALIAS_FLAG), cardTitle = new Paint(Paint.ANTI_ALIAS_FLAG),
            cardText = new Paint(Paint.ANTI_ALIAS_FLAG), cardEdge = new Paint();
    {
        cardHead.setColor(0xFFB4A6FF);             // the launcher's lilac
        cardHead.setLetterSpacing(0.08f);
        cardTitle.setColor(0xFFE8C15A);            // its gold
        cardTitle.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);
        cardText.setColor(0xFFF2F0FF);
        cardEdge.setColor(0xFFE8C15A);
        cardEdge.setStyle(Paint.Style.STROKE);
    }

    /** image (0.29): a picture file (an RA badge or the game's icon, kept by Ra) drawn at the card's left, or null. */
    void showCard(String head, String title, String desc, String image) {
        synchronized (cards) { if (cards.size() < 8) cards.add(new String[] { head, title, desc, image }); }
        postInvalidate();
    }

    /** Words to lines no wider than w (a word wider than a line is cut), at most max lines, the last with "...". */
    static java.util.List<String> wrap(Paint p, String s, float w, int max) {
        java.util.List<String> out = new java.util.ArrayList<String>();
        String line = "";
        for (String word : s.trim().split("\\s+")) {
            if (word.isEmpty()) continue;
            String t = line.isEmpty() ? word : line + " " + word;
            if (p.measureText(t) <= w) { line = t; continue; }
            if (!line.isEmpty()) out.add(line);
            line = word;
            while (p.measureText(line) > w && line.length() > 1) {   // one word too long for a line
                int n = p.breakText(line, true, w, null);
                n = Math.max(1, n);
                out.add(line.substring(0, n));
                line = line.substring(n);
            }
        }
        if (!line.isEmpty()) out.add(line);
        if (out.size() > max) {
            java.util.List<String> cut = new java.util.ArrayList<String>(out.subList(0, max));
            String last = cut.get(max - 1);
            while (!last.isEmpty() && p.measureText(last + "...") > w) last = last.substring(0, last.length() - 1);
            cut.set(max - 1, last.trim() + "...");
            return cut;
        }
        return out;
    }

    private void drawCard(Canvas c) {
        long now = android.os.SystemClock.uptimeMillis();
        if (card == null || now >= cardUntil) {
            synchronized (cards) { card = cards.poll(); }
            if (cardImg != null) { cardImg.recycle(); cardImg = null; }
            if (card == null) return;
            cardUntil = now + CARD_MS;
            if (card[3] != null) {   // decoded once per card; a file that won't decode: no picture
                try { cardImg = android.graphics.BitmapFactory.decodeFile(card[3]); } catch (Throwable e) { cardImg = null; }
            }
        }
        postInvalidateDelayed(cardUntil - now + 20);   // gone (or the next one up) even while no frame comes
        float px = dst.height() / 192f;                // one DS pixel
        if (px <= 0) return;
        cardHead.setTextSize(7 * px);
        cardTitle.setTextSize(10 * px);
        cardText.setTextSize(8 * px);
        float pad = 6 * px, w = Math.min(dst.width() - 16 * px, 236 * px);
        float img = cardImg != null ? 32 * px : 0, gap = cardImg != null ? pad : 0;   // RA's badges are 64 px
        float inner = w - 2 * pad - img - gap;
        java.util.List<String> head = wrap(cardHead, card[0], inner, 1);
        java.util.List<String> title = wrap(cardTitle, card[1], inner, 2);
        java.util.List<String> desc = wrap(cardText, card[2], inner, 3);
        float th = head.size() * 9 * px + title.size() * 12 * px + desc.size() * 10 * px;
        float h = pad * 2 + Math.max(th, img);
        float left = (dst.left + dst.right) / 2f - w / 2f, bottom = dst.bottom - 8 * px, top = bottom - h;
        c.drawRect(left, top, left + w, bottom, osdBox);
        cardEdge.setStrokeWidth(Math.max(1f, px * 0.75f));
        c.drawRect(left, top, left + w, bottom, cardEdge);
        if (cardImg != null) {
            cardImgAt.set(left + pad, top + pad, left + pad + img, top + pad + img);
            c.drawBitmap(cardImg, null, cardImgAt, cardImgPaint);
        }
        float x = left + pad + img + gap, y = top + pad;
        for (String s : head) { c.drawText(s, x, y + 7 * px, cardHead); y += 9 * px; }
        for (String s : title) { c.drawText(s, x, y + 10 * px, cardTitle); y += 12 * px; }
        for (String s : desc) { c.drawText(s, x, y + 8 * px, cardText); y += 10 * px; }
    }

    private Bitmap cardImg;
    private final android.graphics.RectF cardImgAt = new android.graphics.RectF();
    private final Paint cardImgPaint = new Paint(Paint.FILTER_BITMAP_FLAG | Paint.ANTI_ALIAS_FLAG);

    // BOSS HP (0.38; the hint on how to beat each boss is the panel's, app.js
    // "BOSS"): a bar for each boss in the fight (BossWatch), at the top right of the picture in the game's HUD row,
    // right of the partner's portrait (DS x 184 on), stacked when there are two or three. How they come and go is
    // BossBars' (plain Java, tested on the PC); this draws them. The game's own HUD isn't touched: they're drawn over
    // the picture, like the OSD and the cards.
    private final BossBars bossBars = new BossBars();
    private final Paint bossName = new Paint(Paint.ANTI_ALIAS_FLAG), bossNum = new Paint(Paint.ANTI_ALIAS_FLAG),
            bossFill = new Paint(), bossEdge = new Paint(), bossBox = new Paint();
    {
        bossName.setColor(0xFFE8C15A);            // the launcher's gold
        bossName.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);
        bossName.setLetterSpacing(0.06f);
        bossNum.setColor(0xFFF2F0FF);
        bossNum.setTextAlign(Paint.Align.RIGHT);
        bossEdge.setColor(0xFFE8C15A);
        bossEdge.setStyle(Paint.Style.STROKE);
        bossBox.setColor(0xC00A0920);             // the launcher's night blue, as the OSD
    }

    /** This reading's bosses (BossWatch: a key each, HP, full HP, names), or nulls for none. UI thread. */
    void setBosses(int[] keys, int[] hp, int[] max, String[] names) {
        bossBars.set(keys, hp, max, names, android.os.SystemClock.uptimeMillis());
        if (!bossBars.isEmpty()) postInvalidateDelayed(40);   // the animations run on while no frame comes (paused)
    }

    private void drawBosses(Canvas c) {
        long now = android.os.SystemClock.uptimeMillis();
        bossBars.tick(now);
        if (bossBars.isEmpty()) return;
        float px = dst.height() / 192f;                // one DS pixel
        if (px <= 0) return;
        postInvalidateDelayed(40);
        float[] lr = BossBars.across(dst.width() / px);
        float left = dst.left + lr[0] * px, right = dst.left + lr[1] * px;
        float rowH = BossBars.ROW * px, gap = BossBars.GAP * px, pad = 3 * px;
        bossName.setTextSize(7 * px);
        bossNum.setTextSize(7 * px);
        bossEdge.setStrokeWidth(Math.max(1f, px * 0.75f));
        int row = 0;
        for (BossBars.Bar b : bossBars.bars) {
            float a = b.alpha(now);
            float top = dst.top + BossBars.TOP * px + row * (rowH + gap), bottom = top + rowH;
            row++;
            if (a <= 0f) continue;
            int al = (int) (a * 255);
            bossBox.setAlpha((int) (a * 0xC0));
            c.drawRect(left, top, right, bottom, bossBox);
            bossEdge.setAlpha(al);
            c.drawRect(left, top, right, bottom, bossEdge);
            // the name and the HP (DEFEATED at 0) on one line where both fit; in a narrow corner (4:3 has 68 DS px)
            // the HP goes beside the bar instead
            String num = b.label();
            float numW = bossNum.measureText(num), inner = right - left - 2 * pad;
            boolean tight = bossName.measureText(b.name) + 4 * px + numW > inner;
            String nm = b.name;
            float room = tight ? inner : inner - numW - 4 * px;
            while (nm.length() > 1 && bossName.measureText(nm) > room) nm = nm.substring(0, nm.length() - 1);
            bossName.setAlpha(al); bossNum.setAlpha(al);
            c.drawText(nm, left + pad, top + 8 * px, bossName);
            c.drawText(num, right - pad, top + (tight ? 15 : 8) * px, bossNum);
            // the bar: a dark track, the pale stretch just lost, the HP in red with a lighter top line
            float bl = left + pad, br = right - pad - (tight ? numW + 3 * px : 0), bt = top + 11 * px, bb = top + 14 * px;
            float w = br - bl, hpX = bl + w * b.hpShare(now), trX = bl + w * b.trailShare(now);
            bossFill.setColor(0xFF2A0A12); bossFill.setAlpha(al);
            c.drawRect(bl, bt, br, bb, bossFill);
            if (trX > hpX) { bossFill.setColor(0xFFF0D8A0); bossFill.setAlpha(al); c.drawRect(hpX, bt, trX, bb, bossFill); }
            bossFill.setColor(0xFFD83C3C); bossFill.setAlpha(al);
            c.drawRect(bl, bt, hpX, bb, bossFill);
            bossFill.setColor(0xFFF47A6A); bossFill.setAlpha(al);
            c.drawRect(bl, bt, hpX, bt + px, bossFill);
        }
    }

    // PLANNER's pin (0.47, from Order of Ecclesia Dual 0.18: the target stays in sight over the game while the panel is
    // shut): the target picked from a drop on DROPS, over the game in the boss bars' column at the top right (right
    // of the partner's portrait), lilac-edged where a bar is gold; two lines: its name and how many you hold, then the
    // kills since it was picked and the odds (or GOT ONE AFTER n KILLS in green). In a fight it sits under the bars and
    // slides with them as they pop up and fade (BossBars.pinTop). MainActivity hands the lines over as they change
    // (TargetWatch); null: no target (0.47-0.51 also when not pinned; since 0.52 every target is shown).
    private volatile String[] pin;
    private volatile boolean pinHeld, pinGot;
    private final Paint pinName = new Paint(Paint.ANTI_ALIAS_FLAG), pinText = new Paint(Paint.ANTI_ALIAS_FLAG),
            pinRight = new Paint(Paint.ANTI_ALIAS_FLAG), pinEdge = new Paint();
    {
        pinName.setColor(0xFFE8C15A);             // the launcher's gold
        pinName.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);
        pinName.setLetterSpacing(0.04f);
        pinRight.setTextAlign(Paint.Align.RIGHT);
        pinEdge.setColor(0xFFB4A6FF);             // the launcher's lilac: not a boss bar's gold
        pinEdge.setStyle(Paint.Style.STROKE);
    }

    /** {name, held, kills line, odds} or null; held: any held (green); got: a copy came since it was picked. UI thread. */
    void setPin(String[] lines, boolean held, boolean got) {
        pin = lines;
        pinHeld = held;
        pinGot = got;
        invalidate();
    }

    private final Paint pinBox = new Paint();
    { pinBox.setColor(0xC00A0920); }              // the launcher's night blue, as the bars' boxes

    private void drawPin(Canvas c) {
        String[] p = pin;
        if (p == null) return;
        float px = dst.height() / 192f;                // one DS pixel
        if (px <= 0) return;
        float[] lr = BossBars.across(dst.width() / px);
        float left = dst.left + lr[0] * px, right = dst.left + lr[1] * px, pad = 3 * px;
        float top = dst.top + bossBars.pinTop(android.os.SystemClock.uptimeMillis()) * px, bottom = top + BossBars.PIN * px;
        c.drawRect(left, top, right, bottom, pinBox);
        pinEdge.setStrokeWidth(Math.max(1f, px * 0.75f));
        c.drawRect(left, top, right, bottom, pinEdge);
        pinName.setTextSize(7 * px);
        pinText.setTextSize(7 * px);
        pinRight.setTextSize(7 * px);
        float inner = right - left - 2 * pad;
        // line 1: the name, how many you hold at the right
        pinRight.setColor(pinHeld ? 0xFF78D888 : 0xFF7880A0);
        float hw = pinRight.measureText(p[1]);
        c.drawText(fit(pinName, p[0], inner - hw - 4 * px), left + pad, top + 8 * px, pinName);
        c.drawText(p[1], right - pad, top + 8 * px, pinRight);
        // line 2: the kills (GOT ONE AFTER n KILLS in green), the odds at the right where they fit (not in 4:3's
        // 68-px column)
        pinText.setColor(pinGot ? 0xFF78D888 : 0xFFF2F0FF);
        pinRight.setColor(0xFFB8C4E0);
        float kw = pinText.measureText(p[2]), ow = pinRight.measureText(p[3]);
        boolean both = !pinGot && p[3].length() > 0 && kw + 6 * px + ow <= inner;
        c.drawText(fit(pinText, p[2], inner), left + pad, top + 17 * px, pinText);
        if (both) c.drawText(p[3], right - pad, top + 17 * px, pinRight);
    }

    /** s cut to w with "..", for a narrow corner. */
    private static String fit(Paint p, String s, float w) {
        if (p.measureText(s) <= w) return s;
        while (s.length() > 1 && p.measureText(s + "..") > w) s = s.substring(0, s.length() - 1);
        return s + "..";
    }

    // The Sisters' cursor (0.56, SisterCursor): a ring with four ticks at the point the right stick moves, on a dark edge so
    // it shows on any room: gold for Stella, ice blue for Loretta; closed in on a dot while R touches there. It stands
    // where that point of the room is in the picture (at a room's end the room moves, `shift`).
    private float curA, curX, curY;
    private int curLead;
    private boolean curDown;
    private final Paint curPaint = new Paint(Paint.ANTI_ALIAS_FLAG);

    /** a: 0 not drawn to 1; x, y: the DS point. UI thread; the frame after it draws. */
    void setCursor(float a, float x, float y, int lead, boolean down) {
        curA = a; curX = x; curY = y; curLead = lead; curDown = down;
    }

    private void drawCursor(Canvas c) {
        float px = dst.height() / 192f;                // one DS pixel
        if (curA <= 0 || px <= 0) return;
        float cx = dst.left + (curX + extra - shift + 0.5f) * px, cy = dst.top + (curY + 0.5f) * px;
        if (curved()) {
            Look.seen((cx - dst.left) / dst.width(), (cy - dst.top) / dst.height(), bent);
            cx = dst.left + bent[0] * dst.width(); cy = dst.top + bent[1] * dst.height();
        }
        float r = (curDown ? 4f : 6f) * px;
        for (int pass = 0; pass < 2; pass++) {         // the dark edge, then the colour on it
            curPaint.setColor(pass == 0 ? 0xFF0A0920 : curLead == SisterCursor.LORETTA ? 0xFF8CD8FF : 0xFFE8C15A);
            curPaint.setAlpha((int) (curA * (pass == 0 ? 200 : 255)));
            curPaint.setStyle(Paint.Style.STROKE);
            curPaint.setStrokeWidth((pass == 0 ? 2.6f : 1.2f) * px);
            c.drawCircle(cx, cy, r, curPaint);
            for (int i = 0; i < 4; i++) {
                float dx = i == 0 ? 1 : i == 1 ? -1 : 0, dy = i == 2 ? 1 : i == 3 ? -1 : 0, e = pass == 0 ? 0.7f * px : 0;
                c.drawLine(cx + dx * (r + px - e), cy + dy * (r + px - e), cx + dx * (r + 4 * px + e), cy + dy * (r + 4 * px + e), curPaint);
            }
            curPaint.setStyle(Paint.Style.FILL);
            c.drawCircle(cx, cy, ((curDown ? 1.8f : 1f) + (pass == 0 ? 0.7f : 0)) * px, curPaint);
        }
    }

    /** Copies w*192 RGBA pixels (0xAABBGGRR) in. UI thread. */
    void set(int[] px, int w) {
        if (bmp == null || srcW != w) {
            bmp = Bitmap.createBitmap(w, 192, Bitmap.Config.ARGB_8888);
            srcW = w;
            requestLayout();
        }
        bmp.copyPixelsFromBuffer(IntBuffer.wrap(px, 0, w * 192));
        invalidate();
    }

    // 0.66: the picture drawn by Gfx (the graphics modes, SCREEN LOOK), in place of the core's while it's of the same
    // width. The last two stay open: the frame being put on screen may still read them.
    private Gfx.Shot shot, was, was2;
    private final Paint shotPaint = new Paint(Paint.FILTER_BITMAP_FLAG), pxPaint = new Paint();
    private final Rect whole = new Rect();
    private final float[] bent = new float[2];
    /** UI thread. A new one, or null for the core's own picture; gives back one that's done with, or null. */
    Gfx.Shot shot(Gfx.Shot s) {
        Gfx.Shot done = was2;
        was2 = was; was = shot; shot = s;
        invalidate();
        return done;
    }
    boolean hasShot() { return shot != null || was != null || was2 != null; }
    int picW() { place(); return Math.round(dst.width()); }
    int picH() { place(); return Math.round(dst.height()); }
    private boolean shotOn() { return shot != null && shot.pw == srcW; }
    /** SCREEN LOOK: CRT CURVED is what's seen: a touch's place in the picture, the cursor's on the glass. */
    private boolean curved() { return shotOn() && shot.look == Look.CRT; }

    private void place() {
        int vw = getWidth() - 2 * frame, vh = getHeight() - 2 * frame;
        if (srcW == 0 || vw <= 0 || vh <= 0) return;
        float s = Math.min(vw / (float) srcW, vh / (float) srcH);
        float w = srcW * s, h = srcH * s;
        dst.set((vw - w) / 2f, (vh - h) / 2f, (vw + w) / 2f, (vh + h) / 2f);
        dst.offset(frame, frame);
        src.set(0, 0, srcW, srcH);
    }

    @Override protected void onDraw(Canvas c) {
        if (bmp == null) return;
        place();
        paint.setFilterBitmap(smooth);
        if (!shotOn()) c.drawBitmap(bmp, src, dst, paint);
        else if (shot.look == 0) c.drawBitmap(shot.bmp, null, dst, shotPaint);
        else {                                         // a look's pattern: its pixels on the screen's own, one to one
            int l = Math.round(dst.left), t = Math.round(dst.top);
            whole.set(l, t, l + shot.bmp.getWidth(), t + shot.bmp.getHeight());
            boolean same = Math.abs(whole.width() - dst.width()) < 1.5f && Math.abs(whole.height() - dst.height()) < 1.5f;
            if (same) c.drawBitmap(shot.bmp, null, whole, pxPaint); else c.drawBitmap(shot.bmp, null, dst, shotPaint);
        }
        if (frame > 0) {                               // the pull tab's gold outside, its darker line inside
            float a = Math.max(1f, frame * 0.6f), b = frame - a;
            frameLine.setStyle(Paint.Style.STROKE);
            frameLine.setColor(0xFFE2B95A);
            frameLine.setStrokeWidth(a);
            c.drawRect(a / 2f, a / 2f, getWidth() - a / 2f, getHeight() - a / 2f, frameLine);
            frameLine.setColor(0xFF3A1E0E);
            frameLine.setStrokeWidth(b);
            c.drawRect(a + b / 2f, a + b / 2f, getWidth() - a - b / 2f, getHeight() - a - b / 2f, frameLine);
        }
        drawCursor(c);
        drawBosses(c);
        drawPin(c);
        drawOsd(c);
        drawCard(c);
    }

    @Override public boolean onTouchEvent(MotionEvent e) {
        if (touch == null || srcW == 0) return solid;
        place();
        float ty = (e.getY() - dst.top) / dst.height(), tx = (e.getX() - dst.left) / dst.width();
        boolean bend = curved();
        float sy = (bend ? Look.fromY(tx, ty) : ty) * srcH;
        float px = (bend ? Look.fromX(tx, ty) : tx) * srcW;
        // the room moves at a room's end, the HUD (its top rows) doesn't; since 0.48 the HUD moves by `hud` to the
        // picture's left edge (0.47 and before: sy < 32 ? 0 : shift)
        float sx = px - extra + (sy < 32 ? 0 : shift);
        if (hud != 0 && sy < HUD_ROWS) {
            float hx = px - extra - hud;
            sx = hx < HUD_COLS ? hx : px - extra + shift;
        }
        int a = e.getActionMasked();
        boolean inside = sx >= 0 && sx < 256 && sy >= 0 && sy < 192;
        if (a == MotionEvent.ACTION_DOWN && !inside) return solid;
        boolean down = a == MotionEvent.ACTION_DOWN || a == MotionEvent.ACTION_MOVE;
        touch.touch(down, Math.max(0, Math.min(255, (int) sx)), Math.max(0, Math.min(191, (int) sy)));
        return true;
    }
}
