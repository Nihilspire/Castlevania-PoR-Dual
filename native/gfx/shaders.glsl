// Portrait of Ruin Dual 0.66: the graphics modes' shaders (OpenGL ES 3.0). tools/mkglsl.py turns this file into
// native/gfx/glsl.h. "//@ name" starts a part; por_gl.c puts parts together, with its #defines in front.
// Pictures are kept with row 0 at the top; only draws to the window are turned over (uFlip).
// Layer pictures ("slots") are 512 x TH: DS pixels, the view's column 0 at uM, its row 0 at V0 (por_gl.c defines both).

//@ poly_vs
layout(location=0) in highp vec4 aPos;      // x px * w, y px * w, z, w
layout(location=1) in highp vec2 aSt;
layout(location=2) in vec4 aCol;
layout(location=3) in highp uvec2 aTex;     // texture parameters; palette | emissive << 16 | sprite << 24
out highp vec2 vSt; out vec4 vCol; flat out highp uvec2 vTex;
uniform float uM; uniform float uVW;
#ifdef HI
uniform vec4 uP;                            // back plane z, w of the nearest wall, how much depth is kept, on (3D view)
out highp vec2 vPx;
#endif
void main() {
    vSt = aSt; vCol = aCol; vTex = aTex;
#ifdef HI
    vPx = aPos.xy / aPos.w;
    if (uP.w > 0.5) {
        float z = uP.x + F * uP.z * (aPos.w / uP.y - 1.0);
        gl_Position = project(vPx, z);
    } else gl_Position = vec4(aPos.x * 2.0 / uVW - aPos.w, aPos.y * 2.0 / 192.0 - aPos.w, aPos.z * 0.9999, aPos.w);
#else
    gl_Position = vec4((aPos.x + uM * aPos.w) * 2.0 / 512.0 - aPos.w, (aPos.y + float(V0) * aPos.w) * 2.0 / float(TH) - aPos.w, aPos.z * 0.9999, aPos.w);
#endif
}

//@ poly_fs
in highp vec2 vSt; in vec4 vCol; flat in highp uvec2 vTex;
layout(location=0) out vec4 oC; layout(location=1) out vec4 oM;
uniform highp usampler2D uVram, uPal;
#ifdef HI
in highp vec2 vPx;
#endif
uint b8(int a) { a &= 0x7ffff; return texelFetch(uVram, ivec2(a & 1023, a >> 10), 0).r; }
vec4 pal(int o) { uint c = texelFetch(uPal, ivec2(o & 255, min(o >> 8, 191)), 0).r;
    return vec4(float(c & 31u), float((c >> 5) & 31u), float((c >> 10) & 31u), 31.0) / 31.0; }
