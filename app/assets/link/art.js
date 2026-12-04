/* Portrait of Ruin Dual: the game's own menu art for the panel, decoded from the player's ROM.
 *
 * Pieces are the game's pause-menu GUIDES screens, as the game lays them out (found from VRAM dumps
 * in the desktop driver, docs/panel-art.md): the ENEMIES list's ornate silver frame, title plate and
 * text box from /bc/f_zuenesel.dat, the enemy page's card colours from /bc/f_zuenecont.dat, with the
 * menu palettes in overlay 8, the 8 px font /font/LD_font_u8.DAT, and the bestiary pictures (por.js
 * POR.bestiary). Each sheet is 128x128, 4 bits per
 * pixel, 16 tiles a row. Here are only tile numbers (as the DS's tile map writes them: tile, then
 * 0x400 flip x, 0x800 flip y); the pictures come from the ROM. */
(function () {
  'use strict';
  var POR = window.POR;
  var ART = { ok: false };

  var H = 0x400, V = 0x800;
  var SHEETS = { list: '/bc/f_zuenesel.dat', card: '/bc/f_zuenecont.dat' };   // the same in both releases
  // the menu palettes in overlay 8 RAM (USA: frame 0x022D7168, box 0x022D7188, card 0x022D72B8), by region (por.js)
  var PALS = { frame: 'artFrame', box: 'artBox', card: 'artCard' };

  var raw = {}, pal = {}, canv = {}, font = null, glyphCache = {};

  ART.init = function () {
    ART.ok = false;
    canv = {}; glyphCache = {};   // a new ROM may be the other release (0.27)
    try {
      var R = POR.R;
      for (var k in SHEETS) { raw[k] = POR.file(SHEETS[k]); if (!raw[k] || raw[k].length < 8192) return false; }
      for (var p in PALS) { pal[p] = POR.palette(R.ov8, R[PALS[p]]); if (!pal[p]) return false; }
      font = POR.font8();
      if (!font) return false;
    } catch (e) { return false; }
    // the menus' own colours, by palette index
    var f = pal.frame, b = pal.box, c = pal.card;
    ART.col = {
      fill: f[14], silver: f[10], silverHi: f[12], slate: f[1], dark: f[2], white: f[13],
      boxIn: b[1], blue: b[4], blueHi: b[6], card: c[1]
    };
    ART.ok = true;
    return true;
  };

  function sheet(name, palName) {
    var key = name + ':' + palName;
    if (canv[key]) return canv[key];
    var cv = document.createElement('canvas');
    cv.width = 128; cv.height = 128;
    var cx = cv.getContext('2d'), img = cx.createImageData(128, 128), d = raw[name], P = pal[palName];
    for (var t = 0; t < 256; t++) {
      var tx = (t & 15) * 8, ty = (t >> 4) * 8;
      for (var y = 0; y < 8; y++) for (var x = 0; x < 8; x++) {
        var by = d[t * 32 + y * 4 + (x >> 1)], ci = (x & 1) ? by >> 4 : by & 15;
        if (!ci) continue;
        var o = ((ty + y) * 128 + tx + x) * 4;
        img.data[o] = P[ci][0]; img.data[o + 1] = P[ci][1]; img.data[o + 2] = P[ci][2]; img.data[o + 3] = 255;
      }
    }
    cx.putImageData(img, 0, 0);
    canv[key] = cv;
    return cv;
  }

  /** One 8x8 tile (map entry: tile | H | V) at x, y. */
  function tile(cx, sh, e, x, y) {
    var t = e & 0x3ff, sx = (t & 15) * 8, sy = (t >> 4) * 8;
    if (!(e & (H | V))) { cx.drawImage(sh, sx, sy, 8, 8, x, y, 8, 8); return; }
    cx.save();
    cx.translate(x + ((e & H) ? 8 : 0), y + ((e & V) ? 8 : 0));
    cx.scale((e & H) ? -1 : 1, (e & V) ? -1 : 1);
    cx.drawImage(sh, sx, sy, 8, 8, 0, 0, 8, 8);
    cx.restore();
  }
  ART.tile = function (cx, which, palName, e, x, y) { tile(cx, sheet(which, palName), e, x, y); };

  // ---- the ENEMIES list's ornate frame, any size (whole tiles: w, h in px, multiples of 8, at least 80 x 64)
  var TL = [[0x02, 0x03, 0x04, 0x05, 0x06, 0x07], [0x12, 0x13, 0x14, 0x15, 0x16, 0x17]];
  var TOP = [[0x18 | V, 0x19 | V], [0x08 | V, 0x09 | V]];
  var TR = [[0x51 | H | V, 0x50 | H | V], [0x41 | H | V, 0x40 | H | V]];
  var LCURL = [[0x22, 0x23], [0x32, 0x33], [0x24, 0x25], [0x34, 0x35]];
  var LEFT = [[0x20, 0x21], [0x30, 0x31]];
  var RIGHT = [[0x31 | H | V, 0x30 | H | V], [0x21 | H | V, 0x20 | H | V]];
  var RCURL = [[0x0a, 0x0b], [0x1a, 0x1b]];
  var BL = [[0x40, 0x41], [0x50, 0x51]];
  var BOT = [[0x08, 0x09], [0x18, 0x19]];
  var BR = [[0x26, 0x27, 0x28, 0x29, 0x2a, 0x2b], [0x36, 0x37, 0x38, 0x39, 0x3a, 0x3b]];
  var FILL = [[0x44, 0x45], [0x54, 0x55]];
  ART.frame = function (cx, x, y, w, h, noFill) {
    var sh = sheet('list', 'frame'), C = Math.max(10, Math.floor(w / 8)), R = Math.max(8, Math.floor(h / 8));
    for (var r = 0; r < R; r++) for (var c = 0; c < C; c++) {
      var e;
      if (r < 2) e = c < 6 ? TL[r][c] : c >= C - 2 ? TR[r][c - C + 2] : TOP[r][(c - 6) & 1];
      else if (r >= R - 2) e = c < 2 ? BL[r - R + 2][c] : c >= C - 6 ? BR[r - R + 2][c - C + 6] : BOT[r - R + 2][(c - 2) & 1];
      else if (c < 2) e = r - 2 < 4 ? LCURL[r - 2][c] : LEFT[(r - 6) & 1][c];
      else if (c >= C - 2) e = r >= R - 4 ? RCURL[r - R + 4][c - C + 2] : RIGHT[(r - 2) & 1][c - C + 2];
      else { if (noFill) continue; e = FILL[(r - 2) & 1][c & 1]; }
      tile(cx, sh, e, x + c * 8, y + r * 8);
    }
  };

  // ---- the title plate: scroll ends (tiles 0x46-0x49 / 0x56-0x59, mirrored for the right) round a
  // middle made of the plate's own blank column (sheet x 0, y 96-111), with the title in the game's font
  ART.plate = function (cx, x, y, w, label, plain, h) {
    var sh = sheet('list', 'frame'), ends = [[0x46, 0x47, 0x48, 0x49], [0x56, 0x57, 0x58, 0x59]];
    var mid = Math.max(16, w - 64);
    if (plain || (label && mid < ART.textW(label) + 6)) {
      // too narrow for the scroll ends (a 3x page in DOMINUS), or asked for (a row of buttons that should
      // match): the plate's middle alone, the title on it. h (0.26, the panel's TAB SIZE): a taller plate, the
      // column's top and bottom 8 rows with its middle row stretched between them; 16 as the game draws it.
      var ph = Math.max(16, h || 16);
      for (var j = 0; j < w; j++) {
        if (ph === 16) { cx.drawImage(sh, 0, 96, 1, 16, x + j, y, 1, 16); continue; }
        cx.drawImage(sh, 0, 96, 1, 8, x + j, y, 1, 8);
        cx.drawImage(sh, 0, 103, 1, 1, x + j, y + 8, 1, ph - 16);
        cx.drawImage(sh, 0, 104, 1, 8, x + j, y + ph - 8, 1, 8);
      }
      ART.text(cx, label, x + Math.floor((w - ART.textW(label)) / 2), y + Math.floor((ph - 8) / 2), ART.col.white);
      return;
    }
    for (var r = 0; r < 2; r++) for (var c = 0; c < 4; c++) {
      tile(cx, sh, ends[r][c], x + c * 8, y + r * 8);
      tile(cx, sh, ends[r][3 - c] | H, x + 32 + mid + c * 8, y + r * 8);
    }
    for (var k = 0; k < mid; k++) cx.drawImage(sh, 0, 96, 1, 16, x + 32 + k, y, 1, 16);
    if (label) ART.text(cx, label, x + 32 + (mid - ART.textW(label)) / 2, y + 4, ART.col.white);
  };

  // ---- the text box (sheet tile rows 6-11, palette 'box'): left 2 columns, a middle column
  // repeated, right 4 columns with the game's back button, or the left mirrored without it
  ART.box = function (cx, x, y, w, h, button) {
    var sh = sheet('list', 'box'), C = Math.max(6, Math.floor(w / 8)), R = Math.max(3, Math.floor(h / 8));
    for (var r = 0; r < R; r++) {
      var sr = r === 0 ? 6 : r >= R - 3 ? 11 - (R - 1 - r) : 7;
      for (var c = 0; c < C; c++) {
        var e;
        if (c < 2) e = sr * 16 + c;
        else if (c >= C - (button ? 4 : 2)) e = button ? sr * 16 + 12 + (c - C + 4) : (sr * 16 + (C - 1 - c)) | H;
        else e = sr * 16 + 4;
        tile(cx, sh, e, x + c * 8, y + r * 8);
      }
    }
    return button ? { x: x + (C - 3) * 8, y: y + (R - 3) * 8, w: 24, h: 24 } : null;
  };
  /** The text box's back button alone, for the TALK tab, which has no text box (0.18, the user's). It is in the box's
   *  corner tiles (rows 9-11, columns 13-15), with the box's fill and bits of its border round it: only the button,
   *  the 19 x 18 pixels from (3, 5) of those 24 x 24, is drawn, at that place in the 24 x 24 square at x, y. */
  var backCv = null;
  ART.backButton = function (cx, x, y) {
    if (!backCv) {
      backCv = document.createElement('canvas');
      backCv.width = 24; backCv.height = 24;
      var bx = backCv.getContext('2d'), sh = sheet('list', 'box');
      for (var r = 0; r < 3; r++) for (var c = 0; c < 3; c++) tile(bx, sh, (9 + r) * 16 + 13 + c, c * 8, r * 8);
    }
    cx.drawImage(backCv, 3, 5, 19, 18, x + 3, y + 5, 19, 18);
    return { x: x, y: y, w: 24, h: 24 };
  };



  // ---- the game's 8 px font
  function glyphCanvas(ch, rgb) {
    var key = ch + ':' + rgb.join(',');
    if (glyphCache[key]) return glyphCache[key];
    var g = font[ch.charCodeAt(0)];
    if (!g) return null;
    var cv = document.createElement('canvas');
    cv.width = 8; cv.height = 8;
    var cx = cv.getContext('2d'), img = cx.createImageData(8, 8);
    for (var r = 0; r < 8; r++) for (var c = 0; c < 8; c++) if ((g.rows[r] >> (7 - c)) & 1) {
      var o = (r * 8 + c) * 4;
      img.data[o] = rgb[0]; img.data[o + 1] = rgb[1]; img.data[o + 2] = rgb[2]; img.data[o + 3] = 255;
    }
    cx.putImageData(img, 0, 0);
    glyphCache[key] = { cv: cv, w: g.w, left: g.left };
    return glyphCache[key];
  }
  ART.textW = function (s) {
    var w = 0;
    for (var i = 0; i < s.length; i++) { var g = font[s.charCodeAt(i)]; w += g ? g.w : 4; }
    return Math.max(0, w - 1);
  };
  /** Text in the game's font at whole pixels; rgb [r, g, b]. Returns the width. */
  ART.text = function (cx, s, x, y, rgb, shadow) {
    s = String(s);
    x = Math.round(x); y = Math.round(y);
    var x0 = x;
    for (var i = 0; i < s.length; i++) {
      var ch = s.charAt(i), g = glyphCanvas(ch, rgb || [255, 255, 255]);
      if (!g) { x += 4; continue; }
      if (shadow) { var gs = glyphCanvas(ch, shadow); cx.drawImage(gs.cv, x + 1 - g.left, y + 1); }
      cx.drawImage(g.cv, x - g.left, y);
      x += g.w;
    }
    return x - x0;
  };
  ART.wrap = function (s, w) {
    var out = [];
    String(s).split('\n').forEach(function (para) {
      var line = '';
      para.split(' ').forEach(function (wd) {
        var t = line ? line + ' ' + wd : wd;
        if (ART.textW(t) > w && line) { out.push(line); line = wd; } else line = t;
      });
      out.push(line);
    });
    return out;
  };
  /** An enemy's bestiary picture (64x64, the game's own, por.js POR.bestiary) as a canvas, cached. */
  var spriteCache = {};
  ART.enemySprite = function (id) {
    if (spriteCache[id] !== undefined) return spriteCache[id];
    var b = POR.bestiary(id), cv = null;
    if (b) {
      cv = document.createElement('canvas');
      cv.width = b.w; cv.height = b.h;
      var cx = cv.getContext('2d'), img = cx.createImageData(b.w, b.h);
      img.data.set(b.data);
      cx.putImageData(img, 0, 0);
    }
    spriteCache[id] = cv;
    return cv;
  };
  /** A sub-weapon's picture (por.js POR.subweaponPic: a frame of its in-game effect sprite; the
   *  mastered frame once mastered) as a canvas, cached. */
  var picCache = {};
  ART.skillIcon = function (skill, mastered) {
    var key = skill + (mastered ? 'm' : '');
    if (picCache[key] !== undefined) return picCache[key];
    var b = null, cv = null;
    try { b = POR.subweaponPic(skill, mastered); } catch (e) { b = null; }
    if (b) {
      cv = document.createElement('canvas');
      cv.width = b.w; cv.height = b.h;
      var cx = cv.getContext('2d'), img = cx.createImageData(b.w, b.h);
      img.data.set(b.data);
      cx.putImageData(img, 0, 0);
    }
    picCache[key] = cv;
    return cv;
  };

  /** A dialogue portrait (por.js POR.portrait, 128x128) as a canvas, cached; flip mirrors it (the faces all look
   *  to the left: the TALK tab mirrors the ones it puts on the left, so both look at the text). */
  var faceCache = {};
  ART.portrait = function (p, flip) {
    var key = p + (flip ? 'f' : '');
    if (faceCache[key] !== undefined) return faceCache[key];
    var b = null, cv = null;
    try { b = POR.portrait(p); } catch (e) { b = null; }
    if (b) {
      cv = document.createElement('canvas');
      cv.width = b.w; cv.height = b.h;
      var cx = cv.getContext('2d'), img = cx.createImageData(b.w, b.h);
      img.data.set(b.data);
      cx.putImageData(img, 0, 0);
      if (flip) {
        var m = document.createElement('canvas');
        m.width = b.w; m.height = b.h;
        var mx = m.getContext('2d');
        mx.translate(b.w, 0); mx.scale(-1, 1); mx.drawImage(cv, 0, 0);
        cv = m;
      }
      cv.__face = true;   // tests/linktest.py --textcheck: no text may meet a portrait
    }
    faceCache[key] = cv;
    return cv;
  };

  /** A colour of the enemy card's own art (sheet /bc/f_zuenecont.dat, card palette) at a pixel of a
   *  tile: the header bar, the sprite box, the drop bars, the body. */
  ART.cardColour = function (t, x, y) {
    var d = raw.card, by = d[t * 32 + y * 4 + (x >> 1)], ci = (x & 1) ? by >> 4 : by & 15;
    return pal.card[ci];
  };

  ART.css = function (rgb, a) { return a === undefined ? 'rgb(' + rgb.join(',') + ')' : 'rgba(' + rgb.join(',') + ',' + a + ')'; };

  window.ART = ART;
})();
