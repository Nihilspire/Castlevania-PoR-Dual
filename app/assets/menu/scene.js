/* The launcher's backdrop (0.14, the user's ask after Shantae Dual's night city): a distant castle at
 * night, in pixel art drawn here (nothing from the game). A low-resolution canvas (about 180 pixels tall)
 * behind the menu, scaled up without smoothing: a banded sky, stars that twinkle, a full moon behind a
 * castle on a crag with lit windows, mountain ridges, drifting mist and clouds, a few bats, a graveyard
 * and dead trees in front. window.sceneSleep() stops the animation while the menu is hidden. */
(function () {
  var cv = document.createElement('canvas');
  cv.id = 'scene';
  document.body.insertBefore(cv, document.body.firstChild);
  var cx = cv.getContext('2d');
  var W = 320, H = 180, still = null, tick = 0, timer = 0;

  var seed = 1;
  function rnd() { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; }
  function rect(x, c, X, Y, w, h) { x.fillStyle = c; x.fillRect(Math.round(X), Math.round(Y), Math.round(w), Math.round(h)); }
  function disc(x, c, X, Y, r) {
    x.fillStyle = c;
    for (var dy = -r; dy <= r; dy++) { var w = Math.round(Math.sqrt(r * r - dy * dy)); x.fillRect(Math.round(X - w), Math.round(Y + dy), 2 * w + 1, 1); }
  }
  function tri(x, c, X0, X1, Y, apexX, apexY) {   // a roof: base X0..X1 on row Y, point at (apexX, apexY)
    x.fillStyle = c;
    for (var y = apexY; y <= Y; y++) {
      var t = (y - apexY) / Math.max(1, Y - apexY);
      var a = apexX + (X0 - apexX) * t, b = apexX + (X1 - apexX) * t;
      x.fillRect(Math.round(a), y, Math.max(1, Math.round(b - a)), 1);
    }
  }
  function ridge(x, c, base, amp, step, s) {      // a jagged skyline from the bottom up to base +- amp
    seed = s; x.fillStyle = c;
    var y = base;
    for (var X = 0; X < W; X += step) {
      y = Math.max(base - amp, Math.min(base + amp, y + (rnd() - 0.5) * amp));
      x.fillRect(X, Math.round(y), step, H - Math.round(y));
    }
  }

  var SKY = ['#0a0920', '#0f0d2c', '#151238', '#1d1642', '#28194a', '#36204e', '#47264f', '#5a2c4e'];
  var K = '#0a0716';                                    // the castle and crag
  var windows = [];

  function layout() {
    var gy = Math.round(H * 0.66), cxs = Math.round(W * 0.80);
    return { gy: gy, cx: cxs, moonX: cxs - 4, moonY: gy - 56, moonR: Math.max(14, Math.round(H * 0.105)) };
  }

  function drawStill() {
    still = document.createElement('canvas'); still.width = W; still.height = H;
    var x = still.getContext('2d'), L = layout();
    // the sky in eight bands, darkest at the top
    for (var b = 0; b < 8; b++) rect(x, SKY[b], 0, Math.floor(b * H * 0.62 / 8), W, Math.ceil(H * 0.62 / 8) + 1);
    rect(x, SKY[7], 0, Math.floor(H * 0.62), W, H);
    // the moon: a halo of two steps, the disc, a few darker seas
    disc(x, '#2f2150', L.moonX, L.moonY, L.moonR + 6);
    disc(x, '#463066', L.moonX, L.moonY, L.moonR + 3);
    disc(x, '#f2e4bc', L.moonX, L.moonY, L.moonR);
    disc(x, '#dccb9e', L.moonX - Math.round(L.moonR * 0.35), L.moonY - Math.round(L.moonR * 0.2), Math.round(L.moonR * 0.28));
    disc(x, '#dccb9e', L.moonX + Math.round(L.moonR * 0.3), L.moonY + Math.round(L.moonR * 0.3), Math.round(L.moonR * 0.22));
    disc(x, '#e6d6aa', L.moonX + Math.round(L.moonR * 0.1), L.moonY - Math.round(L.moonR * 0.45), Math.round(L.moonR * 0.12));
    // two mountain ridges, far then near
    ridge(x, '#1e1536', Math.round(H * 0.60), Math.round(H * 0.05), 3, 11);
    ridge(x, '#140e28', Math.round(H * 0.68), Math.round(H * 0.04), 2, 23);
    // the crag under the castle
    var gy = L.gy, c = L.cx;
    x.fillStyle = K;
    for (var y = gy + 2; y < H; y++) {
      var t = (y - gy) / (H - gy), half = 30 + t * 34 + Math.sin(y * 0.9) * 2;
      x.fillRect(Math.round(c - half - 6), y, Math.round(half * 2), 1);
    }
    // the castle: a long crenellated wall, towers with pointed roofs, the keep in front of the moon
    rect(x, K, c - 34, gy - 14, 66, 18);
    for (var X = c - 34; X < c + 32; X += 3) rect(x, K, X, gy - 16, 2, 2);
    var towers = [[-38, 7, 28, 9, 1], [-25, 6, 22, 0, 0], [-12, 10, 48, 15, 1], [3, 7, 36, 11, 1], [14, 6, 25, 0, 0], [24, 8, 32, 10, 1], [33, 5, 20, 7, 1]];
    windows = [];
    towers.forEach(function (tw, i) {
      var x0 = c + tw[0], w = tw[1], top = gy - tw[2];
      rect(x, K, x0, top, w, tw[2] + 4);
      // the edge facing the moon catches a little of its light
      var facing = x0 + w / 2 < L.moonX ? x0 + w - 1 : x0;
      rect(x, '#2a1d40', facing, top, 1, tw[2] - 2);
      if (tw[3]) {
        tri(x, K, x0 - 1, x0 + w + 1, top, x0 + w / 2, top - tw[3]);
        rect(x, K, Math.round(x0 + w / 2), top - tw[3] - 3, 1, 3);       // a finial
      } else {
        for (var k = 0; k < w; k += 2) rect(x, K, x0 + k, top - 2, 1, 2);  // battlements
      }
      // one or two windows a tower
      windows.push([Math.round(x0 + w / 2) - (w > 7 ? 2 : 0), top + 4 + (i % 3)]);
      if (tw[2] > 30) windows.push([Math.round(x0 + w / 2) + (w > 7 ? 1 : 0), top + 12]);
    });
    windows.push([c - 20, gy - 8], [c - 4, gy - 6], [c + 9, gy - 9], [c + 20, gy - 7]);
    rect(x, K, c - 13, gy - 50, 1, 3);                 // a flag on the keep
    rect(x, K, c - 12, gy - 50, 3, 1);
    // a bridge from the crag to the left, its arches lit by nothing
    var by = gy + 2;
    rect(x, K, c - 72, by, 38, 3);
    for (var a = 0; a < 3; a++) {
      rect(x, K, c - 70 + a * 12, by + 3, 3, 10);
    }
    // the near ground: a hill, a graveyard of crosses and leaning stones, dead trees at both edges
    seed = 41;
    var hy = Math.round(H * 0.82);
    function ground(X) { return hy - Math.round(6 * Math.sin(X / W * Math.PI * 1.3 + 0.4) + 2 * Math.sin(X * 0.21)); }
    x.fillStyle = '#06040c';
    for (var X2 = 0; X2 < W; X2++) { var hgt = ground(X2); x.fillRect(X2, hgt, 1, H - hgt); }
    // each marker stands on the lowest ground under it, its foot a pixel into the earth (0.14: they
    // floated where the hill's ripple dipped)
    var crosses = [0.06, 0.11, 0.17, 0.24, 0.29, 0.62];
    crosses.forEach(function (f, i) {
      var X3 = Math.round(W * f), wide = i % 2 ? 2 : 4, foot = 0;
      for (var k = 0; k < wide; k++) foot = Math.max(foot, ground(X3 + k));
      foot += 1;
      if (i % 2) { rect(x, '#06040c', X3, foot - 8, 2, 8); rect(x, '#06040c', X3 - 2, foot - 6, 6, 2); }
      else { rect(x, '#06040c', X3, foot - 6, 4, 6); rect(x, '#06040c', X3 + 1, foot - 7, 2, 1); }
    });
    function tree(X4, base, h, flip) {
      x.fillStyle = '#06040c';
      x.fillRect(X4, base - h, 3, h);
      var branches = [[0.35, 9, -6], [0.5, -8, -5], [0.62, 7, -4], [0.75, -6, -6], [0.85, 4, -3]];
      branches.forEach(function (br) {
        var y0 = Math.round(base - h * br[0]), dx = br[1] * (flip ? -1 : 1), dy = br[2];
        var n = Math.abs(dx);
        for (var k = 0; k <= n; k++) x.fillRect(Math.round(X4 + 1 + dx * k / n), Math.round(y0 + dy * k / n), 1, 1);
      });
    }
    tree(Math.round(W * 0.035), H, Math.round(H * 0.42), false);
    tree(Math.round(W * 0.965), H, Math.round(H * 0.36), true);
  }

  // things that move
  var stars = [], clouds = [], bats = [];
  function scatter() {
    var L = layout();
    seed = 7; stars = [];
    for (var i = 0; i < Math.round(W * H / 700); i++) {
      var sx = Math.floor(rnd() * W), sy = Math.floor(rnd() * H * 0.55);
      if (Math.hypot(sx - L.moonX, sy - L.moonY) < L.moonR + 9) continue;
      stars.push([sx, sy, Math.floor(rnd() * 64), rnd() < 0.2 ? '#f2e4bc' : rnd() < 0.5 ? '#c8c0ff' : '#8a84c8']);
    }
    clouds = [[0.1, 0.18, 60, 3], [0.55, 0.28, 90, 4], [0.85, 0.12, 50, 2]];
    bats = [];
    for (var b = 0; b < 3; b++) bats.push({ t: -b * 90, y0: L.moonY + 6 + b * 8, amp: 4 + b * 2, speed: 0.9 + b * 0.25 });
  }
  var BAT = [['1.....1', '11.1.11', '..111..'], ['.......', '1111111', '..111..'], ['..111..', '1.111.1', '.......']];

  function frame() {
    tick++;
    if (!still) return;
    cx.drawImage(still, 0, 0);
    var L = layout();
    // stars: most steady, each a short twinkle in its own time
    stars.forEach(function (s) {
      var ph = (tick + s[2]) % 64;
      if (ph < 3) return;
      cx.fillStyle = s[3]; cx.fillRect(s[0], s[1], 1, 1);
      if (ph > 30 && ph < 35 && s[3] === '#f2e4bc') { cx.fillRect(s[0] - 1, s[1], 3, 1); cx.fillRect(s[0], s[1] - 1, 1, 3); }
    });
    // thin clouds drifting left, across the moon
    cx.fillStyle = 'rgba(24,16,44,0.72)';
    clouds.forEach(function (c) {
      var X = ((c[0] * W - tick * 0.12 * (1 + c[3] * 0.15)) % (W + c[2]) + W + c[2]) % (W + c[2]) - c[2];
      var Y = Math.round(c[1] * H);
      cx.fillRect(Math.round(X), Y, c[2], 2);
      cx.fillRect(Math.round(X + c[2] * 0.15), Y - 1, Math.round(c[2] * 0.55), 1);
      cx.fillRect(Math.round(X + c[2] * 0.3), Y + 2, Math.round(c[2] * 0.5), 1);
    });
    // mist round the castle's foot: uneven wisps drifting either way, thinning out from the crag
    var my = L.gy + 3;
    for (var k = 0; k < 6; k++) {
      var len = 14 + (k * 7) % 17, sp = (k % 2 ? 0.14 : -0.11) * (1 + k * 0.1), span = 150;
      var X3 = L.cx - span / 2 + (((k * 37 + tick * sp) % span) + span) % span - len / 2;
      var fade = 1 - Math.min(1, Math.abs(X3 + len / 2 - L.cx) / (span / 2));
      cx.fillStyle = 'rgba(130,100,150,' + (0.08 + 0.2 * fade).toFixed(2) + ')';
      cx.fillRect(Math.round(X3), my + (k % 3) * 2, len, 1 + (k % 2));
    }
    // lit windows, one now and then dimming
    windows.forEach(function (w, i) {
      var dim = ((tick >> 3) + i * 7) % 23 === 0;
      cx.fillStyle = dim ? '#7a3a20' : (i % 3 ? '#f0a040' : '#ffd070');
      cx.fillRect(w[0], w[1], 1, 2);
    });
    // bats from the castle, flapping, across the sky and round again
    cx.fillStyle = '#05030a';
    bats.forEach(function (b) {
      b.t += b.speed;
      if (b.t < 0) return;
      var X = L.cx - b.t, Y = Math.round(b.y0 - b.t * 0.18 + Math.sin(b.t / 9) * b.amp);
      if (X < -10 || Y < -6) { b.t = -60 - Math.random() * 200; return; }
      var f = BAT[Math.floor(tick / 3 + b.y0) % 3];
      for (var r = 0; r < 3; r++) for (var q = 0; q < 7; q++) if (f[r][q] === '1') cx.fillRect(Math.round(X) + q - 3, Y + r - 1, 1, 1);
    });
  }

  function resize() {
    var dpr = window.devicePixelRatio || 1, pw = window.innerWidth * dpr, ph = window.innerHeight * dpr;
    var s = Math.max(1, Math.round(ph / 180));
    W = Math.ceil(pw / s); H = Math.ceil(ph / s);
    cv.width = W; cv.height = H;
    drawStill(); scatter(); frame();
  }
  function wake() { if (!timer) timer = setInterval(frame, 100); }
  window.sceneSleep = function () { if (timer) { clearInterval(timer); timer = 0; } };
  window.sceneWake = wake;
  window.addEventListener('resize', resize);
  document.addEventListener('visibilitychange', function () { if (document.hidden) window.sceneSleep(); else wake(); });
  resize();
  wake();
})();