int wrap(int v, int n, bool rep, bool mir) {
    if (!rep) return clamp(v, 0, n - 1);
    if (mir) { v = v & (2 * n - 1); return v < n ? v : 2 * n - 1 - v; }
    return v & (n - 1);
}
vec4 texel(ivec2 p) {
    int tp = int(vTex.x), f = (tp >> 26) & 7, w = 8 << ((tp >> 20) & 7), h = 8 << ((tp >> 23) & 7), a = (tp & 0xffff) << 3;
    int po = int(vTex.y & 0xffffu) << (f == 2 ? 2 : 3);     // in colours
    int x = wrap(p.x, w, (tp & 0x10000) != 0, (tp & 0x40000) != 0), y = wrap(p.y, h, (tp & 0x20000) != 0, (tp & 0x80000) != 0);
    int i = y * w + x;
    bool z0 = (tp & 0x20000000) != 0;
    if (f == 3) { int v = int(b8(a + (i >> 1)) >> uint((i & 1) * 4)) & 15; return v == 0 && z0 ? vec4(0) : pal(po + v); }
    if (f == 4) { int v = int(b8(a + i)); return v == 0 && z0 ? vec4(0) : pal(po + v); }
    if (f == 2) { int v = int(b8(a + (i >> 2)) >> uint((i & 3) * 2)) & 3; return v == 0 && z0 ? vec4(0) : pal(po + v); }
    if (f == 1) { int v = int(b8(a + i)); int al = v >> 5; return vec4(pal(po + (v & 31)).rgb, float(al * 4 + al / 2) / 31.0); }
    if (f == 6) { int v = int(b8(a + i)); return vec4(pal(po + (v & 7)).rgb, float(v >> 3) / 31.0); }
    if (f == 7) { uint c = b8(a + i * 2) | (b8(a + i * 2 + 1) << 8u);
        return (c & 0x8000u) == 0u ? vec4(0) : vec4(float(c & 31u), float((c >> 5) & 31u), float((c >> 10) & 31u), 31.0) / 31.0; }
    // 4 x 4 blocks
    int A = a + ((y >> 2) * (w >> 2) + (x >> 2)) * 4, v = int(b8(A + (y & 3)) >> uint((x & 3) * 2)) & 3;
    int X = 0x20000 + ((A & 0x1ffff) >> 1) + (A >= 0x40000 ? 0x10000 : 0);
    int e = int(b8(X) | (b8(X + 1) << 8u)), m = e >> 14, o = po + (e & 0x3fff) * 2;
    if (v < 2) return pal(o + v);
    if (m == 2) return pal(o + v);
    if (m == 0) return v == 3 ? vec4(0) : pal(o + 2);
    if (m == 1) return v == 3 ? vec4(0) : (pal(o) + pal(o + 1)) * 0.5;
    return v == 2 ? (pal(o) * 5.0 + pal(o + 1) * 3.0) / 8.0 : (pal(o) * 3.0 + pal(o + 1) * 5.0) / 8.0;
}
void main() {
    vec4 t = vec4(1);
    if (((vTex.x >> 26u) & 7u) != 0u) {
#ifdef HI
        // whole texels, their borders smoothed over one output pixel
        highp vec2 q = vSt - 0.5, fw = max(fwidth(vSt), 1e-4), b = floor(q), k = clamp((fract(q) - 0.5) / min(fw, vec2(1.0)) + 0.5, 0.0, 1.0);
        ivec2 i = ivec2(b);
        vec4 c00 = texel(i), c10 = texel(i + ivec2(1, 0)), c01 = texel(i + ivec2(0, 1)), c11 = texel(i + ivec2(1, 1));
        c00.rgb *= c00.a; c10.rgb *= c10.a; c01.rgb *= c01.a; c11.rgb *= c11.a;
        t = mix(mix(c00, c10, k.x), mix(c01, c11, k.x), k.y);
        if (t.a < 0.004) discard;
        t.rgb /= t.a;
        if (vCol.a > 0.99 && ((vTex.x >> 26u) & 7u) != 1u && ((vTex.x >> 26u) & 7u) != 6u) { if (t.a < 0.5) discard; t.a = 1.0; }
#else
        // the DS takes a pixel's texel at the pixel's left top corner
        t = texel(ivec2(floor(vSt - 0.5 * dFdx(vSt) - 0.5 * dFdy(vSt) + 0.002)));
#endif
    }
    vec4 c = t * vCol;
    if (c.a < 0.004) discard;
#ifdef HI
    vec3 L = hiLight(vPx);
    c.rgb = fogged(c.rgb * L, 1.0, vPx);
    oC = vec4(c.rgb * c.a, c.a); oM = vec4(0.0, 0.0, 0.0, c.a);
#else
    float em = float((vTex.y >> 16u) & 255u) / 255.0, sp = float(vTex.y >> 24u) / 255.0;
    oC = vec4(c.rgb * c.a, c.a); oM = vec4(em * c.a, sp * c.a, 0.0, c.a);
#endif
}

//@ camera
#define F 430.0
uniform highp mat3 uRot; uniform highp vec4 uCam;       // pivot x y z, zoom
uniform float uFlat;                                    // 1: straight on, no camera
uniform float uFlip;
highp vec4 project(highp vec2 p, highp float z) {
    float vw = uVWc;
    if (uFlat > 0.5) return vec4(p.x * 2.0 / vw - 1.0, (p.y / 96.0 - 1.0) * uFlip, 0.0, 1.0);
    highp float s = (F + z) / F;                        // set so that it looks the same from straight on
    highp vec3 q = vec3((p.x - vw * 0.5) * s + vw * 0.5, (p.y - 96.0) * s + 96.0, z) - uCam.xyz;
    q = uRot * q + uCam.xyz - vec3(vw * 0.5, 96.0, 0.0);
    highp float w = F / uCam.w + q.z;
    return vec4(q.x * F / (vw * 0.5), q.y * F / 96.0 * uFlip, (w - 60.0) / 3940.0 * 2.0 * w - w, w);
}

