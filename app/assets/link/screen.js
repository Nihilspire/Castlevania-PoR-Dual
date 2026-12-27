/* screen.js - SCREEN LOOK (0.66) for the Link page: the LCD grid of a handheld, or a CRT's scanlines, over the page's canvas. The DS screens have the
 * same from native/gfx/look.c, whose shader is this file's BODY (tools/mkglsl.py copies it).
 *
 *   PorScreen.set('off' | 'lcd' | 'crt' | 'crtflat')
 *   PorScreen.show(canvas, cw, ch, at)        after each drawing; cw x ch: the picture's own pixels (the canvas may be larger); at: {x, y, w, h, src}, the part of
 *                                             the canvas it lies on, in canvas pixels, when that's not all of it (a DS screen shown on the page: src, its picture)
 *   PorScreen.from(x, y)                      where on that part (0..1) the point seen at x, y (0..1) is: 'crt' has curved glass, 'crtflat' doesn't
 *
 * LCD: from 5 screen pixels to one of the picture's the dark line round it is shared by both sides; nearer 3 (this page on the Duo) no screen pixel would
 * lie on it, so it's the pixel's first column and row instead (0.66; our other apps don't have this yet).
 *
 * It draws on a WebGL canvas laid over the page's, which takes no touches. Without WebGL, or when its context is lost, the page's own canvas is simply seen. */
