// Cars that are modelled through and through (tools/blender/car_export.py): real lamps, cabin, brakes, gaps. vE.w names the part. uCarN: the normals of the fine body in the frame of the car (its left half; the right one is its
// mirror image), laid on a square, one kind of car above the other; uCarT: above the tyre (two of its normal, light in the grooves), below it for each kind the black border of the panes with its rows of dots (alpha).
#define AUTO(k) (k > 0 && k < 4)
uniform sampler2D uCarN;
#if TIER > 1
uniform sampler2D uCarT;
vec3 tyreMap(vec2 u) { return texture(uCarT, vec2(u.x, u.y * .25)).xyz; }
float borderMap(vec2 u, int k) { return texture(uCarT, vec2(u.x, (float(k) + clamp(u.y, .004, .996)) * .25)).a; }
#else
vec3 tyreMap(vec2 u) { return vec3(.5, .5, .85); }
float borderMap(vec2 u, int k) { return smoothstep(1., .44, u.y); }      // there one picture fewer is free (sixteen in all): plain tyres, and a border of the panes that fades instead of ending in dots
#endif
// roughness of a clear coat. Above .084 aluminium flakes lie under it: light.frag then lights the colour from where the paint looks
const float SOLID = .070, FLAKES = .0855;
const int A_BODY = 1, A_TYRE = 2, A_BORDER = 3, A_NET = 4, A_RIM = 5, A_STEEL = 6, A_SATIN = 7, A_BLACK = 8, A_CHROME = 9, A_CLOTH = 10, A_SOFT = 11, A_FRIT = 12, A_PLATE = 13, A_GUIDE = 14, A_AMBER = 15, A_GLOWS = 16, A_LINING = 17, A_MIRROR = 18, A_EDGE = 19;
vec3 toWorld(vec3 n) { n.xy -= vI.xy * n.z; return normalize(vec3(n.x * vYaw.x - n.y * vYaw.y, n.x * vYaw.y + n.y * vYaw.x, n.z)); }
vec3 bodyNormal(vec2 uv, float side, int k) { vec2 q = texture(uCarN, vec2(uv.x, (uv.y + float(k - 1)) / 3.)).rg; vec3 n = vec3(1. - abs(q.x) - abs(q.y), q); if (n.x < 0.) n.yz = (1. - abs(n.zy)) * vec2(n.y < 0. ? -1. : 1., n.z < 0. ? -1. : 1.); n = normalize(n); n.x *= side; return n; }
// share of a pixel that the bars of the honeycomb cover: 18.5 mm from hole to hole, bars of 3.4 mm. u in cells
float comb(vec2 u) {
    float px = max(length(dFdx(u)), length(dFdy(u))), d = 9.; u.y *= 1.7320508; for (int k = 0; k < 2; k++) { vec2 g = u + float(k) * vec2(.5, .8660254), q = abs(vec2(fract(g.x) - .5, (fract(g.y / 1.7320508) - .5) * 1.7320508)); d = min(d, max(q.x, q.x * .5 + q.y * .8660254)); }
    return mix(smoothstep(.408 - .5 * px, .408 + .5 * px, d), .334, smoothstep(.35, .9, px));
}
bool keepsOut(float a) { return a <= .004 || a < ign(gl_FragCoord.xy + 5.588 * mod(FRAME, 64.)); }
// everything but the painted steel, the plates and what is seen through (carglass.frag). true: it keeps a clear coat
bool autoPart(int part, int k, vec3 p, vec3 n, float seed, float film, vec3 dust, bool on, bool brake, int sw, float day, float dist, inout vec3 N, inout vec3 alb, inout float rough, inout vec3 emit) {
    float px = dist * 1.4 / PIXH; vec2 wq = vec2(abs(p.y - CD[k].x) < abs(p.y - CD[k].y) ? p.y - CD[k].x : p.y - CD[k].y, p.z - CD[k].w); float r = length(wq) * .3225 / CD[k].w;      // the wheel of the SUV is the common one made larger
    if (part == A_TYRE) {
        vec3 t = tyreMap(vUV); vec3 a = dFdx(vP), b = dFdy(vP); vec2 da = dFdx(vUV), db = dFdy(vUV); float D = da.x * db.y - da.y * db.x; vec2 m = t.xy * 2. - 1.;
        if (abs(D) > 1e-14 && abs(da.x) < .4 && abs(db.x) < .4) { vec3 T = (a * db.y - b * da.y) * sign(D), B = (b * da.x - a * db.x) * sign(D); T = normalize(T - N * dot(N, T)); B = normalize(B - N * dot(N, B)); N = normalize(N * sqrt(max(.05, 1. - dot(m, m))) + T * m.x + B * m.y); }
        float g = vnoise(vec2(atan(wq.y, wq.x) * 5. + seed * 9., r * 40.)), out_ = smoothstep(.27, .315, r) * step(.6, abs(n.x)), run = smoothstep(.312, .320, r); alb = mix(vec3(.0150, .0146, .0142), vec3(.026, .025, .0235), g) * mix(.25, 1., t.z);
        alb = mix(alb, vec3(.16, .148, .130), sat(.05 + out_ * (.10 + .28 * g) + run * (.16 + .20 * g) * t.z) * (.35 + .9 * film) + .02); rough = .72; alb *= mix(1., .55, smoothstep(.1, .30, wq.y)); return false;
    }
    if (part == A_RIM) {      // silver lacquer; brake dust lies deep between the spokes and round the nuts, rain and hands keep the faces clean
        float bd = hash11(seed * 27.3), g = vnoise(p.yz * 38. + seed * 5.) * .6 + vnoise(p.yz * 150.) * .4, deep = smoothstep(.095, .045, abs(p.x) - CX[k]), f = sat(deep * .55 + smoothstep(.185, .207, r) * .22 + smoothstep(.9, .4, abs(n.x)) * .25 + .06) * (.35 + .9 * bd) * (.5 + g); alb = mix(vec3(.27, .273, .277), mix(vec3(.040, .030, .023), vec3(.10, .085, .07), g), sat(f)); rough = f > .30 ? .45 : FLAKES + .02 * f; return f <= .30;
    }
    if (part == A_STEEL) { if (r < .22) { float g = vnoise(p.yz * 60.), q = max(smoothstep(.088, .078, r) * (.6 + .4 * g), smoothstep(.128, .137, r) * smoothstep(.40, .65, g) * .8); alb = mix(vec3(.42, .41, .40), vec3(.10, .042, .018), q); rough = mix(.30, .7, q); } else { alb = vec3(.40, .39, .38); rough = .34; } return false; }
    if (part == A_CHROME) { alb = vec3(.80, .81, .82); rough = .10; return false; }
    if (part == A_NET) { if (keepsOut(comb(vUV))) discard; alb = mix(vec3(.013), dust, .10 * film); rough = .5; return false; }
    if (part == A_BORDER) { if (keepsOut(borderMap(vUV, k))) discard; alb = vec3(.004); rough = .6; return false; }
    if (part == A_FRIT) { alb = vec3(.004); rough = .55; return false; }
    if (part == A_BLACK) { if (dot(N, uCam.xyz - vP) < 0.) N = -N; /* the lining of a wheel arch is seen from within: turned to the sky it caught the street lamps through the wing */ alb = mix(vec3(.004), vIC.rgb * vIC.rgb * .30, .72 * smoothstep(.0032, .0105, px)); rough = .9; return false; }      // the bottom of a gap: narrower than a pixel it only dims the paint, or it would break into dots
    if (part == A_LINING) { alb = mix(vec3(.018), dust, .25 + .3 * film); rough = .95; return false; }
    if (part == A_CLOTH) { float w = smoothstep(.0035, .001, px); alb = vec3(.034, .035, .037) * (1. - .35 * w * step(.5, fract((p.x + p.z) * 420.)) * step(.5, fract((p.y - p.z) * 420.))); rough = .95; return false; }
    if (part == A_SOFT) { alb = vec3(.019, .019, .020); rough = .55; return false; }
    if (part == A_SATIN) { float w = vnoise(p.xz * 5. + p.y * 7.); alb = mix(vC.rgb * vC.rgb * (.8 + .5 * w), dust, .09 * film); rough = mix(.42, .7, film); return false; }
    if (part == A_MIRROR) { alb = vec3(.62, .65, .68); rough = .04; emit = vec3(0); return false; }
    bool turn = (sw & (p.x > 0. ? 32 : 64)) != 0;
    if (part == A_GUIDE) { alb = vec3(.62, .63, .64); rough = .25; float ahead = sat(-p.y); if (turn) { alb = vec3(.62, .30, .08); emit = vec3(1., .36, .015) * (day * 1.6 + LAMPS * 40.); } else if (on) emit = vec3(1., .95, .87) * (day * 1.3 + LAMPS * 90.); return false; }
    if (part == A_AMBER) { alb = vec3(.55, .16, .015); rough = .2; if (turn) emit = vec3(1., .36, .015) * (day * 1.6 + LAMPS * 40.); return false; }
    if (part == A_GLOWS) { alb = vec3(.36, .012, .010); rough = .2; emit = vec3(1., .022, .016) * (brake ? day * 1.4 + LAMPS * 40. : on ? day * .3 + LAMPS * 14. : 0.); if (turn && abs(p.x) > .62) emit = vec3(1., .30, .012) * (day * 1.5 + LAMPS * 36.); return false; }
    return false;
}