//@ quad_vs
// a layer's face: p in the view's DS pixels
uniform vec4 uRect; uniform float uZ; uniform vec4 uXf; // uXf: scale about the middle, moved by (yz)
out highp vec2 vP;
void main() {
    vec2 c = vec2(gl_VertexID & 1, gl_VertexID >> 1), p = mix(uRect.xy, uRect.zw, c);
    gl_Position = project(p, uZ);
    vP = (p - vec2(uVWc * 0.5, 96.0)) * uXf.x + vec2(uVWc * 0.5, 96.0) + uXf.yz;
}

//@ light
uniform int uNL; uniform vec4 uL[10]; uniform vec3 uLC[10];   // x y reach, colour
uniform vec3 uAmb, uKC, uFogC; uniform vec3 uKey;            // key: x y (view px), on
uniform vec4 uFog;                                           // amount behind this layer, density, time, camera x
uniform sampler2D uNoise;
// light has a ceiling: lamps that stand together don't add up to white (0.69)
vec3 capped(vec3 c, float top) { float m = max(max(c.r, max(c.g, c.b)), 1e-4); return c * (top * (1.0 - exp(-m / top)) / m); }
vec3 fogged(vec3 c, float a, highp vec2 p) {
#ifdef LIT
    float n = texture(uNoise, vec2(p.x + uFog.w * 0.6 - uFog.z * 6.0, p.y) / vec2(230.0, 130.0)).r;
    float k = uFog.y * (0.35 + 0.9 * n) * (0.45 + 0.75 * clamp(p.y / 192.0, 0.0, 1.0));
    float t = exp(-uFog.x * k * 1.15);
    // what is black stays nearly black: a dark room isn't a grey one (0.69)
    float v = dot(c, vec3(0.3, 0.59, 0.11)) / max(a, 0.05);
    return c * t + uFogC * a * (1.0 - t) * (0.04 + 0.96 * smoothstep(0.03, 0.40, v));
#else
    return c;
#endif
}
vec3 hiLight(highp vec2 p) {
#ifdef LIT
    vec3 P = vec3(0.0);
    for (int i = 0; i < uNL; i++) { vec2 d = p - uL[i].xy; P += exp(-dot(d, d) / (uL[i].z * uL[i].z * 0.81)) * 0.55 * uLC[i]; }
    return (1.0 + capped(P, 0.70)) * uAmb * 1.08;
#else
    return vec3(1.0);
#endif
}