(function () {
  'use strict';
  var KINDS = { lcd: 1, crt: 2, crtflat: 3 }, kind = 0, curve = 0, top = null, gl = null, prog = null, uS, uK, dead = false, showing = false, grey = null;
  var HEAD = '#ifdef GL_FRAGMENT_PRECISION_HIGH\nprecision highp float;\n#else\nprecision mediump float;\n#endif\nvarying vec2 vUv;\nuniform vec2 uT;\n';
  var VS = 'attribute vec2 aPos;\nvarying vec2 vUv;\nvoid main(){ vUv = aPos * .5 + .5; gl_Position = vec4(aPos, 0., 1.); }\n';
  var BODY = [
    'uniform sampler2D uA;\nuniform vec4 uS;\nuniform vec3 uK;\n',
    'vec3 row(vec2 g){ float x = floor(g.x), p = g.x - x - .5, y = (floor(g.y) + .5) / uS.y; vec3 w = exp(-4.3 * vec3((p + 1.) * (p + 1.), p * p, (p - 1.) * (p - 1.)));\n',
    ' vec3 a = texture2D(uA, vec2((x - .5) / uS.x, y)).rgb, b = texture2D(uA, vec2((x + .5) / uS.x, y)).rgb, c = texture2D(uA, vec2((x + 1.5) / uS.x, y)).rgb; return (a * a * w.x + b * b * w.y + c * c * w.z) / (w.x + w.y + w.z); }\n',
    'vec3 beam(vec3 c, float p){ float w = .30 + .22 * sqrt(dot(c, vec3(.3, .59, .11))); return c * exp(-p * p / (w * w)); }\n',
    'void main(){ vec2 c = vUv * 2. - 1., b = c * (1. + uK.y * vec2(.028, .045) * c.yx * c.yx), g = (b * .5 + .5) * uS.xy, f = fract(g); vec3 d;\n',
    ' if (uK.x < 1.5) { d = texture2D(uA, vUv).rgb; d *= d; vec3 s = abs(f.x - vec3(.1667, .5, .8333)); s = min(s, 1. - s); s = exp(-s * s * 17.4);\n',
    '  vec2 e = min(f, 1. - f), w = uS.xy / uS.zw; e = mix(e, max(f - w * .5, 0.), clamp((w - .2) * 10., 0., 1.)); float l = mix(.62, 1., min(1., e.x * 6.)) * mix(.45, 1., min(1., e.y * 6.)); d *= mix(vec3(1.), (.64 + .86 * s) * l * 1.30, uK.z);\n',
    ' } else { vec3 a = row(g); float p = f.y - .5, q = p < 0. ? -1. : 1.; vec3 t = beam(a, p) + beam(row(g + vec2(0., q)), p - q);\n',
    '  float m = mod(floor(vUv.x * uS.z * .5), 3.); t *= (vec3(.78) + .52 * vec3(m < .5, m > .5 && m < 1.5, m > 1.5)) * 1.62; d = mix(a, t, uK.z);\n',
    '  d *= 1. - .24 * clamp(dot(c, c) - .6, 0., 1.) * uK.y; vec2 o = abs(b); d *= step(max(o.x, o.y), 1.); }\n',
    ' gl_FragColor = vec4(sqrt(min(d, 1.)), 1.); }\n'].join('');

  function start(cv) {
    top = document.createElement('canvas'); top.id = 'screen'; top.style.pointerEvents = 'none'; top.style.imageRendering = 'auto'; top.style.position = 'absolute'; top.style.display = 'none';
    cv.parentNode.insertBefore(top, cv.nextSibling);
    top.addEventListener('webglcontextlost', function (e) { e.preventDefault(); prog = null; hide(); tell(); });
    top.addEventListener('webglcontextrestored', function () { ready(); tell(); });
    var o = { alpha: false, antialias: false, depth: false, stencil: false };
    try { gl = top.getContext('webgl', o) || top.getContext('experimental-webgl', o); } catch (e) { gl = null; }
    if (!gl || !ready()) { dead = true; hide(); }
  }
  function ready() {
    function sh(t, s) { var x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); return x; }
    var p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, HEAD + BODY));
    gl.bindAttribLocation(p, 0, 'aPos'); gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) return false;
    prog = p; gl.useProgram(p); uS = gl.getUniformLocation(p, 'uS'); uK = gl.getUniformLocation(p, 'uK'); gl.uniform1i(gl.getUniformLocation(p, 'uA'), 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, 1);
    [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]].forEach(function (a) { gl.texParameteri(gl.TEXTURE_2D, a[0], a[1]); });
    return true;
  }
  function tell() { window.dispatchEvent(new Event('screenlook')); }
  function hide() { showing = false; if (top) top.style.display = 'none'; }

  window.PorScreen = {
    BODY: BODY,
    set: function (k) { kind = KINDS[k] || 0; if (!kind) hide(); },
    kind: function () { return kind; }, showing: function () { return showing; },
    /* for a page that's not a canvas (the menus): the look of a plain grey, 0.7, over the whole window, to multiply it by; cell: device pixels to a game
     * pixel. True when it's there. 'screenlook' on window: the context went or came back */
    pattern: function (cell) {
      if (!grey) { grey = document.createElement('canvas'); grey.width = grey.height = 1; var c = grey.getContext('2d'); c.fillStyle = 'rgb(179,179,179)'; c.fillRect(0, 0, 1, 1); }
      var d = window.devicePixelRatio || 1, w = window.innerWidth, h = window.innerHeight;
      var on = { getBoundingClientRect: function () { return { left: 0, top: 0, width: w, height: h }; }, width: 1, height: 1, parentNode: document.body, nextSibling: null };
      showing = false; this.show(on, w * d / cell, h * d / cell, { x: 0, y: 0, w: 1, h: 1, src: grey });
      if (top) top.style.position = 'fixed';
      return showing;
    },
    from: function (x, y) {
      if (!showing || !curve) return [x, y];
      var u = x * 2 - 1, v = y * 2 - 1; return [(u * (1 + 0.028 * v * v)) * 0.5 + 0.5, (v * (1 + 0.045 * u * u)) * 0.5 + 0.5];
    },
    hide: hide,
    show: function (cv, cw, ch, at) {
      if (!kind || dead) return;
      if (!top) start(cv);
      if (!prog || dead || gl.isContextLost()) return;
      var r = cv.getBoundingClientRect(), d = window.devicePixelRatio || 1;
      if (at) r = {left: r.left + at.x / cv.width * r.width, top: r.top + at.y / cv.height * r.height, width: at.w / cv.width * r.width, height: at.h / cv.height * r.height};
      var w = Math.round(r.width * d), h = Math.round(r.height * d), src = at && at.src || cv;
      cw = cw || src.width; ch = ch || src.height;
      if (w < 1 || h < 1 || src.width < 1 || src.height < 1) return;
      if (top.width !== w || top.height !== h) { top.width = w; top.height = h; }
      var s = top.style; s.left = r.left + 'px'; s.top = r.top + 'px'; s.width = r.width + 'px'; s.height = r.height + 'px';
      curve = kind === 2 ? 1 : 0;
      var px = Math.min(w / cw, h / ch);
      gl.viewport(0, 0, w, h);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src);
      var f = at && at.smooth ? gl.LINEAR : gl.NEAREST; gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, f); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, f);
      gl.uniform4f(uS, cw, ch, w, h); gl.uniform3f(uK, Math.min(kind, 2), curve, Math.max(0, Math.min(1, (px - 1.5) / 1.5)));   // under 3 screen pixels to one of the page's there's less and less room for a pattern
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      showing = true; s.display = 'block';
    }
  };
})();
