// tests/textenc (0.46): given to linktest.py as --eval by textenc.py. Every text as the panel decodes it (POR.text),
// the decoder's tables if exported, the panel's font (POR.font8: each character it has a glyph for, with the glyph's
// rows in hex), and the texts the panel shows, by kind. Its last expression, a JSON string, is what linktest.py
// prints after "eval: ".
(function () {
  if (!POR.ok) return JSON.stringify({ error: 'POR not loaded: ' + (POR.error || '') });
  var out = { region: POR.region, texts: [], special: POR.SPECIAL || null, buttons: POR.BUTTONS || null, glyphs: {},
              shown: {} };
  for (var id = 0; id <= 0x748; id++) out.texts.push(POR.text(id));
  var f = POR.font8() || {};
  Object.keys(f).forEach(function (cp) {
    var h = '';
    for (var r = 0; r < 8; r++) h += (f[cp].rows[r] | 0x100).toString(16).slice(1);
    out.glyphs[cp] = h;
  });
  function shown(kind, s) { (out.shown[kind] = out.shown[kind] || []).push(String(s)); }
  (POR.items || []).forEach(function (it) { if (it) shown('item and skill names', it.name); });
  (POR.enemies || []).forEach(function (e) { shown('enemy names', e.name); shown('enemy descriptions', e.desc); });
  (POR.quests || []).forEach(function (q) { shown('quest names', q.name); shown('quest descriptions', q.desc); });
  for (var a = 0; a < (POR.AREAS || 13); a++) shown('area names', POR.areaName(a));
  for (var t = 0x714; t < 0x714 + 52; t++) POR.speeches(t).forEach(function (sp) { shown('TALK', sp.who + ' ' + sp.text); });
  return JSON.stringify(out);
})()