//@ face_fs
in highp vec2 vP;
layout(location=0) out vec4 oC; layout(location=1) out vec4 oB;
uniform vec2 uRows;                                     // the first and last row that was drawn
uniform sampler2D uC, uMt, uN, uS1, uS2;
uniform float uM; uniform vec4 uRefl;                   // x0 x1, whether past them is a mirror image, how much darker
uniform vec4 uLay;                                      // depth (0 play, 1 sky), kind (1 sky, 2 layer, 3 things, 4 plain), shadow strengths 1, 2
uniform vec4 uShOff; uniform vec2 uReflY;               // the same, rows
uniform float uSoft;
highp vec2 refl(highp vec2 p) {
    if (p.x < uRefl.x) p.x = 2.0 * uRefl.x - p.x; else if (p.x > uRefl.y) p.x = 2.0 * uRefl.y - p.x;
    if (p.y < uReflY.x) p.y = 2.0 * uReflY.x - p.y; else if (p.y > uReflY.y) p.y = 2.0 * uReflY.y - p.y;
    return p;
}
vec4 look(highp vec2 q, highp vec2 fw, out highp vec2 uv) {        // q: texels
    highp vec2 b = q - 0.5, k = clamp((fract(b) - 0.5) / clamp(fw, 0.02, 1.0) + 0.5, 0.0, 1.0);
    uv = (floor(b) + 0.5 + (uSoft > 0.5 ? fract(b) : k)); uv.y = clamp(uv.y, uRows.x + 0.5, uRows.y + 0.5); uv /= vec2(512.0, float(TH));
    return textureLod(uC, uv, 0.0);
}
void main() {
    highp vec2 fw = fwidth(vP), p = vP;
    if (uRefl.z > 0.5) p = refl(p);
    if (p.y < -float(V0) || p.y > float(TH - V0) || p.x < -uM || p.x > 512.0 - uM) discard;
    highp vec2 q = p + vec2(uM, float(V0)), uv;
    vec4 a = look(q, fw, uv);
    if (a.a < 0.004 && dot(a.rgb, vec3(1)) < 0.004) discard;
    vec4 m = vec4(0); float shine = 0.0;
#ifdef LIT
    if (uLay.y < 3.5) {
        m = textureLod(uMt, uv, 0.0) / max(a.a, 0.05);
        float em = clamp(m.r, 0.0, 1.0), z = uLay.x;
        float v = max(a.r, max(a.g, a.b)) / max(a.a, 0.05);
        // far off, what is nearly white shines by itself, in its own colour: the moon, lit windows
        float own = z > 0.3 ? smoothstep(0.80, 0.97, v) : 0.0;
        vec3 L;
        if (uLay.y < 1.5) L = mix(vec3(0.94), uAmb * 1.25, 0.12);
        else {
            vec2 n = (textureLod(uN, uv, 0.0).xy - 0.5) * 8.0;
            // the room's tint is for what is dark: cream stone stays cream (0.69)
            L = mix(uAmb, vec3(dot(uAmb, vec3(0.3, 0.59, 0.11))), 0.85 * smoothstep(0.45, 0.85, v)) * (1.0 + 0.12 * z); vec3 P = vec3(0.0);
            for (int i = 0; i < uNL; i++) {
                vec3 d = vec3(uL[i].xy - p, 14.0 + 46.0 * max(z, 0.0)); float r = length(d);
                float f = exp(-(r * r) / (uL[i].z * uL[i].z) * 0.9) * clamp(0.62 + (n.x * d.x + n.y * d.y) / r * 0.9 + 0.38 * d.z / r, 0.15, 1.8);
                P += f * uLC[i] * (1.0 - 0.45 * max(z, 0.0));
            }
            // less on people, and on what is bright already
            L += capped(P, 0.77) * (1.0 - 0.50 * clamp(m.g, 0.0, 1.0)) * (1.0 - 0.58 * smoothstep(0.45, 0.95, v));
            if (uKey.z > 0.5) {
                vec2 d = uKey.xy - p; float r = length(d) + 1.0;
                L += clamp(dot(n, d) / r, 0.0, 1.2) * exp(-r / 170.0) * uKC;
            }
            L += 0.16 * clamp(m.g, 0.0, 1.0);
            // white stone and windows keep their brightness
            L *= mix(1.0, max(1.0, 0.94 / max(dot(L, vec3(0.3, 0.59, 0.11)), 0.2)), smoothstep(0.45, 0.85, v));
        }
        // and pale stone is not lit to white
        if (uLay.y > 1.5) L *= mix(1.0, min(1.0, 0.98 / max(dot(L, vec3(0.3, 0.59, 0.11)), 0.2)), smoothstep(0.62, 0.82, v));
        // the soft shadow of what stands in front
        vec2 S = vec2(512.0, float(TH));
        float sh = max(textureLod(uS1, (q - uShOff.xy) / S, 0.0).a * uLay.z, textureLod(uS2, (q - uShOff.zw) / S, 0.0).a * uLay.w);
        L *= 1.0 - sh;
        L = mix(mix(L, vec3(1.15, 1.10, 1.0), em), vec3(1.0), own); em = max(em, own);
        // what is over 0.8 is eased down whole, not a channel at a time: pale blue would go grey (0.69)
        vec3 c = a.rgb * L; float top = max(c.r, max(c.g, c.b));
        a.rgb = top > 0.8 ? c * mix((0.8 + (1.0 - exp(-(top - 0.8) * 2.2)) * 0.28) / top, min(1.0, 1.0 / top), own) : c;
        a.rgb = mix(fogged(a.rgb, a.a, p), a.rgb, max(max(em * 0.75, own), uLay.y < 1.5 ? 0.5 : 0.0)); shine = own;
    }
#endif
    a.rgb *= 1.0 - uRefl.w;
    oC = a;
    oB = vec4((uLay.y < 1.5 || uLay.x > 0.55 ? 0.4 - 0.25 * shine : 0.25 + 0.75 * clamp(m.r, 0.0, 1.0)) * a.a, 0.0, 0.0, a.a);
}

