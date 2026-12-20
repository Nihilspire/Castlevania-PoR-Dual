// Portrait of Ruin Dual: the game's own status page (0.61), the one SELECT swaps the map for on the upper screen: the
// pair's stats and gear above, the last enemy hit below. The game draws one page at a time, so the app draws this one
// itself, in DOMINUS's bottom right with LINK PANEL off, while the game keeps the map above it.
//
// Everything is the player's ROM (por.js, read live) and the game's memory: this file holds only where the game puts
// each piece (its routines at 0x02053F8C, 0x02054394, 0x020547F4, 0x020542DC in USA's arm9; research/select-page.md).
// tests/status holds it to the game's own page, pixel for pixel, on both ROMs.
//
// STATUS.load() after POR.load; STATUS.want() the memory it reads; STATUS.image(bytes) the page, 256 x 192 RGBA.
(function () {
  'use strict';
  var POR = window.POR;
  var STATUS = { ok: false, W: 256, H: 192 };
  var G = 0x020F6270;                      // the game's state; fields below are offsets from it, as the routines have them
  var FROM = 0x0211174C, LEN = 0xAEC;      // what is read of it: the flags (+0x1B4DC) to Charlotte's ailments (+0x1BFC4)

  var sheets, layout, meta, bgPal, textCol, obj, objPal, font;

  function u16(b, o) { return b[o] | (b[o + 1] << 8); }
  function u32(b, o) { return (b[o] | (b[o + 1] << 8) | (b[o + 2] << 16) | (b[o + 3] << 24)) >>> 0; }
  function colours(b, n) {                 // 5 bits a channel, as the core hands the screens out (the map beside this is drawn so)
    var out = [];
    for (var i = 0; i < n; i++) {
      var v = u16(b, i * 2);
      out.push([(v & 31) << 3, ((v >> 5) & 31) << 3, ((v >> 10) & 31) << 3]);
    }
    return out;
  }

  STATUS.load = function () {
    STATUS.ok = false;
    var R = POR.R, S = R.status;
    if (!POR.ok || !S) return false;
    sheets = [POR.ovBytes(S.sheet1[0], S.sheet1[1], 0x2000), POR.ovBytes(S.sheet2[0], S.sheet2[1], 0x2000)];
    layout = POR.arm9(S.layout, 384);
    meta = POR.ovBytes(S.meta[0], S.meta[1], 177 * 4);
    obj = POR.ovBytes(S.obj[0], S.obj[1], 0x2000);
    var bp = POR.ovBytes(S.bgPal[0], S.bgPal[1], 0x80), tp = POR.arm9(S.textPal, 32), op = POR.ovBytes(R.ov7, S.objPal, 7 * 32);
    font = POR.font8();
    if (!sheets[0] || !sheets[1] || !layout || !meta || !obj || !bp || !tp || !op || !font) return false;
    bgPal = colours(bp, 64); textCol = colours(tp, 16); objPal = colours(op, 7 * 16);
    STATUS.ok = true;
    return true;
  };
  /** [address, length] of the game's memory the page is drawn from (a USA address: POR.ramAddr). */
  STATUS.want = function () { return [FROM, LEN]; };

  // ---- the sprite frames the page uses (overlay 6's frame table in USA): [x, y, sheet x, sheet y, w, h, palette] a part
  var WIDE = function (sx, sy, pal) { return [[0, 0, sx, sy, 16, 16, pal]]; };
  var FACE = function (sy, pal) { return [[0, 0, 0, sy, 40, 56, pal]]; };
  var FRAMES = {
    star: [[0, 0, 104, 0, 16, 16, 0]], jonathan: FACE(16, 1), charlotte: FACE(72, 2),
    weapon: WIDE(48, 64, 0), subweapon: WIDE(48, 80, 0), spell: WIDE(48, 96, 0),
    master: [[0, 0, 40, 16, 8, 8, 6], [8, 0, 40, 24, 8, 8, 6], [16, 0, 40, 32, 8, 8, 6], [24, 0, 40, 40, 8, 8, 6],
             [32, 0, 40, 48, 8, 8, 6], [40, 0, 40, 56, 8, 8, 6]],
    ail: [[[0, 0, 64, 56, 40, 8, 0]], [[0, 0, 64, 48, 40, 8, 0]],
          [[0, 0, 40, 112, 24, 8, 0], [24, 0, 40, 120, 16, 8, 0]]]
  };
  function digit(n) { return [[0, 0, 24 + 8 * n, 0, 8, 16, 0]]; }
  function element(i, pal) {
    return i < 5 ? WIDE(48 + 16 * i, 16, pal) : i < 10 ? WIDE(48 + 16 * (i - 5), 32, pal) : WIDE(48, 48, pal);
  }
  // an element's bits in the damage types (0x020E474C), in the order of its icons
  var ELEMENTS = [0x1, 0x2, 0x4, 0x8, 0x10, 0x20, 0x40, 0x80, 0x100, 0x200, 0x400];

  /** The page as RGBA, 256 x 192, from the memory STATUS.want() names; null with nothing to show. */
  STATUS.image = function (mem) {
    if (!STATUS.ok || !mem || mem.length < LEN) return null;
    var px = new Uint8ClampedArray(256 * 192 * 4);
    var B = function (o) { return mem[G + o - FROM]; }, U = function (o) { return u16(mem, G + o - FROM); };
    var S = function (o) { return (U(o) << 16) >> 16; }, L = function (o) { return u32(mem, G + o - FROM); };
    function put(x, y, c) {
      if (x < 0 || y < 0 || x > 255 || y > 191) return;
      var o = (y * 256 + x) * 4;
      px[o] = c[0]; px[o + 1] = c[1]; px[o + 2] = c[2]; px[o + 3] = 255;
    }
    var who = B(0x1BCE7) ? 1 : 0;            // who leads: 0 Jonathan, 1 Charlotte; the page's colours and its left side

    // the background: 16 x 12 blocks of 2 x 2 tiles
    for (var i = 0; i < 192; i++) {
      var e = u16(layout, i * 2), m = u32(meta, ((e & 0x3FFF) - 1) * 4), fx = (e >> 14) & 1, fy = (e >> 15) & 1;
      var sh = sheets[(m >> 12) & 1], tx = (m & 7) * 2, ty = ((m >> 3) & 0x7F) * 2, pal = ((m >>> 24) & 15) + who;
      for (var y = 0; y < 16; y++) for (var x = 0; x < 16; x++) {
        var gx = tx * 8 + (fx ? 15 - x : x), gy = ty * 8 + (fy ? 15 - y : y);
        var by = sh[((gy >> 3) * 16 + (gx >> 3)) * 32 + (gy & 7) * 4 + ((gx & 7) >> 1)], ci = (gx & 1) ? by >> 4 : by & 15;
        put((i & 15) * 16 + x, (i >> 4) * 16 + y, ci ? bgPal[pal * 16 + ci] : [0, 0, 0]);
      }
    }

    // ---- text, in 8 px squares: a glyph's square holds it as the font has it, a word's closes up (proportional)
    // the text's colours in its palette: white, red for a loss, blue for a gain
    function glyph(g, x, y, col) {
      for (var r = 0; r < 8; r++) for (var c = 0; c < 8; c++) if ((g.rows[r] >> (7 - c)) & 1) put(x + c, y + r, textCol[col || 1]);
    }
    function text(s, cx, cy) {
      var x = cx * 8;
      for (var i = 0; i < s.length; i++) {
        var g = font[s.charCodeAt(i)];
        if (!g || s.charAt(i) === ' ') { x += 3; continue; }
        glyph(g, x - g.left, cy * 8); x += g.w;
      }
    }
    function mark(id, cx, cy) { var g = font[POR.textOf(id).charCodeAt(0)]; if (g) glyph(g, cx * 8, cy * 8); }
    /** A number, right-aligned in w squares from cx; a change: signed, and coloured by it. */
    function number(v, cx, cy, w, change) {
      var s = String(Math.abs(v));
      if (v < 0) s = '-' + s; else if (change && v > 0) s = '+' + s;
      if (s.length > w) s = s.slice(s.length - w);
      for (var i = 0; i < s.length; i++) { var g = font[s.charCodeAt(i)]; if (g) glyph(g, (cx + w - s.length + i) * 8, cy * 8, !change || !v ? 1 : v < 0 ? 4 : 6); }
    }
    function sprite(parts, x0, y0, pal) {
      parts.forEach(function (p) {
        for (var y = 0; y < p[5]; y++) for (var x = 0; x < p[4]; x++) {
          var sx = p[2] + x, sy = p[3] + y;
          var by = obj[((sy >> 3) * 16 + (sx >> 3)) * 32 + (sy & 7) * 4 + ((sx & 7) >> 1)], ci = (sx & 1) ? by >> 4 : by & 15;
          if (ci) put(x0 + p[0] + x, y0 + p[1] + y, objPal[(pal === undefined ? p[6] : pal) * 16 + ci]);
        }
      });
    }
    function elements(bits, x, y, pal) {     // a weapon's, at most four
      for (var i = 0, n = 0; i < 11 && n < 4; i++) if (bits & ELEMENTS[i]) { sprite(element(i, pal), x + 16 * n, y); n++; }
    }

    // ---- the pair
    var STAT = 0x1BD50, TOTAL = 0x1BD64, EACH = 0x50, GEAR = 0x1BF0C, WORN = 0x6C;
    for (var s = 0; s < 7; s++) {
      var mine = S(STAT + who * EACH + s * 2);
      number(mine, 11, s + 1, 3);
      number(S(TOTAL + who * EACH + s * 2) - mine, 15, s + 1, 4, true);
      number(S(STAT + (who ? 0 : 1) * EACH + s * 2), 22, s + 1, 4);
    }
    var weapon = U(GEAR + who * WORN), sub = U(GEAR + 2 + who * WORN);
    text(POR.textOf(0x6C + weapon), 10, 9);
    text(POR.textOf(0x3E6 + sub), 10, 11);
    var level = Math.abs(S(0x1BEF8)), n = level + 1;
    var need = n < 50 ? (3 * n + 2) * n * (n + 1) : (3 * n + 2 + 3 * (n - 49)) * n * (n + 1);
    number(level >= 99 || level >= B(0x1BCEB) ? 0 : need - L(0x1BF50), 8, 13, 7);
    number(L(0x1BF54), 22, 13, 8);

    // ---- the last enemy hit (the row the lower half starts at: 14)
    var id = B(0x1BCDD), b = 14, foe = id < 155 ? POR.enemies[id] : null, drops = [];
    if (foe) {
      var has = function (base) { var o = base + (id >> 3); return !!((mem[o - FROM] >> (id & 7)) & 1); };
      var known = has(0x02111AAC), q = POR.textOf(0x514);
      number(id + 1, 4, b + 1, 3);
      number(u16(mem, 0x02111D76 + id * 2 - FROM), 18, b + 8, 11);
      if (known) {
        text(foe.name, 8, b + 1);
        number(foe.hp, 14, b + 6, 5); number(foe.exp, 14, b + 7, 5); number(foe.sp, 25, b + 7, 5);
        // the drops: named once seen, with stars for how rare, or the chance itself under the head item that shows it
        var shows = U(0x1BF12) === 2 || U(0x1BF12 + WORN) === 2;
        [[foe.drop1, foe.chance1, 0x02111AC4], [foe.drop2, foe.chance2, 0x02111ADC]].forEach(function (d, k) {
          if (d[0] < 0) return;
          text(has(d[2]) ? POR.itemName(d[0]) : q, 11, b + 4 + k);
          var pct = chance(d[1]);
          drops.push({ row: k, pct: pct });
          if (shows) {
            number(Math.floor(pct / 100), 24, b + 4 + k, 2); mark(0x518, 26, b + 4 + k);
            number(pct % 100, 27, b + 4 + k, 2); mark(0x517, 29, b + 4 + k);   // 3.04 reads "3. 4", as in the game
          }
        });
      } else {
        [[8, 1], [11, 4], [11, 5], [14, 6], [14, 7], [25, 7]].forEach(function (p) { text(q, p[0], b + p[1]); });
      }
    }
    /** A drop's chance in hundredths of a percent (0x021D386C). */
    function chance(c) {
      var rings = (U(GEAR + 10 + who * WORN) === 11 ? 1 : 0) + (U(GEAR + 12 + who * WORN) === 11 ? 1 : 0);
      return Math.min(5000, Math.floor((10000 + S(TOTAL + who * EACH + 12) * 192) * (c + rings) / (256 - 4 * rings)));
    }

    // ---- the sprites, over the text
    if (foe) {
      var pic = POR.bestiary(id);
      if (pic) for (var yy = 0; yy < 64; yy++) for (var xx = 0; xx < 64; xx++) {
        var po = (yy * 64 + xx) * 4;
        if (pic.data[po + 3]) put(xx, yy + b * 8 + 16, [pic.data[po] & 0xF8, pic.data[po + 1] & 0xF8, pic.data[po + 2] & 0xF8]);
      }
      if (known) {
        if (!shows) drops.forEach(function (d) {
          for (var i = d.pct < 100 ? 5 : d.pct < 200 ? 4 : d.pct < 500 ? 3 : d.pct < 1000 ? 2 : 1; i-- > 0;)
            sprite(FRAMES.star, 0xB8 + 8 * i, b * 8 + 0x20 + 8 * d.row);
        });
        for (var el = 0; el < 11; el++) {
          if (foe.weak & ELEMENTS[el]) sprite(element(el, 6), 0x48 + 16 * el, b * 8 + 0x10);
          else if (foe.resist & ELEMENTS[el]) sprite(element(el, 5), 0x48 + 16 * el, b * 8 + 0x10);
        }
      }
    }
    for (var h = 0; h < 2; h++) {
      var ch = who ? 1 - h : h, ail = U(0x1BF58 + ch * WORN), x0 = 8 + 0xC8 * h;
      sprite(ch ? FRAMES.charlotte : FRAMES.jonathan, x0, 8);
      for (var a = 0; a < 3; a++) if (ail & (1 << a)) { sprite(FRAMES.ail[a], x0, 0x38); break; }
    }
    sprite(FRAMES.weapon, 0x40, 0x45); elements(POR.weaponTypes(weapon), 0xB4, 0x45, 5);
    sprite(who ? FRAMES.spell : FRAMES.subweapon, 0x40, 0x55); elements(POR.skillTypes(sub), 0xB4, 0x55, 5);
    var sp = sub < 0x51 ? U(0x1BA48 + sub * 2) : 0;
    if ((sp & 0x8000) && (sp & 0x1FFF) >= POR.skillNeed(sub)) sprite(FRAMES.master, 12, 0x58);
    sprite(digit(Math.floor(level / 10)), 0x20, 0x40); sprite(digit(level % 10), 0x28, 0x40);
    return px;
  };

  window.STATUS = STATUS;
})();
