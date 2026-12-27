/* made from app/assets/link/screen.js by tools/mkglsl.py: change that file, not this one */
#define GLSL_look \
"uniform sampler2D uA;\nuniform vec4 uS;\nuniform vec3 uK;\n" \
"vec3 row(vec2 g){ float x = floor(g.x), p = g.x - x - .5, y = (floor(g.y) + .5) / uS.y; vec3 w = exp(-4.3 * vec3((p + 1.) * (p + 1.), p * p, (p - 1.) * (p - 1.)));\n" \
" vec3 a = texture2D(uA, vec2((x - .5) / uS.x, y)).rgb, b = texture2D(uA, vec2((x + .5) / uS.x, y)).rgb, c = texture2D(uA, vec2((x + 1.5) / uS.x, y)).rgb; return (a * a * w.x + b * b * w.y + c * c * w.z) / (w.x + w.y + w.z); }\n" \
"vec3 beam(vec3 c, float p){ float w = .30 + .22 * sqrt(dot(c, vec3(.3, .59, .11))); return c * exp(-p * p / (w * w)); }\n" \
"void main(){ vec2 c = vUv * 2. - 1., b = c * (1. + uK.y * vec2(.028, .045) * c.yx * c.yx), g = (b * .5 + .5) * uS.xy, f = fract(g); vec3 d;\n" \
" if (uK.x < 1.5) { d = texture2D(uA, vUv).rgb; d *= d; vec3 s = abs(f.x - vec3(.1667, .5, .8333)); s = min(s, 1. - s); s = exp(-s * s * 17.4);\n" \
"  vec2 e = min(f, 1. - f), w = uS.xy / uS.zw; e = mix(e, max(f - w * .5, 0.), clamp((w - .2) * 10., 0., 1.)); float l = mix(.62, 1., min(1., e.x * 6.)) * mix(.45, 1., min(1., e.y * 6.)); d *= mix(vec3(1.), (.64 + .86 * s) * l * 1.30, uK.z);\n" \
" } else { vec3 a = row(g); float p = f.y - .5, q = p < 0. ? -1. : 1.; vec3 t = beam(a, p) + beam(row(g + vec2(0., q)), p - q);\n" \
"  float m = mod(floor(vUv.x * uS.z * .5), 3.); t *= (vec3(.78) + .52 * vec3(m < .5, m > .5 && m < 1.5, m > 1.5)) * 1.62; d = mix(a, t, uK.z);\n" \
"  d *= 1. - .24 * clamp(dot(c, c) - .6, 0., 1.) * uK.y; vec2 o = abs(b); d *= step(max(o.x, o.y), 1.); }\n" \
" gl_FragColor = vec4(sqrt(min(d, 1.)), 1.); }\n"