//@ wall_vs
// the sides of a layer's shapes: one quad for each border between a solid and an empty DS pixel, going back from the face
uniform sampler2D uC, uMt, uN, uB;
uniform ivec4 uCells; uniform int uDir; uniform float uZ, uTh, uM; uniform vec4 uRefl; uniform vec4 uLay; uniform vec2 uReflY;
out vec3 vC; out float vD; out highp vec2 vP;
ivec2 at(ivec2 c) {
    if (uRefl.z > 0.5) {
        int x0 = int(uRefl.x), x1 = int(uRefl.y);
        if (c.x < x0) c.x = 2 * x0 - 1 - c.x; else if (c.x >= x1) c.x = 2 * x1 - 1 - c.x;
        int y0 = int(uReflY.x), y1 = int(uReflY.y);
        if (c.y < y0) c.y = 2 * y0 - 1 - c.y; else if (c.y >= y1) c.y = 2 * y1 - 1 - c.y;
    }
    return c + ivec2(int(uM), V0);
}
bool solid(ivec2 c) {
    c = at(c);
    if (c.x < 0 || c.x > 511 || c.y < 0 || c.y > TH - 1) return false;
    return texelFetch(uC, c, 0).a > 0.5 && texelFetch(uMt, c, 0).r < 0.5;
}
void main() {
    int q = gl_VertexID >> 2, k = gl_VertexID & 3;
    ivec2 c = uCells.xy + ivec2(q % uCells.z, q / uCells.z), o = uDir == 0 ? ivec2(0, -1) : ivec2(-1, 0);
    bool b = solid(c), a = solid(c + o);
    vC = vec3(0); vD = 0.0; vP = vec2(0);
    if (a == b) { gl_Position = vec4(2, 2, 2, 1); return; }
    ivec2 t = at(b ? c : c + o);
    vec2 p = vec2(c) + (uDir == 0 ? vec2(k & 1, 0) : vec2(0, k & 1));
    float th = texelFetch(uN, t, 0).b * 64.0;           // as deep as it's wide; what is broad goes all the way back
    th = uTh < 5.0 ? min(th, uTh) : max(uTh * min(pow(th / 57.0, 4.0), 1.0), min(th, 3.0));
    float dz = float(k >> 1);
    gl_Position = project(p, uZ + dz * th);
    vP = p; vD = dz * th / max(uTh, 1.0);
    vec4 e = texelFetch(uC, t, 0), bl = texelFetch(uB, t, 0);
    vC = mix(e.rgb / max(e.a, 0.05), bl.rgb / max(bl.a, 0.05), 0.5);
    float s = uDir == 0 ? (b ? 0.80 : 0.42) : 0.62;     // a top faces the light, an underside doesn't
    vC *= s;
#ifdef LIT
    vec3 L = uAmb * 1.05, P = vec3(0.0);
    for (int i = 0; i < uNL; i++) { vec2 d = p - uL[i].xy; P += exp(-(dot(d, d) + 300.0) / (uL[i].z * uL[i].z) * 0.9) * 0.85 * uLC[i] * (1.0 - 0.45 * max(uLay.x, 0.0)); }
    vC *= L + capped(P, 0.68);
#endif
}

//@ wall_fs
in vec3 vC; in float vD; in highp vec2 vP;
layout(location=0) out vec4 oC; layout(location=1) out vec4 oB;
void main() {
    vec3 c = vC * mix(1.0, 0.5, vD);
    oC = vec4(fogged(c, 1.0, vP), 1.0); oB = vec4(0.1, 0.0, 0.0, 1.0);
}

//@ full_vs
out highp vec2 vUv;
uniform float uFlip;
void main() { vUv = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(vUv.x * 2.0 - 1.0, (vUv.y * 2.0 - 1.0) * uFlip, 0.0, 1.0); }

