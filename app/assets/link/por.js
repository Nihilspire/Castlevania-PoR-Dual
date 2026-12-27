/* Portrait of Ruin Dual: the game's own data, decoded from the player's ROM.
 * Nothing from the game ships: every name, number and table here is read from
 * the ROM at run time, through Native.rom(offset, length) (base64).
 * Formats: research/por-rom-format.md (from LagoLunatic's DSVEdit). */
(function () {
  'use strict';
  var N = window.Native;

  function bytes(off, len) {
    var s = N.rom(off, len);
    if (!s) return null;
    var bin = atob(s), out = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out;
  }
  function u16(b, o) { return b[o] | (b[o + 1] << 8); }
  function u32(b, o) { return (b[o] | (b[o + 1] << 8) | (b[o + 2] << 16) | (b[o + 3] << 24)) >>> 0; }

  var POR = { ok: false };

  // ---- the two releases (0.27, research/europe-support.md): Portrait of Ruin USA (ACBE) and Europe (ACBP). Europe
  // keeps the same data in other places: its overlays are numbered differently (USA's 0 is its 5, 7 its 25, 8 its 26,
  // the room overlays 18 on; its English text is the table in 6 and the strings in 11 and 12, USA's 0, 1 and 2), its
  // arm9 tables have moved, and the RAM the panel reads is 0x3520 on (ram). The bytes at each are the same as USA's
  // but for asset numbers, which are each ROM's own. Every address below is the region's own.
  var REGIONS = {
    ACBE: { name: 'USA', ov0: 0, ov7: 7, ov8: 8, textOv: 0, text: 0x0221BA50, mainOv: 1, namesOv: 2, roomOv: 0,
            dna: 0x020BE568, mapTiles: 0x020BF914, assets: 0x020CDAFC, areaList: 0x020DF36C, quests: 0x020DFD40,
            portraits: 0x020E03DC, legs: 0x020E1CEC, head: 0x020E1FA4, accessory: 0x020E2334,
            consumable: 0x020E2724, body: 0x020E2BA4, weapon: 0x020E3114, skillExt: 0x020E3B14, skill: 0x020E3CFC,
            players: 0x0221E7F4, skillGfx: 0x0221ED18, rirePal: 0x022C16F8, portraitPal: 0x022C5860,
            artFrame: 0x022D7168, artBox: 0x022D7188, artCard: 0x022D72B8, ram: 0,
            // SELECT's status page (status.js, 0.61), [overlay, address] each
            status: { sheet1: [8, 0x022D2B24], sheet2: [8, 0x022D4B30], bgPal: [8, 0x022D6EF4], obj: [7, 0x022C9A90],
                      objPal: 0x022C13B0, meta: [0, 0x0221B1C0], layout: 0x020C4664, textPal: 0x020BE480 } },
    ACBP: { name: 'EUROPE', ov0: 5, ov7: 25, ov8: 26, textOv: 6, text: 0x02225280, mainOv: 11, namesOv: 12, roomOv: 18,
            dna: 0x020BF2F8, mapTiles: 0x020C06A4, assets: 0x020CEE78, areaList: 0x020E2288, quests: 0x020E2C70,
            portraits: 0x020E330C, legs: 0x020E4FD4, head: 0x020E528C, accessory: 0x020E561C,
            consumable: 0x020E5A0C, body: 0x020E5E8C, weapon: 0x020E63FC, skillExt: 0x020E6DFC, skill: 0x020E6FE4,
            players: 0x022243D0, skillGfx: 0x022248F4, rirePal: 0x022C4FFC, portraitPal: 0x022CB128,
            artFrame: 0x022DC19C, artBox: 0x022DC1BC, artCard: 0x022DC2EC, ram: 0x3520,
            status: { sheet1: [0, 0x021D16AC], sheet2: [26, 0x022D9A74], bgPal: [26, 0x022DBF28], obj: [0, 0x021D36B8],
                      objPal: 0x022C4CB4, meta: [5, 0x022229B4], layout: 0x020C57FC, textPal: 0x020BF210 } }
  };
  var R = REGIONS.ACBE;
  /** A USA RAM address (the panel's reads, RAM-MAP.md) in this ROM's release: Europe's are 0x3520 on from the game
   *  state (0x020F61B0) to past the last the panel reads (0x02122BE6). */
  POR.ramAddr = function (a) { return R.ram && a >= 0x020F61B0 && a < 0x02122C00 ? a + R.ram : a; };

  // ---- file layout: arm9 and overlays (header, y9 table, FAT)
  var head, ov = [], files = {}, fatB = null, fntIndex = null;
  function overlay(n) {
    if (files[n]) return files[n];
    var e = ov[n];
    if (!e) return null;
    var b = bytes(e.start, e.size);
    if (b) files[n] = { ram: e.ram, data: b };
    return files[n];
  }
  var arm9 = null;
  function a9(addr, len) {
    var o = addr - 0x02000000;
    if (o < 0 || o + len > arm9.length) return null;
    return arm9.subarray(o, o + len);
  }
  function ovRead(n, addr, len) {
    var f = overlay(n);
    if (!f) return null;
    var o = addr - f.ram;
    if (o < 0 || o + len > f.data.length) return null;
    return f.data.subarray(o, o + len);
  }
  /** Bytes of the main code (arm9) at a RAM address, once loaded. */
  POR.arm9 = function (addr, len) { return arm9 ? a9(addr, len) : null; };
  /** Bytes of an overlay at a RAM address (status.js, 0.61). */
  POR.ovBytes = function (n, addr, len) { return ovRead(n, addr, len); };

  // ---- text (the single-byte encoding of USA's and Europe's English)
  var SPECIAL = '・¡¢£¨©®°±´¸¿ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖ×ØÙÚÛÜÝßàáâãäåæçèéêëìíîïðñòóôõö÷øùúûüýŒœˆ˜‐‗‘’‚“”„•…′″›※€™«»⁰';
  var BUTTONS = ['L', 'R', 'A', 'B', 'X', 'Y', '←', '→', '↑', '↓'];
  POR.SPECIAL = SPECIAL;   // for tests/textenc (0.46)
  POR.BUTTONS = BUTTONS;
  var textPtr = null;
  function text(id) {
    if (!textPtr || id < 0 || id > 0x748) return '';
    var p = u32(textPtr, id * 4);
    var n = (id <= 0x00B || (id >= 0x6BE && id <= 0x747)) ? R.namesOv : R.mainOv;
    var f = overlay(n);
    if (!f) return '';
    var o = p - f.ram + 2, d = f.data, s = '';
    for (var k = 0; o < d.length && k < 2000; k++) {
      var c = d[o++];
      if (c === 0xEA) break;
      if (c < 0x5F) s += String.fromCharCode(c + 0x20);
      else if (c <= 0xBE) s += SPECIAL.charAt(c - 0x5F);
      else if (c === 0xE6) s += '\n';
      else if (c === 0xE1) o += 2;
      else if (c === 0xE2 || c === 0xE3 || c === 0xE7 || c === 0xE8) o += 1;
      else if (c >= 0xEB && c <= 0xF4) s += '(' + BUTTONS[c - 0xEB] + ')';
    }
    return s;
  }
  POR.text = text;
  function name(id) { return text(id).replace(/\n/g, ' ').trim(); }

  /** A conversation (0.18, the TALK tab) as speeches [{ who, text, portrait }]: {NAME n} starts one (who is text n,
   *  a character's name), the {PORTRAIT p} after it is the face shown (portrait, the speech's first; none: undefined),
   *  {WAIT} / {NEWCHAR} / {SAMECHAR} end a box (the same speaker's next box is a new paragraph, '\n', when the last
   *  ended a sentence, else it runs on after a space), the box's own
   *  line breaks are spaces, buttons are (A), (UP) and so on. A line with no NAME (the "no one to talk to" line)
   *  comes back with who ''. Cached. */
  var BUTTON_WORDS = ['L', 'R', 'A', 'B', 'X', 'Y', 'LEFT', 'RIGHT', 'UP', 'DOWN'], speechCache = {};
  POR.speeches = function (id) {
    if (speechCache[id]) return speechCache[id];
    if (!textPtr || id < 0 || id > 0x748) return [];
    var n = (id <= 0x00B || (id >= 0x6BE && id <= 0x747)) ? R.namesOv : R.mainOv, f = overlay(n);
    if (!f) return [];
    var d = f.data, o = u32(textPtr, id * 4) - f.ram + 2, out = [], cur = null, s = '';
    function box() {
      var t = s.replace(/\s+/g, ' ').trim();
      s = '';
      if (!t) return;
      if (!cur) { cur = { who: '', text: '' }; out.push(cur); }
      // the same speaker's next box: a new paragraph after a finished sentence, else the sentence goes on (the
      // game splits some mid-sentence)
      cur.text += cur.text ? (/[.!?…'"’”)]$/.test(cur.text) ? '\n' : ' ') + t : t;
    }
    for (var k = 0; o < d.length && k < 4000; k++) {
      var c = d[o++];
      if (c === 0xEA) break;
      if (c < 0x5F) s += String.fromCharCode(c + 0x20);
      else if (c <= 0xBE) s += SPECIAL.charAt(c - 0x5F);
      else if (c === 0xE6) s += ' ';
      else if (c === 0xE7) { box(); cur = { who: name(d[o++]), text: '' }; out.push(cur); }
      else if (c === 0xE3) { var pt = d[o++]; if (cur && cur.portrait === undefined) cur.portrait = pt; }
      else if (c === 0xE4 || c === 0xE5 || c === 0xE9) box();
      else if (c === 0xE1) o += 2;
      else if (c === 0xE2 || c === 0xE8) o += 1;
      else if (c >= 0xEB && c <= 0xF4) s += '(' + BUTTON_WORDS[c - 0xEB] + ')';
    }
    box();
    out = out.filter(function (sp) { return sp.text; });
    speechCache[id] = out;
    return out;
  };

  /** A dialogue portrait (0.18, the TALK tab), by the text's {PORTRAIT p} code: entry p of the table at 0x020E03DC
   *  (USA; 12 bytes: the picture's wrapper in overlay 7, its name such as "fjona00", its asset number; 0x00-0x09
   *  Jonathan, 0x0A-0x0F and 0x33-0x36 Charlotte). The asset is f_<name>.dat (/sc/ in USA, /sc2/ in Europe),
   *  128x128 at a byte a pixel, row by row (not tiles), 0 transparent. All of them share the 256-colour palette at
   *  0x022C5860 in overlay 7 (a 4-byte header, 00 01 10 00, then the colours). Returns { w: 128, h: 128, data: RGBA }
   *  or null. */
  POR.portrait = function (p) {
    if (!(p >= 0 && p <= 0x36)) return null;
    var e = a9(R.portraits + p * 12, 12);
    if (!e) return null;
    var nb = a9(u32(e, 4), 16), nm = '';
    if (!nb) return null;
    for (var i = 0; i < 16 && nb[i]; i++) nm += String.fromCharCode(nb[i]);
    if (!/^f[a-z]{4}[0-9]{2}$/.test(nm)) return null;
    var as = assetFile(u16(e, 8)), want = '/f_' + nm + '.dat';
    var f = as && as.path.slice(-want.length) === want ? as.data : null, pl = ovRead(R.ov7, R.portraitPal, 4 + 512);
    if (!f || f.length < 16384 || !pl || pl[2] !== 0x10) return null;
    var cols = [];
    for (var c = 0; c < 256; c++) {
      var v = u16(pl, 4 + c * 2), r = v & 31, g = (v >> 5) & 31, b = (v >> 10) & 31;
      cols.push([(r << 3) | (r >> 2), (g << 3) | (g >> 2), (b << 3) | (b >> 2)]);
    }
    var data = new Uint8ClampedArray(128 * 128 * 4);
    for (var k = 0; k < 16384; k++) {
      var ci = f[k];
      if (!ci) continue;
      data[k * 4] = cols[ci][0]; data[k * 4 + 1] = cols[ci][1]; data[k * 4 + 2] = cols[ci][2]; data[k * 4 + 3] = 255;
    }
    return { w: 128, h: 128, data: data };
  };

  // ---- tables
  var ITEM_TABLES = [   // DSVEdit's ITEM_TYPES order: global ids are cumulative in this order; each at R[kind]
    { kind: 'consumable', count: 96, size: 12 },    // USA 0x020E2724
    { kind: 'weapon', count: 73, size: 32 },        // 0x020E3114
    { kind: 'body', count: 58, size: 24 },          // 0x020E2BA4
    { kind: 'head', count: 38, size: 24 },          // 0x020E1FA4
    { kind: 'legs', count: 29, size: 24 },          // 0x020E1CEC
    { kind: 'accessory', count: 42, size: 24 },     // 0x020E2334
    { kind: 'skill', count: 108, size: 24 }         // 0x020E3CFC
  ];
  var AREA_TEXT = { 1: 0x5B0, 2: 0x5B1, 3: 0x5B2, 4: 0x5B3, 5: 0x5B6, 6: 0x5B7, 7: 0x5B4, 8: 0x5B5, 9: 0x5AF, 11: 0x5AE };
  var CASTLE_SECTOR_TEXT = [0x5A8, 0x5A8, 0x5A9, 0x5AA, 0x5AA, 0x5AA, 0x5AA, 0x5AB, 0x5AB, 0x5AD, 0x5AC, 0x5AC, 0x5AC];
  var AREA_OVERLAYS = [   // area -> sector -> room overlay (DSVEdit AREA_INDEX_TO_OVERLAY_INDEX; USA's, + R.roomOv)
    [78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90], [93, 94, 95], [104, 105, 106], [91, 92], [102, 103],
    [96, 97, 98], [107, 108], [99, 100, 101], [109, 110, 111, 112], [113], [114, 114, 114], [115], [117]
  ];

  POR.load = function () {
    // a new ROM may be the other release: nothing read from the last one is kept
    speechCache = {}; files = {}; ov = []; assetFiles = {}; rireCache = {}; POR.rooms = {}; POR.placed = false;
    arm9 = null;
    head = bytes(0, 0x200);
    if (!head) return false;
    var code = String.fromCharCode(head[12], head[13], head[14], head[15]);
    if (!REGIONS[code]) { POR.error = 'NOT PORTRAIT OF RUIN (USA / EUROPE)'; return false; }
    R = REGIONS[code];
    POR.region = R.name;
    POR.R = R;
    arm9 = bytes(u32(head, 0x20), u32(head, 0x2C));
    var y9 = bytes(u32(head, 0x50), u32(head, 0x54));
    var fat = bytes(u32(head, 0x48), u32(head, 0x4C));
    if (!arm9 || !y9 || !fat) return false;
    fatB = fat;
    fntIndex = null;
    for (var i = 0; i * 32 < y9.length; i++) {
      var id = u32(y9, i * 32), fid = u32(y9, i * 32 + 24);
      var st = u32(fat, fid * 8), en = u32(fat, fid * 8 + 4);
      ov[id] = { ram: u32(y9, i * 32 + 4), start: st, size: en - st };
    }
    textPtr = ovRead(R.textOv, R.text, 0x749 * 4);
    if (!textPtr) return false;

    // items, by global id
    var items = [], g = 0;
    ITEM_TABLES.forEach(function (t, ti) {
      var b = a9(R[t.kind], t.count * t.size);
      for (var i = 0; i < t.count; i++, g++) {
        var nm;
        if (t.kind === 'skill') nm = name(0x3E6 + i);
        else nm = name(0x0C + u16(b, i * t.size));
        items.push({ g: g, kind: t.kind, index: i, name: nm });
      }
    });
    POR.items = items;

    // enemies (DNA), 155
    var dna = a9(R.dna, 155 * 0x20), enemies = [];
    for (var e = 0; e < 155; e++) {
      var o = e * 0x20;
      enemies.push({
        id: e, name: name(0x2AC + e), desc: text(0x349 + e).replace(/\n/g, ' ').trim(),
        drop1: u16(dna, o + 8) - 1, drop2: u16(dna, o + 10) - 1,
        sp: dna[o + 0x0D], hp: u16(dna, o + 0x0E), exp: u16(dna, o + 0x10),
        chance1: dna[o + 0x16], chance2: dna[o + 0x17],
        weak: u32(dna, o + 0x18) & 0x7FF, resist: u32(dna, o + 0x1C) & 0x7FF,
        boss: e >= 0x81, areas: {}
      });
    }
    POR.enemies = enemies;

    // sub-weapons: SP to master (skill extra data, 6 bytes each, skills 0x00-0x50)
    var ext = a9(R.skillExt, 81 * 6), sub = [];
    for (var s = 0; s <= 0x26; s++) {
      var need = u16(ext, s * 6 + 2);
      var it = items[0x150 + s];
      if (!it || !it.name || it.name === '---') continue;
      sub.push({ index: s, name: it.name, need: need });
    }
    POR.subweapons = sub;

    // quests, 37
    var qt = a9(R.quests, 37 * 0x10), quests = [];
    for (var q = 0; q < 37; q++) {
      var r = u16(qt, q * 16), mods = u16(qt, q * 16 + 4);
      quests.push({ index: q, name: name(0x627 + q), desc: text(0x64C + q),
        reward: (mods & 7) && r ? (items[r - 1] ? items[r - 1].name : '') : '', mods: mods });
    }
    POR.quests = quests;

    POR.ok = true;
    return true;
  };

  // ---- named files (the ROM's file name table), the menus' art, palettes and the 8 px font
  function fileIndex() {
    if (fntIndex) return fntIndex;
    var fnt = bytes(u32(head, 0x40), u32(head, 0x44));
    fntIndex = {};
    if (!fnt || !fatB) return fntIndex;
    (function walk(dir, path) {
      var o = (dir & 0xFFF) * 8, p = u32(fnt, o), fid = u16(fnt, o + 4);
      for (var guard = 0; guard < 4096; guard++) {
        var t = fnt[p++];
        if (!t) break;
        var n = t & 0x7F, nm = '';
        for (var i = 0; i < n; i++) nm += String.fromCharCode(fnt[p + i]);
        p += n;
        if (t & 0x80) { var sub = u16(fnt, p); p += 2; walk(sub, path + nm + '/'); }
        else { fntIndex[path + nm] = { start: u32(fatB, fid * 8), end: u32(fatB, fid * 8 + 4) }; fid++; }
      }
    })(0xF000, '/');
    return fntIndex;
  }
  /** A file by its path in the ROM, e.g. '/bc/f_zuenesel.dat'. */
  POR.file = function (path) {
    var f = fileIndex()[path];
    return f ? bytes(f.start, f.end - f.start) : null;
  };
  /** 16 colours ([r, g, b], 0-255) at a RAM address in an overlay ('arm9' for the main code). */
  POR.palette = function (ovl, addr) {
    var b = ovl === 'arm9' ? a9(addr, 32) : ovRead(ovl, addr, 32);
    if (!b) return null;
    var out = [];
    for (var i = 0; i < 16; i++) {
      var v = u16(b, i * 2);
      out.push([(v & 31) << 3, ((v >> 5) & 31) << 3, ((v >> 10) & 31) << 3]);
    }
    return out;
  };
  /** The game's 8 px font (/font/LD_font_u8.DAT): 10-byte records, a big-endian id and 8 rows of 1 bit per pixel,
   *  leftmost bit first. The first 192 (id = place) are in the text's own byte order: ids 0x00-0x5E ASCII from 0x20,
   *  0x5F-0xBE the characters of SPECIAL in its order (the accented capitals squashed to fit their marks), 0xBF none
   *  of the text's; keyed here by the character each draws. 0.46: through 0.45 by id + 0x20 as if Latin-1, so past
   *  ASCII a character drew with another's glyph (an E with an acute as an oe) or none (every lowercase accented
   *  letter); no text the panel shows uses one (tests/textenc), so nothing showed. Found by Order of Ecclesia Dual
   *  0.17, whose font is the same. Spacing: the glyph's lit columns (left .. right) plus one; a space 4. */
  POR.font8 = function () {
    var f = POR.file('/font/LD_font_u8.DAT');
    if (!f) return null;
    var glyphs = {};
    for (var k = 0; k < 192 && k * 10 + 10 <= f.length; k++) {
      var id = (f[k * 10] << 8) | f[k * 10 + 1], rows = f.subarray(k * 10 + 2, k * 10 + 10), left = 8, right = -1;
      var code = id < 0x5F ? id + 0x20 : id <= 0xBE ? SPECIAL.charCodeAt(id - 0x5F) : 0;
      if (!code) continue;
      for (var r = 0; r < 8; r++) for (var c = 0; c < 8; c++) if ((rows[r] >> (7 - c)) & 1) { left = Math.min(left, c); right = Math.max(right, c); }
      glyphs[code] = right < 0 ? { rows: rows, left: 0, w: 4 } : { rows: rows, left: left, w: right - left + 2 };
    }
    return glyphs;
  };

  /** Enemy DNA +0x18 weaknesses / +0x1C resistances, bits 0-10 (research/por-rom-format.md 2.3). */
  POR.ELEMENTS = ['Strike', 'Whip', 'Slash', 'Fire', 'Ice', 'Lightning', 'Dark', 'Holy', 'Poison', 'Curse', 'Stone'];
  POR.elementNames = function (bits) {
    return POR.ELEMENTS.filter(function (n, i) { return (bits >> i) & 1; });
  };

  /** The game's bestiary picture of an enemy (research/por-sprites.md 2): /sc/f_rireNN.dat (NN = id / 4, the same
   *  path in both releases) is a 128x128 page of 8x8 tiles, 4 bits a pixel (low nibble the even x, 0 transparent),
   *  each enemy a 64x64 quadrant (id % 4: top-left, top-right, bottom-left, bottom-right); the palette list
   *  for the file is at 0x022C16F8 + NN*0x84 in overlay 7 (USA), 4 palettes after a 4-byte header, one per
   *  quadrant. Returns { w: 64, h: 64, data: RGBA } or null. */
  var rireCache = {};
  POR.bestiary = function (id) {
    if (id < 0 || id >= 155) return null;
    var nn = Math.floor(id / 4), k = id % 4;
    var page = rireCache[nn];
    if (page === undefined) page = rireCache[nn] = POR.file('/sc/f_rire' + (nn < 10 ? '0' : '') + nn + '.dat') || null;
    var pl = ovRead(R.ov7, R.rirePal + nn * 0x84, 0x84);
    if (!page || page.length < 8192 || !pl) return null;
    var cols = [];
    for (var c = 0; c < 16; c++) {
      var v = u16(pl, 4 + k * 32 + c * 2), r = v & 31, g = (v >> 5) & 31, b = (v >> 10) & 31;
      cols.push([(r << 3) | (r >> 2), (g << 3) | (g >> 2), (b << 3) | (b >> 2)]);
    }
    var data = new Uint8ClampedArray(64 * 64 * 4);
    for (var y = 0; y < 64; y++) for (var x = 0; x < 64; x++) {
      var col = (k % 2) * 8 + (x >> 3), row = (k >> 1) * 8 + (y >> 3);
      var by = page[(row * 16 + col) * 32 + (y & 7) * 4 + ((x & 7) >> 1)], ci = (x & 1) ? by >> 4 : by & 15;
      if (!ci) continue;
      var o = (y * 64 + x) * 4;
      data[o] = cols[ci][0]; data[o + 1] = cols[ci][1]; data[o + 2] = cols[ci][2]; data[o + 3] = 255;
    }
    return { w: 64, h: 64, data: data };
  };

  // ---- sub-weapon pictures (research/por-sprites.md 4.6): the game has no menu icon per sub-weapon,
  // so each is a frame of the sub-weapon's in-game effect sprite, picked by hand (numbers only):
  // skill: [skill GFX entry (0-based), frame, frame once mastered, keep the right-most N columns or 0].
  // -1: Rocket Slash, which draws nothing of its own: a frame of Jonathan's dash (his sprite).
  var SUBWEAPON_PIC = {
    0x0A: [4, 15, 16, 0], 0x0B: [4, 4, 6, 0], 0x0C: [4, 0, 2, 0], 0x0D: [5, 1, 0, 0],
    0x0E: [4, 13, 14, 0], 0x0F: [4, 17, 18, 32], 0x10: [4, 8, 8, 0], 0x11: [6, 0, 1, 0],
    0x12: [6, 2, 3, 0], 0x13: [6, 6, 7, 0], 0x14: [6, 8, 11, 0], 0x15: [11, 0, 0, 0],
    0x16: [7, 0, 0, 0], 0x17: [7, 1, 1, 0], 0x18: [7, 8, 9, 0], 0x19: [7, 2, 2, 0],
    0x1A: [10, 1, 1, 0], 0x1B: [6, 14, 14, 0], 0x1C: [6, 17, 18, 0], 0x1D: [6, 4, 5, 0],
    0x22: [6, 5, 5, 0], 0x25: [9, 0, 0, 0], 0x26: [-1, 404, 404, 0]
  };
  /** A file by its asset number (the asset list at 0x020CDAFC in USA, 0x20 bytes each, the path at +6). */
  var assetFiles = {};
  function assetFile(idx) {
    if (assetFiles[idx] !== undefined) return assetFiles[idx];
    var b = a9(R.assets + idx * 0x20 + 6, 26), p = '';
    if (b) for (var i = 0; i < 26 && b[i]; i++) p += String.fromCharCode(b[i]);
    assetFiles[idx] = p ? { path: p, data: POR.file(p) } : null;
    return assetFiles[idx];
  }
  /** One frame of a sprite file (/so/p_*.dat, research/por-sprites.md 3.2-3.3) drawn from 128x128
   *  linear 4 bpp pages (byte y*64 + x/2, low nibble the even x, 0 transparent) and a palette list in
   *  overlay 7 (a 4-byte header, then 16-colour rows), cropped to its lit pixels. pages[n] is the page
   *  a part's page index n names. Returns { w, h, data: RGBA } or null. */
  function spriteFrame(spr, pages, palAddr, frame, keepRight) {
    if (!spr || spr.length < 0x30 || u32(spr, 0) !== 0xBEEFF00D) return null;
    var partList = u32(spr, 4), frameList = u32(spr, 0x0C), nFrames = u32(spr, 0x24);
    if (frame >= nFrames) return null;
    var fo = frameList + frame * 12, nParts = spr[fo + 3], first = partList + u32(spr, fo + 8);
    var parts = [], minx = 1e9, miny = 1e9, maxx = -1e9, maxy = -1e9;
    for (var i = 0; i < nParts; i++) {
      var o = first + i * 16;
      var p = { x: (u16(spr, o) << 16) >> 16, y: (u16(spr, o + 2) << 16) >> 16, sx: u16(spr, o + 4), sy: u16(spr, o + 6),
                w: u16(spr, o + 8), h: u16(spr, o + 10), page: spr[o + 12], flip: spr[o + 13], pal: spr[o + 14] };
      parts.push(p);
      minx = Math.min(minx, p.x); miny = Math.min(miny, p.y);
      maxx = Math.max(maxx, p.x + p.w); maxy = Math.max(maxy, p.y + p.h);
    }
    if (!parts.length) return null;
    var W = maxx - minx, H = maxy - miny, idx = new Int16Array(W * H).fill(-1), palRow = new Int16Array(W * H);
    for (var k = parts.length - 1; k >= 0; k--) {       // reverse order: the first part ends on top
      var pt = parts[k], pg = pages[pt.page];
      if (!pg) continue;
      var w = Math.min(pt.w, 128 - pt.sx), h = Math.min(pt.h, 128 - pt.sy);
      for (var yy = 0; yy < h; yy++) for (var xx = 0; xx < w; xx++) {
        var gx = pt.sx + xx, gy = pt.sy + yy, by = pg[gy * 64 + (gx >> 1)], ci = (gx & 1) ? by >> 4 : by & 15;
        if (!ci) continue;
        var dx = (pt.flip & 2) ? w - 1 - xx : xx, dy = (pt.flip & 1) ? h - 1 - yy : yy;
        var o2 = (pt.y - miny + dy) * W + (pt.x - minx + dx);
        idx[o2] = ci; palRow[o2] = pt.pal;
      }
    }
    // crop to lit pixels (and, for a long weapon, keep its right end)
    var x0 = W, y0 = H, x1 = -1, y1 = -1;
    for (var y = 0; y < H; y++) for (var x = 0; x < W; x++) if (idx[y * W + x] >= 0) {
      x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y);
    }
    if (x1 < 0) return null;
    if (keepRight && x1 - x0 + 1 > keepRight) x0 = x1 - keepRight + 1;
    var cw = x1 - x0 + 1, ch = y1 - y0 + 1, data = new Uint8ClampedArray(cw * ch * 4), pals = {};
    for (var py = 0; py < ch; py++) for (var px = 0; px < cw; px++) {
      var s = (y0 + py) * W + x0 + px, c = idx[s];
      if (c < 0) continue;
      var row = palRow[s];
      if (!pals[row]) pals[row] = ovRead(R.ov7, palAddr + 4 + row * 32, 32);
      var pb = pals[row];
      if (!pb) continue;
      var v = u16(pb, c * 2), r = v & 31, g = (v >> 5) & 31, bl = (v >> 10) & 31, d = (py * cw + px) * 4;
      data[d] = (r << 3) | (r >> 2); data[d + 1] = (g << 3) | (g >> 2); data[d + 2] = (bl << 3) | (bl >> 2); data[d + 3] = 255;
    }
    return { w: cw, h: ch, data: data };
  }
  /** A sub-weapon's picture (its effect sprite's frame; the game's mastered frame when mastered). */
  POR.subweaponPic = function (skill, mastered) {
    var pick = SUBWEAPON_PIC[skill];
    if (!pick) return null;
    var frame = mastered ? pick[2] : pick[1];
    if (pick[0] < 0) {
      // Jonathan (player list entry 0 at 0x0221E7F4, overlay 0, in USA): +0x08 palette, +0x10 GFX asset of his
      // first page (his dash frame's part is on page 21), +0x12 sprite asset
      var pl = ovRead(R.ov0, R.players, 0x14);
      if (!pl) return null;
      var spr = assetFile(u16(pl, 0x12)), page = assetFile(u16(pl, 0x10) + 21);
      if (!spr || !page || !/f_tpm15\.dat$/.test(page.path)) return null;
      var pages = []; pages[21] = page.data;
      return spriteFrame(spr.data, pages, u32(pl, 0x08), frame, pick[3]);
    }
    // the skill table's byte +4 is its effect sprite's entry + 1 (a check that this is the right ROM)
    var sk = a9(R.skill + skill * 0x18, 0x18);
    if (!sk || sk[4] - 1 !== pick[0]) return null;
    var e = ovRead(R.ov0, R.skillGfx + pick[0] * 16, 16);
    if (!e) return null;
    var gfx = assetFile(u16(e, 0)), sp = assetFile(u16(e, 2));
    if (!gfx || !sp || !gfx.data || gfx.data.length < 8192) return null;
    return spriteFrame(sp.data, [gfx.data], u32(e, 12), frame, pick[3]);
  };

  // what the status page asks of the tables (status.js, 0.61)
  POR.textOf = function (id) { return name(id); };
  /** The damage types of a weapon (its index, +0x14) and of a sub-weapon or spell (+0x0C): the bits of the icons. */
  POR.weaponTypes = function (i) { var b = i >= 0 && i < 73 ? a9(R.weapon + i * 32, 32) : null; return b ? u32(b, 0x14) : 0; };
  POR.skillTypes = function (i) { var b = i >= 0 && i < 108 ? a9(R.skill + i * 24, 24) : null; return b ? u32(b, 0x0C) : 0; };
  /** The SP that masters a sub-weapon (0: none does). */
  POR.skillNeed = function (i) { var b = i >= 0 && i < 81 ? a9(R.skillExt + i * 6, 6) : null; return b ? u16(b, 2) : 0; };

  POR.itemName = function (g) { return g >= 0 && POR.items[g] ? POR.items[g].name : ''; };
  POR.findItem = function (nm) {
    var k = nm.toLowerCase().replace(/[^a-z0-9]/g, '');
    for (var i = 0; i < POR.items.length; i++)
      if (POR.items[i].name.toLowerCase().replace(/[^a-z0-9]/g, '') === k) return POR.items[i].g;
    return -1;
  };
  POR.findEnemy = function (nm) {
    var k = nm.toLowerCase().replace(/[^a-z0-9]/g, '');
    for (var i = 0; i < POR.enemies.length; i++)
      if (POR.enemies[i].name.toLowerCase().replace(/[^a-z0-9]/g, '') === k) return i;
    return -1;
  };

  POR.areaName = function (area, sector) {
    if (area === 0) return name(CASTLE_SECTOR_TEXT[sector] || 0x5A8);
    if (area === 10) return 'BOSS RUSH';
    return AREA_TEXT[area] ? name(AREA_TEXT[area]) : '';
  };
  POR.AREAS = 13;

  /** Walks every room's entity list (area -> sector -> room -> entities in the sector's room
   *  overlay) and notes where each enemy is placed. Also maps room metadata pointers to
   *  (area, sector), so the current room pointer (RAM 0x02111768) names the place.
   *  Done once, lazily: it reads ~40 overlays. */
  POR.rooms = {};
  POR.courses = [];   // 0.56: Boss Rush's courses, each a list of rooms, each the ids of the enemies it places
  POR.placed = false;
  POR.placeEnemies = function () {
    if (POR.placed) return;
    POR.courses = [];
    var list = a9(R.areaList, 14 * 4);
    function ptr(v) { return v >= 0x02000000 && v < 0x02400000; }
    var allSectors = [], perArea = [];
    for (var area0 = 0; area0 < 13; area0++) {
      var ap = u32(list, area0 * 4), sectors = [];
      if (ptr(ap)) {
        for (var s = 0; s < 16; s++) {
          var b = a9(ap + s * 4, 4);
          if (!b) break;
          var v = u32(b, 0);
          if (!ptr(v)) break;
          sectors.push(v);
          allSectors.push(v);
        }
      }
      perArea.push(sectors);
    }
    // a sector's room list ends where the next room list (of any sector) starts
    function limitAfter(start) {
      var lim = 0x7fffffff;
      allSectors.forEach(function (v) { if (v > start && v < lim) lim = v; });
      return lim;
    }
    for (var area = 0; area < 13; area++) {
      var sectors = perArea[area];
      for (var si = 0; si < sectors.length; si++) {
        var ovn = (AREA_OVERLAYS[area] || [])[si], lim = limitAfter(sectors[si]);
        if (ovn !== undefined) ovn += R.roomOv;
        for (var r = 0; r < 256; r++) {
          var rp = sectors[si] + r * 4;
          if (rp >= lim) break;
          var rb = a9(rp, 4);
          if (!rb) break;
          var meta = u32(rb, 0);
          if (!ptr(meta)) break;
          var place = POR.rooms[meta] = { area: area, sector: si, room: r };
          // Boss Rush (0.56): a sector a course, a room a fight; who each room holds, for RUN's list
          if (area === 10) {
            (POR.courses[si] = POR.courses[si] || [])[r] = place.foes = [];
          }
          var mb = a9(meta, 0x20);
          if (!mb || ovn === undefined) continue;
          var ents = u32(mb, 0x14);
          if (!ptr(ents)) continue;
          for (var k = 0; k < 256; k++) {
            var eb = ovRead(ovn, ents + k * 12, 12);
            if (!eb || u16(eb, 0) === 0x7FFF) break;
            if (eb[5] === 1 && eb[6] < 155) {
              var en = POR.enemies[eb[6]];
              var key = area === 0 ? 'c' + si : 'a' + area;
              en.areas[key] = { area: area, sector: si };
              if (place.foes) place.foes.push(eb[6]);
            }
          }
        }
      }
      // free the room overlays of this area again: only the placements are kept
      (AREA_OVERLAYS[area] || []).forEach(function (n) { delete files[n + R.roomOv]; });
    }
    POR.placed = true;
  };

  /** The enemies placed in an area (for the castle: in the sector's named part). */
  POR.enemiesIn = function (area, sector) {
    var key = area === 0 ? 'c' + sector : 'a' + area, sameName = null, out = [];
    if (area === 0) sameName = POR.areaName(0, sector);
    POR.enemies.forEach(function (e) {
      for (var k in e.areas) {
        var p = e.areas[k];
        if (k === key || (area === 0 && p.area === 0 && POR.areaName(0, p.sector) === sameName)) { out.push(e); return; }
      }
    });
    return out;
  };

  POR.placesOf = function (e) {
    var seen = {}, out = [];
    for (var k in e.areas) {
      var p = e.areas[k], nm = POR.areaName(p.area, p.sector);
      if (nm && !seen[nm]) { seen[nm] = 1; out.push(nm); }
    }
    return out;
  };

  /** The game's drop chance in percent: ((base + rings) * (100 + LCK*1.92)) / (256 - rings*4), capped at 50. */
  POR.dropPct = function (base, lck, rings) {
    rings = rings || 0;
    if (!base) return 0;
    var p = ((base + rings) * (100 + lck * 1.92)) / (256 - rings * 4);
    return Math.min(50, p);
  };

  window.POR = POR;
})();