//@ norm_fs
// a height guessed from the art (brighter is nearer, an outline rounds off), its slope, and how wide the shape is here
in highp vec2 vUv; out vec4 oC; uniform sampler2D uC; uniform float uRuns; uniform vec2 uRows;
float h(int x, int y) { vec4 c = texelFetch(uC, clamp(ivec2(gl_FragCoord.xy) + ivec2(x, y), ivec2(0, int(uRows.x)), ivec2(511, int(uRows.y))), 0); return dot(c.rgb, vec3(0.3, 0.59, 0.11)) * 0.9 + c.a * 0.9; }
float run(ivec2 d) {
    int n = 0; ivec2 p = ivec2(gl_FragCoord.xy);
    for (int i = 1; i < 34; i++) { p += d; if (p.x < 0 || p.y < int(uRows.x) || p.x > 511 || p.y > int(uRows.y)) return 64.0; if (texelFetch(uC, p, 0).a < 0.5) break; n++; }
    return float(n);
}
void main() {
    float a = h(-1, -1), b = h(0, -1), c = h(1, -1), d = h(-1, 0), e = h(1, 0), f = h(-1, 1), g = h(0, 1), i = h(1, 1);
    vec2 n = -vec2((c + 2.0 * e + i) - (a + 2.0 * d + f), (f + 2.0 * g + i) - (a + 2.0 * b + c)) / 8.0 * 3.2;
    float t = 0.0;
    if (uRuns > 0.5 && texelFetch(uC, ivec2(gl_FragCoord.xy), 0).a >= 0.5) {
        float x = run(ivec2(1, 0)) + run(ivec2(-1, 0)) + 1.0, y = run(ivec2(0, 1)) + run(ivec2(0, -1)) + 1.0;
        t = x >= 52.0 && y >= 12.0 ? 63.0 : min(x, y);      // a floor or a platform goes all the way back
    }
    oC = vec4(clamp(n / 8.0 + 0.5, 0.0, 1.0), min(t, 63.0) / 64.0, 1.0);
}

//@ thick_fs
// the width carried out to the shape's rim, where a round edge alone would be thin
in highp vec2 vUv; out vec4 oC; uniform sampler2D uC;
void main() {
    ivec2 p = ivec2(gl_FragCoord.xy); vec4 o = texelFetch(uC, p, 0); float t = o.b;
    if (t > 5.5 / 64.0) for (int y = -4; y <= 4; y++) for (int x = -4; x <= 4; x++) if (x * x + y * y <= 18) t = max(t, texelFetch(uC, clamp(p + ivec2(x, y), ivec2(0), ivec2(511, TH - 1)), 0).b);
    oC = vec4(o.rg, t, 1.0);
}

//@ blur_fs
// 13 taps; the first pass leaves out what glows (it throws no shadow)
in highp vec2 vUv; out vec4 oC; uniform sampler2D uC, uMt; uniform vec2 uStep, uRows; uniform float uSig, uCut;
void main() {
    vec4 s = vec4(0); float w = 0.0;
    for (int i = -6; i <= 6; i++) {
        float k = exp(-float(i * i) / (2.0 * uSig * uSig)); vec2 u = vUv + uStep * float(i); u.y = clamp(u.y, uRows.x, uRows.y); vec4 c = textureLod(uC, u, 0.0);
        if (uCut > 0.5) c *= 1.0 - clamp(textureLod(uMt, u, 0.0).r / max(c.a, 0.05), 0.0, 1.0);
        s += c * k; w += k;
    }
    oC = s / w;
}

//@ bright_fs
in highp vec2 vUv; out vec4 oC; uniform sampler2D uC, uMt; uniform vec2 uStep;
void main() {
    vec3 s = vec3(0);
    for (int i = 0; i < 4; i++) { vec2 u = vUv + uStep * (vec2(i & 1, i >> 1) - 0.5) * 2.0;
        s += clamp(textureLod(uC, u, 0.0).rgb - 0.70, 0.0, 1.0) * 2.0 * (0.35 + 0.65 * textureLod(uMt, u, 0.0).r); }
    oC = vec4(s * 0.25, 1.0);
}

//@ finish_fs
in highp vec2 vUv; out vec4 oC;
uniform sampler2D uC, uB1, uB2; uniform float uShaft; uniform highp float uTime;
void main() {
    vec3 c = textureLod(uC, vUv, 0.0).rgb;
#ifdef LIT
    highp vec2 p = vUv * vec2(uVWc, 192.0);
    vec3 b = textureLod(uB1, vUv, 0.0).rgb * 0.55 + textureLod(uB2, vUv, 0.0).rgb * 0.75;
    // and what is black in front of a bright sky stays black
    b *= 0.32 + 0.68 * smoothstep(0.02, 0.25, dot(c, vec3(0.3, 0.59, 0.11)));
    vec3 h = vec3(0.0);
    for (int i = 0; i < uNL; i++) { vec2 d = p - uL[i].xy; h += exp(-dot(d, d) / (uL[i].z * uL[i].z * 0.1764)) * 0.13 * uLC[i]; }
    b += capped(h, 0.17);
    // a glow falls round a bright thing, not on it: the moon would lose its colour (0.69)
    b *= 1.0 - 0.85 * smoothstep(0.48, 0.80, max(c.r, max(c.g, c.b)));
    if (uShaft > 0.0) {
        // a sunbeam shows on things, not on the black between them
        vec2 o = vec2(5.0, 0.0) / vec2(uVWc, 192.0).xx, o2 = vec2(0.0, 5.0 / 192.0);
        vec3 near = c + textureLod(uC, vUv + o, 0.0).rgb + textureLod(uC, vUv - o, 0.0).rgb + textureLod(uC, vUv + o2, 0.0).rgb + textureLod(uC, vUv - o2, 0.0).rgb;
        float on = smoothstep(0.03, 0.22, dot(near, vec3(0.06, 0.118, 0.022)));
        float a = atan(p.y + 30.0, p.x - uKey.x + 60.0);
        b += (0.5 + 0.5 * sin(a * 23.0 + 0.4 + uTime * 0.2)) * (0.5 + 0.5 * sin(a * 9.0 + 1.0)) * exp(-p.y / 150.0) * uShaft * on * uKC;
    }
    c = 1.0 - (1.0 - clamp(c, 0.0, 1.0)) * (1.0 - clamp(b, 0.0, 0.95));
    vec2 q = vUv * 2.0 - 1.0;
    c *= 1.0 - 0.15 * clamp(q.x * q.x * 0.7 + q.y * q.y * 0.6 - 0.25, 0.0, 1.0);
    float g = dot(c, vec3(0.3, 0.59, 0.11));
    c = (g + (c - g) * 1.10) * 1.04 - 0.012;
    c /= max(1.0, max(c.r, max(c.g, c.b)));
#endif
    oC = vec4(clamp(c, 0.0, 1.0), 1.0);
}

//@ dust_vs
uniform vec4 uDust; uniform highp vec2 uScroll; uniform vec3 uDustC; uniform float uFlip; // output height, time, count
uniform sampler2D uC;                       // the scene: no dust over an empty black room
out vec3 vCol;
float h1(float n) { return fract(sin(n * 12.9898) * 43758.5453); }
void main() {
    float i = float(gl_VertexID), v = h1(i + 0.31), s = h1(i + 0.77), t = uDust.y;
    vec2 p = vec2(h1(i + 0.11) + t * (0.02 + 0.03 * v) + 0.01 * sin(t * 1.3 + i), h1(i + 0.53) - t * 0.03 * (0.3 + v)) - uScroll * (0.6 + 0.6 * v);
    p = fract(p);
    vec2 q = p * vec2(uVWc, 192.0); float n = 0.35;
    for (int k = 0; k < uNL; k++) { vec2 d = q - uL[k].xy; n += exp(-dot(d, d) / (uL[k].z * uL[k].z * 1.44)) * 0.9; }
    float edge = min(1.0, min(min(p.x, 1.0 - p.x), min(p.y, 1.0 - p.y)) * 16.0);
    vec3 c = vec3(0.0);
    for (int k = 0; k < 9; k++) c += textureLod(uC, p + vec2(float(k % 3 - 1), float(k / 3 - 1)) * vec2(0.022, 0.04), 0.0).rgb;
    float on = smoothstep(0.02, 0.12, dot(c, vec3(0.3, 0.59, 0.11)) / 9.0);
    vCol = uDustC * (0.25 + 0.6 * v) * min(n, 1.4) * 0.8 * edge * on;
    gl_Position = vec4(p.x * 2.0 - 1.0, (p.y * 2.0 - 1.0) * uFlip, 0.0, 1.0);
    gl_PointSize = (0.35 + s * s * 1.1) * uDust.x / 192.0 * 4.0;
}

//@ dust_fs
in vec3 vCol; out vec4 oC;
void main() { vec2 d = (gl_PointCoord - 0.5) * 4.0; oC = vec4(vCol * exp(-dot(d, d)), 0.0); }
