// Vehicles: cabins behind the glass, clear coat with a winter's road film, lamps. models.cpp writes the kind of vehicle into the last extra byte of every vertex:
// see car_kinds.glsl. vI.w holds the switches of one car: 1 lights, 2 brakes.
// Model space: front at -y, left (the driver) at +x.
#include "car_kinds.glsl"
#define TRUCKS(k) ((k > 8 && k < 12) || k == 16)
#define WORKS(k) ((k > 3 && k < 8) || k > 16 || TRUCKS(k))
#define HOLD(k) (k == 5 || k == 17 || TRUCKS(k))
#define BUSES(k) (k == 7 || k > 17)
#define PAIR(k) (k == 16 || k == 18)
void carBox(vec3 o, vec3 iv, vec3 c, vec3 h, vec3 col, inout float t, inout vec3 hit) {
    vec3 a = (c - o) * iv, b = abs(iv) * h, n = a - b, f = a + b; float t0 = max(n.x, max(n.y, n.z)), t1 = min(f.x, min(f.y, f.z));
    if (t0 < t1 && t0 > 0. && t0 < t) {
        vec3 e = abs(o + t0 / iv - c) / h; float hi = max(e.x, max(e.y, e.z)), lo = min(e.x, min(e.y, e.z)), mid = e.x + e.y + e.z - hi - lo; if (pow(mid, 7.) + pow(lo, 7.) > 1.) return;      // upholstery: corners rounded, edges in shade
        t = t0; hit = col * (t0 == n.z ? 1.5 : t0 == n.x ? .85 : .7) * (1. - .55 * smoothstep(.62, 1., mid));
    }
}
// what the eye meets behind a car window: seats, dashboard, door linings, and the street beyond through the panes opposite. o, d in model space
vec3 cabin(vec3 o, vec3 d, int k, float seed) {
    vec4 A = CA[k], B = CB[k], C = CC[k]; d = mix(d, vec3(1e-4), lessThan(abs(d), vec3(1e-4))); vec3 iv = 1. / d; float h = hash11(seed * 53.7), t = 1e9; vec3 sky = uFogCol.rgb;
    vec3 trim = h < .62 ? vec3(.030, .031, .034) : h < .88 ? vec3(.075, .075, .078) : vec3(.16, .13, .095), hit = vec3(0); if (k == 7) trim = vec3(.035, .10, .26); if (WORKS(k)) trim = min(trim, vec3(.05, .08, .24)); float y0 = B.x - .62;
    vec3 lo = vec3(-A.x, y0, A.y), hi = vec3(A.x, B.y, A.z), e = (mix(lo, hi, step(0., d)) - o) * iv; float te = min(e.x, min(e.y, e.z)); vec3 p = o + d * te;
    if (BUSES(k)) {       // rows of seats on both sides, only those near the ray
        float fl = A.y - .42;
        float i0 = floor((o.y + d.y * (.55 - o.x * sign(d.x)) * abs(iv.x) - B.z) / B.w + .5); for (float i = max(0., i0 - 3.); i < min(k == 7 ? 11. : k == 19 ? 10. : 13., i0 + 4.); i++) for (float s = -1.; s < 2.; s += 2.) { float y = B.z + i * B.w; if (k == 7 && s < 0. && abs(y - 1.75) < .8) continue; carBox(o, iv, vec3(s * .72, y, 1.25 + fl), vec3(.42, .035, .37), trim, t, hit); carBox(o, iv, vec3(s * .72, y - .22, .88 + fl), vec3(.42, .22, .04), trim, t, hit); }
        if (k == 7) for (float i = -2.; i < 3.; i++) carBox(o, iv, vec3(.28 * (mod(i, 2.) * 2. - 1.), i * 1.55, 1.4), vec3(.017, .017, 1.), vec3(.55, .38, .04), t, hit);
    } else {
        carBox(o, iv, vec3(0., B.x - .32, A.w - .14), vec3(A.x, .32, .16), min(trim, vec3(.05)), t, hit);      // dashboard, binnacle, wheel
        carBox(o, iv, vec3(.36, B.x - .12, A.w + .05), vec3(.17, .10, .045), vec3(.018), t, hit); float cz = A.w - .06, ty = (B.x + .20 - .35 * (o.z - cz) - o.y) / (d.y + .35 * d.z); vec3 q = o + d * ty; float r = length(vec2(q.x - .36, (q.z - cz) * 1.06)); if (ty > 0. && ty < t && (abs(r - .175) < .014 || (r < .17 && (r < .05 || abs(q.z - cz) < .016)))) { t = ty; hit = vec3(.022); }
        for (float i = 0.; i < C.x; i++) {
            float y = B.z + i * B.w, back = C.y - .30 - i * .015, hs = i < .5 ? .37 : .44, wd = i < .5 ? .235 : k == 6 ? .40 : .66; if (i > .5 && k != 6) hs = 0.;
            for (float s = -1.; s < 2.; s += 2.) { carBox(o, iv, vec3(s * hs, y + .05, back), vec3(wd, .055, .30), trim, t, hit); carBox(o, iv, vec3(s * hs, y - .24, back - .32), vec3(wd, .25, .07), trim, t, hit); carBox(o, iv, vec3(s * (i < .5 ? .37 : .44), y + .07, C.y + .10), vec3(.125, .04, .075), trim, t, hit); }
        }
        if (k == 4) carBox(o, iv, vec3(0., B.z + .16, C.y + .02), vec3(A.x, .012, .02), vec3(.3), t, hit);      // rim of the partition behind the driver
        carBox(o, iv, vec3(0., B.x - .40, A.z - .07), vec3(.11, .02, .032), vec3(.02), t, hit);              // mirror
    }
    vec3 c; float up = smoothstep(.10, .62, d.z);
    const float IN = .34;      /* a cabin gets about a tenth of the daylight: in the film seats are hardly made out */ if (t < te) { p = o + d * t; c = hit * (.45 + .75 * smoothstep(A.y, A.w + .1, p.z)) * (BUSES(k) ? 1. : IN); if (k == 7) c *= 1.5; }
    else {
        bool open = false; if (te == e.z) c = d.z > 0. ? vec3(.34, .335, .32) * (BUSES(k) ? .7 : .7 * IN) : trim * .5 * IN;
        else if (te == e.x) { float bp = B.z + .16; open = p.z > A.w && p.z < A.z - .09 && (k > 17 ? true : k == 7 ? abs(fract((p.y + .36) / 1.54) - .5) < .47 : abs(p.y - bp) > .05 && p.y < B.y - .12 && !(HOLD(k) ? p.y > CB[k].y - .17 : false)); c = trim * (.5 + .4 * step(A.w - .22, p.z)) * (BUSES(k) ? 1. : IN); }
        else open = !(BUSES(k) && d.y > 0.) && p.z > A.w + (d.y < 0. ? -.02 : .06) && p.z < A.z - .06 && abs(p.x) < A.x - .12 && (d.y < 0. || !HOLD(k));
        if (open) c = mix(vec3(.028), vec3(.62), up * up) * mix(vec3(1), vec3(.93, .97, 1.), up) * (p.y > C.z ? C.w : 1.); else if (!(te == e.z)) c *= .8;
    }
    vec3 L = sky * .75; if (k == 7) L += vec3(.86, .95, 1.) * LAMPS * 46. * (t < te || te != e.z ? 1. : 2.) * step(0., float(k)); return c * L;
}
float roadFilm(vec3 p, vec3 n, int k, float seed) {       // 0 clean .. 1: grey water thrown up from the road and dried, most behind the wheels
    float g = vnoise(vec2(p.y * 2.7 + seed * 61., p.z * 6. + p.x * 2.)) * .6 + vnoise(vec2(p.y * 13. + p.x * 11., p.z * 21. + seed * 9.)) * .4, am = WORKS(k) && k != 4 ? mix(.62, 1.05, hash11(seed * 91.3)) : mix(.03, .80, pow(hash11(seed * 91.3), 6.)), D = CD[k].z * (TRUCKS(k) ? 1.25 : 1.); float f = smoothstep(D * 1.45, D * .25, p.z + .34 * (g - .5));
    vec2 yb = vec2(p.y) - CD[k].xy; vec2 w = smoothstep(vec2(.12), vec2(.42), yb) * smoothstep(vec2(1.25), vec2(.40), yb); f = max(f, .85 * max(w.x, w.y) * smoothstep(D * 1.7, D * .5, p.z + .4 * (g - .5))); if (n.y > .5) f = max(f, .55 * smoothstep(D * 2.1, D * .5, p.z + .3 * (g - .5)));
    return sat(f * (.55 + .75 * g) + .10 * smoothstep(.45, .8, g)) * am;
}
// dirt washed down by rain from the edge of the roof, from under seams, ribs and handles: thin upright runs. 0 .. 1
float runs(vec3 p, vec3 n, int k, float seed, float px) {
    if (abs(n.z) > .5) return 0.; float u = abs(n.x) > .6 ? p.y : p.x + 7.3, top = CA[k].z + (TRUCKS(k) ? .85 : .1), am = WORKS(k) && k != 4 ? .9 : .28 * step(.6, hash11(seed * 63.1)); if (px > .05) return 0.;
    float a = vnoise(vec2(u * 31. + seed * 77., p.z * .9)), b = vnoise(vec2(u * 9. + seed * 23., p.z * .5 + 4.)), from = CA[k].w - .11 - .5 * hash11(floor(u * 2.6) + seed * 19.), l = p.z > from ? smoothstep(1.5, .0, top - p.z) : smoothstep(.75, .0, from - p.z);
    return am * smoothstep(.60, .95, a * .7 + b * .45) * l * smoothstep(.05, .012, px);
}
// signed distance to the outline of a lamp, negative within
float lampEdge(vec2 q, int i, bool tail) { float d = 9.; bool in_ = false; for (int j = 0; j < 6; j++) { int m = j == 5 ? 0 : j + 1; vec2 a = tail ? CT[i + j] : CH[i + j], b = tail ? CT[i + m] : CH[i + m], e = b - a, w = q - a; vec2 h = w - e * clamp(dot(w, e) / max(dot(e, e), 1e-9), 0., 1.); d = min(d, dot(h, h)); if ((a.y > q.y) != (b.y > q.y) && q.x < e.x * w.y / e.y + a.x) in_ = !in_; } return in_ ? -sqrt(d) : sqrt(d); }
// tail lamp seen into: a row of deep bowls with flutes, the light guide round them, a clear strip for reversing on some. q: place on the tray, e: distance to the outline there
vec3 tailTray(vec2 q, float e, int k, float px, out float glow) {
    vec2 a = vec2(9.), b = vec2(-9.); for (int j = 0; j < 6; j++) { a = min(a, CT[k * 6 + j]); b = max(b, CT[k * 6 + j]); } vec2 h = max(b - a, vec2(.01)), u = (q - a) / h; bool tall = h.y > h.x; float n = max(1., floor((tall ? h.y : h.x) / .095 + .5)), c = fract((tall ? u.y : u.x) * n) - .5, w = (tall ? u.x : u.y) - .5;
    float bowl = smoothstep(1.05, .05, c * c * 4. + w * w * 3.4), flute = mix(.5 + .5 * sin((tall ? q.y : q.x) * 850.), .5, smoothstep(.0012, .0035, px)), wall = smoothstep(.44, .47, abs(c)) * (1. - smoothstep(.004, .02, px)), guide = smoothstep(.0045 + px, .0, abs(e + .019) - .004);
    vec3 red = vec3(.46, .013, .015), t = red * (.07 + (.20 + .75 * flute) * bowl * (.55 + .6 * smoothstep(.75, .1, u.y))); t = mix(t, red * .05, wall); t += vec3(.35, .22, .20) * smoothstep(.05, .0, abs(c * c + (w - .16) * (w - .16) - .012)) * bowl * .22 * (1. - smoothstep(.002, .008, px));
    if (u.y < .17 && !tall) t = red * (.35 + .35 * mix(step(.5, fract(q.x * 95.)) * step(.5, fract(q.y * 95.)), .3, smoothstep(.002, .006, px)));      // reflector along the foot
    if ((k == 1 || k == 3 || k == 8 || k == 14 || k == 5 || k == 6) && abs(u.y - .40) < .115 && (tall || u.x < .55)) { t = vec3(.44, .44, .43) * (.35 + .65 * flute) * (1. - .7 * smoothstep(.085, .115, abs(u.y - .40))); bowl *= .15; }
    t = mix(t, vec3(.50, .030, .030), guide * .8); glow = max(guide, .55 * bowl); return t;
}
// ---- number plates: 5 x 7 dot letters, joined up and thresholded
const int PA[33] = int[33](145909950, 136306944, 154431682, 158425249, 266635800, 145842855, 154297660, 10647681, 154297526, 87188678, 38029692, 154297599, 137388222, 137388287, 154297599, 19023103, 170942654, 16909439, 133193760, 71631999, 135274623, 4653439, 33686143, 19023103, 86394111, 154297510, 4178049, 135274559, 68161567, 135143487, 42076771, 10355203, 162688225);
const int PB[9] = int[9](826671166, 53557520, 914103862, 21052962, 1090617203, 109018944, 1057043014, 56835871, 67);
float dot57(int g, ivec2 c) { if (g < 0 || c.x < 0 || c.x > 4 || c.y < 0 || c.y > 6) return 0.; return float((c.x < 4 ? PA[g] >> (7 * c.x + c.y) : PB[g / 4] >> (8 * (g % 4) + c.y)) & 1); }
int plateChar(int i, int style, float seed) { float h = hash12(vec2(seed * 917., float(i) * 3.7 + 1.)); int d = int(h * 9.99), l = 10 + int(h * 22.99); if (style == 0) return i < 3 ? (i == 0 ? 17 + int(h * 3.99) : l) : i == 3 ? -1 : d; if (style == 1) return i == 0 ? 26 : i == 7 ? 12 : d; if (style == 2) return i < 5 ? d : i == 5 ? -1 : l; return i == 2 ? 7 : i == 3 ? 19 : i == 4 ? 4 : i == 5 ? 2 : -1; }
float plateText(vec3 p, vec3 n, int k, float seed, float px) { vec2 q = n.y < 0. ? vec2(p.x, p.z - CN[k].x) : vec2(CN[k].z - p.x, p.z - CN[k].y); if (abs(q.y) > .040 || abs(q.x) > .134) return 0.; float w = .0335, i = floor((q.x + .134) / w); int g = plateChar(int(i), int(CN[k].w), seed);
    vec2 c = vec2((q.x + .134 - i * w) / .0053 - .7, (.033 - q.y) / .0094) - .5, f = fract(c); ivec2 a = ivec2(floor(c)); float v = mix(mix(dot57(g, a), dot57(g, a + ivec2(1, 0)), f.x), mix(dot57(g, a + ivec2(0, 1)), dot57(g, a + ivec2(1, 1)), f.x), f.y), e = max(.10, px * 70.); return mix(smoothstep(.42 - e, .42 + e, v), g < 0 ? 0. : .42, smoothstep(.006, .02, px)); }
// a private plate: navy on gold, or navy on white as issued since 2020, with the name of the state above the number
vec3 plateFace(vec3 p, vec3 n, int k, float seed, float px, vec2 q) {
    bool wh = hash11(seed * 23.7) < .36; vec3 g = wh ? vec3(.80, .81, .82) : vec3(.84, .40, .022), navy = vec3(.006, .014, .075), c = mix(g, navy, plateText(p, n, k, seed, px)); float head = step(.049, q.y); if (!wh) c = mix(c, navy, head); else c = mix(c, navy, step(q.y, -.062) * step(-.069, q.y) * .75);
    vec2 a = vec2((q.x + .058) / .0145, (.0675 - q.y) / .0021); if (head > .5 && a.x > 0. && a.x < 8.) { int i = int(a.x), gl = i == 0 ? 22 : i == 1 ? 14 : i == 2 ? 29 : i == 3 ? -1 : i == 4 ? 31 : i == 5 ? 0 : i == 6 ? 24 : 19; float v = dot57(gl, ivec2(floor(vec2(fract(a.x) * 6.9, a.y)))); c = mix(c, wh ? navy : g, mix(v, gl < 0 ? 0. : .4, smoothstep(.0008, .003, px))); }
    return c;
}
// roughness of a clear coat. Above .084 aluminium flakes lie under it: light.frag then lights the colour from where the paint looks
const float SOLID = .070, FLAKES = .0855;
// true: the surface keeps its clear coat and is reflected by mirror.frag
bool shadeCar(int mat, int k, vec3 V, float dist, inout vec3 N, inout vec3 alb, inout float rough, inout vec3 emit) {
    if (k > 19) return false;      // a bicycle
    vec3 p = vL, n = vLN; float seed = vI.z; int sw = int(vI.w + .5); bool on = (sw & 1) != 0, brake = (sw & 2) != 0; vec3 dl = vec3(-V.x * vYaw.x - V.y * vYaw.y, V.x * vYaw.y - V.y * vYaw.x, -V.z); dl.z -= dot(dl.xy, vI.xy); float nv = sat(dot(N, V)), day = dot(uFogCol.rgb, vec3(.33));
    if (IS(CARGLASS)) {
        if (n.y > .8 && p.y < 0.) { alb = vec3(.62, .65, .68); rough = .04; emit = vec3(0); return false; }      // door mirrors
        float tint = p.y > CC[k].z && abs(n.z) < .75 && n.y > -.2 ? CC[k].w : k == 4 ? .6 : .9; vec3 c = cabin(p + dl * .02, dl, k, seed) * tint * vec3(.93, 1., .97);
        if (n.y < -.3 && !BUSES(k) && hash11(seed * 29.3) < .6) { vec2 q = vec2(p.x - CA[k].x * .80, p.z - CA[k].w - .13); if (abs(q.y) < .036) { if (abs(q.x) < .024) c = vec3(.40, .39, .36) * day * .12; else if (abs(q.x + .062) < .026) c = vec3(.06, .10, .18) * day * .16; } }      // registration and inspection stickers
        if (n.y < -.3 && !BUSES(k) && (sw & 17) == 0 && hash11(seed * 83.9) < .035) { vec2 q = mat2(.96, .28, -.28, .96) * vec2(p.x + .22, p.z - CA[k].w - .10); if (abs(q.x) < .10 && abs(q.y) < .038) { c = (abs(q.x) < .085 && abs(abs(q.y) - .012) < .005 ? vec3(.30, .11, .02) : vec3(.80, .30, .035)) * day * .8; emit = c; alb = vec3(.10, .04, .006); rough = .55; return false; } }      // a parking ticket in its orange envelope under the wiper
        bool ws = n.z > .22 && n.z < .9 && abs(n.x) < .75; float dust = 0.; if (ws) { float w = vnoise(p.xy * 2.3 + seed * 31.) * .6 + vnoise(p.xy * 11. + seed * 7.) * .4; vec2 a = vec2(p.x - (p.x > -.12 ? .46 : -.14), p.y - (n.y < 0. ? CB[k].x - .30 : 99.)); float r = length(a * vec2(1., 1.25)), swept = n.y < 0. ? smoothstep(.66, .62, r) * step(0., a.y) : 0.; dust = (.35 + .9 * w) * mix(1., .35, swept) * mix(.3, 1., hash11(seed * 41.7)); }      // dust and dried rain, thin where the wipers reach
        c = mix(c, vec3(.9, .95, 1.) * day, dust * (abs(n.x) > .6 ? .010 : .026)); emit = c * (1. - pow(1. - nv, 5.)) * .92; alb = ws ? vec3(.150, .164, .168) : tint < .85 ? vec3(.050, .054, .053) : vec3(.046, .051, .050); rough = .04; return false;      // raked panes carry a coat that keeps the sun's heat out and mirrors more
    }
    float f = roadFilm(p, n, k, seed); vec3 film = mix(vec3(.105, .098, .088), vec3(.27, .265, .25), smoothstep(.35, .75, vnoise(p.yz * vec2(1.3, 9.) + seed * 17.)));
    if (IS(CARPAINT)) {
        float lum = dot(alb, vec3(.33)); bool flake = !WORKS(k) && (lum < .30 ? lum > .035 || hash11(seed * 37.1) > .45 : lum < .50); vec3 deep = alb * alb / max(max(alb.r, max(alb.g, alb.b)), 1e-3); if (!WORKS(k)) alb = mix(alb, deep, .45);      // through the lacquer light meets the colour twice
        { float F = .04 + .96 * pow(1. - nv, 5.); alb *= (1. - F) * 1.04; }      // what the lacquer mirrors never reaches the colour below it
        alb *= (flake ? .92 : .84) + (flake ? .08 : .16) * smoothstep(-.35, .55, n.z);      // flanks face the cars, walls and road across the way more than the sky, which the lights here know only roughly
        if (n.z < .6) alb *= mix(flake ? .90 : .80, 1., smoothstep(.10, .92, p.z / CA[k].w));      // low on the doors there is only dark road to look at
        if (flake) { float px = dist * 1.4 / PIXH, w = smoothstep(.0011, .0004, px); if (w > 0.) { vec2 o = floor((abs(n.x) > .6 ? p.yz : abs(n.y) > .6 ? p.xz : p.xy) * 1100.); alb *= 1. + w * .55 * (hash12(o + seed * 91.) - .5); } }      // the flakes themselves, from a step away
        { float px = dist * 1.4 / PIXH; vec2 q = abs(n.x) > .6 ? vec2(p.y * 1.5, p.z * 4.2) : p.xy * vec2(2.4, 1.7); q += seed * 37.; N += (vec3(vnoise(q), vnoise(q.yx + 5.3), vnoise(q * 1.3 + 9.)) - .5) * .012 + (vec3(vnoise(q * 3.7), vnoise(q.yx * 3.9 + 2.), .5) - .5) * .005; if (px < .0016) { vec2 o = (abs(n.x) > .6 ? p.yz : p.xy) * 210.; N += (vec3(vnoise(o), vnoise(o.yx + 7.), .5) - .5) * .006 * smoothstep(.0016, .0006, px); } N = normalize(N); }      // pressed steel is never quite flat, and lacquer dries with a peel: what it mirrors swims
         float rn = runs(p, n, k, seed, dist * 1.4 / PIXH); alb = mix(alb, film, f * .62); alb = mix(alb, vec3(.075, .068, .058), rn * .30); float sc = 0.; if (hash11(seed * 57.7) < (WORKS(k) ? .8 : .38) && p.z < CA[k].w * .72 && p.z > .34) { vec2 cr = vec2(abs(p.y) - (CF[k].y - .28), abs(p.x) - (CF[k].z - .30)); if (min(cr.x, cr.y) > 0. && hash11(floor(seed * 90.) + step(0., p.x) + 2. * step(0., p.y)) < .55) sc = smoothstep(.76, .88, vnoise(vec2((p.x + p.y) * 9. + seed * 71., p.z * 85.)) * .75 + vnoise(vec2((p.x - p.y) * 23., p.z * 90. + seed * 13.)) * .3) * smoothstep(0., .1, min(cr.x, cr.y)); }
        alb = mix(alb, dot(alb, vec3(.33)) > .25 ? vec3(.09) : alb + .10, sc * .55);      // corners rubbed by other people's bumpers
        bool coat = sc < .4 && f * 1.25 + rn * .35 < .35 + .65 * ign(gl_FragCoord.xy + 5.588 * mod(FRAME, 64.)); rough = coat ? (flake ? FLAKES : SOLID) + mix(.002 * hash11(seed * 19.7), .012, sat(f * 1.6)) : .42; return coat;
    }
    if (IS(TAILLT)) {      // ribbed red lens over a dark tray; light guides glow when switched on
        float px = dist * 1.4 / PIXH, tq = .028 / max(.3, -dot(dl, n)), e0 = -1., e1 = -1.; vec2 qt = vec2(dl.x * (p.x < 0. ? -1. : 1.), dl.z) * tq; if (CT[k * 6].x > -8.) { vec2 q0 = vec2(abs(p.x), p.z); e0 = lampEdge(q0, k * 6, true); e1 = lampEdge(q0 + qt, k * 6, true); } float bar;
        if (e1 > -.9 || CT[k * 6].x > -8.) alb = tailTray(vec2(abs(p.x), p.z) + qt, e1, k, px, bar) * mix(1., .25, smoothstep(-.012, .0, e1));
        else { bar = smoothstep(.30, .42, abs(fract(p.z * 21.) - .5) * 2. + .02); bar = mix(bar, .6, sat(px * 60.)); alb = vec3(.40, .010, .014) * (.27 + .62 * bar); }
        alb = mix(alb, vec3(.010), smoothstep(-.010 - px, -.005, e0)); emit = vec3(1., .022, .016) * (.15 + 1.05 * bar) * (brake ? day * 1.1 + LAMPS * 34. : on ? day * .20 + LAMPS * 12. : 0.); emit *= 1. - smoothstep(-.010 - px, -.005, e0); if ((sw & (p.x > 0. ? 32 : 64)) != 0 && abs(p.x) > CF[k].z * .72) { alb = vec3(.5, .2, .02); emit = vec3(1., .30, .012) * (.4 + .9 * bar) * (day * 1.5 + LAMPS * 36.); }      // turn signal
        rough = .073; return true;
    }
    if (IS(HEADLT)) {      // light guides and bare bulbs; a tinted panel is the clear lens over a black housing with two lenses, set back and moving behind it; of older cars a bright bowl
        rough = .073; float ahead = sat(-dl.y * sign(p.y)); ahead *= ahead * ahead; vec3 glow = vec3(1., .95, .87) * (day * 3. + LAMPS * (uHour.w > .5 ? 90. + 1100. * ahead * ahead : 70.));      /* they dazzle whoever stands before the car, not beside it */ if (vC.r > .5) { alb = vec3(.17, .175, .18); emit = on ? glow * .5 : vec3(0); return true; }
        float dn = 1. / max(.30, -dot(dl, n)), t = .050 * dn, r = CR[k].x; vec2 q = vec2(abs(p.x + dl.x * t), p.z + dl.z * t); float sx = p.x < 0. ? -1. : 1., seal = 0., wall = 0., deep = 0.;
        if (CH[k * 6].x > -8.) { vec2 q0 = vec2(abs(p.x), p.z), s = vec2(dl.x * sx, dl.z) * dn; float px = dist * 1.4 / PIXH; seal = smoothstep(-.011 - px, -.006, lampEdge(q0, k * 6, false)); for (float j = 1.; j < 5.; j++) if (wall == 0. && lampEdge(q0 + s * j * .0145, k * 6, false) > -.007) { wall = 1.; deep = j * .25; } }      // seen into: the walls of the housing, the nearer the brighter
        vec4 e = CE[k]; bool old = k == 12 || k == 13; vec2 wa = (q - e.xy) / r, wb = (q - e.zw) / r, w = dot(wa, wa) < dot(wb, wb) ? wa : wb; float px = dist * 1.4 / PIXH / r, mark = 0., m = old ? length(w) / 1.25 : pow(pow(abs(w.x) * .78, 5.) + pow(abs(w.y) * 1.15, 5.), .2);
        float bez = smoothstep(1. - px, 1. + px, m) * (1. - smoothstep(1.13 - px, 1.13 + px, m)), in_ = 1. - smoothstep(1. - px, 1. + px, m), ed = CH[k * 6].x > -8. ? lampEdge(q, k * 6, false) : -1.;
        if (old) {      // clear lens, chromed bowls with a bulb: bright and uneven
            float g = vnoise(vec2(q.x * 38., q.y * 16.) + dl.xz * 6.); alb = vec3(.12 + .40 * g * g) * (.6 + .4 * smoothstep(.0, -.03, ed)); alb = mix(alb, mix(vec3(.10), vec3(.55), sat(.5 - .6 * w.y + .3 * g) * smoothstep(.25, .9, m)), in_); alb = mix(alb, vec3(.62, .63, .60), smoothstep(.30, .22, length(w))); alb = mix(alb, vec3(.16), bez);
        } else {        // black housing, square lenses side by side, one bright blade along the foot
            alb = vec3(.020, .021, .023) + vec3(.035) * smoothstep(.02, -.03, w.y * r); alb += vec3(.26) * smoothstep(.0035 + px * r, .0, abs(ed + .021)) * step(w.y, 0.); alb = mix(alb, vec3(.085, .088, .092), bez); alb = mix(alb, mix(vec3(.012, .015, .020), vec3(.13, .15, .18), sat(w.y * .5 + .35 + dl.z)) + vec3(.22) * smoothstep(.10, .03, abs(w.y + .12)) * step(abs(w.x), .8), in_);
        }
        if (wall > .5) alb = mix(vec3(old ? .34 : .11), vec3(old ? .10 : .02), deep);
        if (abs(p.y - CD[k].x) < CR[k].y) { alb = mix(alb, vec3(.42, .13, .012), .55); mark = 1.; }      // side marker, turn signal
        alb = mix(alb, vec3(.008), seal); emit = on ? glow * (in_ * (1. - wall) + .10 * bez + .02 + .05 * wall) * (1. - seal) : vec3(0); if ((sw & (p.x > 0. ? 32 : 64)) != 0) emit = mix(emit, vec3(1., .36, .015) * (day * 1.6 + LAMPS * 40.), max(mark, .5 * bez + .35 * step(.86, abs(p.x) / CF[k].z))); return true;
    }
    if (IS(SIGNM) && abs(n.y) > .8 && CN[k].w < .5) { vec2 q = n.y < 0. ? vec2(p.x, p.z - CN[k].x) : vec2(CN[k].z - p.x, p.z - CN[k].y); if (abs(q.x) < .154 && abs(q.y) < .078) { alb = mix(plateFace(p, n, k, seed, dist * 1.4 / PIXH, q), film, f * .35); rough = .3; emit = alb * (on && n.y > .5 ? LAMPS * 9. : 0.); return false; } }
    if (IS(SIGNM) && abs(n.y) > .8) { vec3 c = vC.rgb * 255.; if (abs(c.x - 237.) < 1.6 && (abs(c.z - 39.) < .5 || abs(c.z - 231.) < .5)) { alb = mix(alb, vec3(.006, .014, .075), plateText(p, n, k, seed, dist * 1.4 / PIXH)); alb = mix(alb, film, f * .35); rough = .3; emit = alb * (on && n.y > .5 ? LAMPS * 9. : 0.); return false; } }
    if (IS(SIGNM)) { bool glow = k == 4 ? p.z > 1.69 && on : k == 7 ? p.z > 2. : k == 18 ? p.z > 2.8 && p.y < 0. && on : k == 10 || k == 11 ? p.z > 1.3 && p.z < 2.30 && n.x < -.5 && hash11(seed * 5.) > .35 : false; emit = alb * (glow ? LAMPS * 60. + (k == 7 ? day * .8 : k == 4 && p.y > .3 ? day * 1.1 : .002) : on && n.y > .5 ? LAMPS * 9. : 0.); return false; }
    { vec3 c = vC.rgb * 255.; if (abs(c.x - 11.) + abs(c.y - 10.) + abs(c.z - 9.) < .9) { alb = mix(vec3(.003), vIC.rgb * vIC.rgb * .36, .72 * smoothstep(.0032, .0105, dist * 1.4 / PIXH / max(.35, nv))); rough = .9; return false; } }      // inside of a shut line: narrower than a pixel it only dims the paint, or it would break into dots
    if (IS(RUBBERM) && n.z > .9 && p.z < .06) {      // the dark under the car: covers fewer and fewer pixels toward the open road
        vec3 F = CF[k]; vec2 q = abs(p.xy - vec2(0., (F.x + F.y) * .5)) - vec2(F.z, (F.y - F.x) * .5); float sd = length(max(q, 0.)) + min(max(q.x, q.y), 0.); vec2 w = vec2(abs(abs(p.x) - CX[k] - (PAIR(k) ? .1 : 0.)), PAIR(k) && p.y > 0. ? max(0., abs(p.y - CD[k].y) - .65) : min(abs(p.y - CD[k].x), abs(p.y - CD[k].y))) - vec2(.12, .13); float ty = length(max(w, 0.)), dk = max(.97 * (1. - ((sw & 16) != 0 ? smoothstep(-.06, .55, sd) : smoothstep(-.26, .42, sd))), .97 * exp(-ty * ty * 38.)); if (ign(gl_FragCoord.xy + 5.588 * mod(FRAME, 64.)) > dk) discard; alb = vec3(.012); rough = .95; return false; }
    vec2 wq = vec2(abs(p.y - CD[k].x) < abs(p.y - CD[k].y) ? p.y - CD[k].x : p.y - CD[k].y, p.z - CD[k].w); float wr = length(wq) / CD[k].w; bool inArch = wr < 1.34 && p.z > .10;
    if (inArch && !IS(RUBBERM) && dot(alb, vec3(.33)) < .03 && (dot(wq, n.yz) < -.3 * wr * CD[k].w || abs(p.x) < CX[k] - .13)) { alb = vec3(.0035); rough = .95; return false; }      // inside of the wheel arch: no light gets there
    // the frame of the side windows: bright on some cars all round, on others only along the sill, black on the rest
    if (IS(SASHM) && !WORKS(k) && k != 4 && abs(n.x) > .4 && abs(p.x) < CF[k].z - .02 && p.z > CA[k].w - .09 && abs(vC.r * 255. - 18.) < .9 && abs(vC.b * 255. - 20.) < .9) { float h = hash11(seed * 67.3); if (h < .16 || (h < .42 && p.z < CA[k].w + .07)) { alb = vec3(.36, .365, .37) * mix(.10, 1., smoothstep(-.35, .55, n.z + reflect(-V, N).z)); rough = .22; emit = vec3(0); return false; } alb = vec3(.009); rough = .22; return false; }      // bright metal: it shows the sky from its upper side and the road from its lower one
    if (IS(RUBBERM)) {
        alb = vec3(1.05, 1., .94) * dot(alb, vec3(.33)); alb = mix(alb * .62, film, .015 + .10 * f); if (wr < 1.03 && !PAIR(k) && k != 7) {
            float px = dist * 1.4 / PIXH, near = smoothstep(.006, .002, px), g = abs(p.x) - CX[k];
            if (abs(n.x) < .55) alb *= mix(1., .22, near * smoothstep(.36, .42, abs(fract(g / .044 + .5) - .5)));      // grooves round the tread
            if (abs(n.x) > .15 && abs(n.x) < .93 && wr > .93 && (sw & 16) == 0) alb *= mix(1., .30, near * smoothstep(.30, .36, abs(fract(atan(wq.y, wq.x) * 12.) - .5)));      // blocks along its edge
            if (abs(n.x) > .8) { alb *= 1. - .35 * near * smoothstep(.006, .002, abs(wr - .90)); alb += .010 * near * smoothstep(.010, .004, abs(wr - .80)); }
            alb *= mix(1., abs(n.x) > .7 ? .62 : .22, smoothstep(.15, .95, wq.y / CD[k].w)); }      // its upper half stands in the shade of the arch
        return false; }
    if (abs(p.x) > .55 && !PAIR(k) && k != 7 && !TRUCKS(k) && wr < .74) alb *= mix(.10, 1., smoothstep(-.045, .050, abs(p.x) - CX[k])); // between the spokes it is dark
    if (abs(p.x) > .55 && !BUSES(k) && !TRUCKS(k) && dot(vC.rgb * vC.rgb, vec3(.33)) > .2 && wr < 1.) { float r = k == 4 ? .6 : hash11(seed * 71.9); alb *= r < .22 ? .06 : r < .55 ? .30 : .62; rough = .32; float bd = hash11(seed * 27.3); alb = mix(alb, vec3(.060, .046, .036), bd * bd * .65 * (.5 + .5 * vnoise(p.yz * 40.)) * (abs(p.y - CD[k].x) < .5 ? 1. : .6)); f *= .8; }      // black, grey and silver wheels
    if (dot(alb, vec3(.33)) < .03 && p.z < .95 && abs(n.z) < .9 && !IS(CARGLASS)) { float old = hash11(seed * 13.3); alb += vec3(.020, .020, .021) * old * old * (.7 + .6 * vnoise(p.xy * 5. + p.z * 9.)); rough = max(rough, .52); }      // plastic greyed by sun and salt
    if (WORKS(k) && dot(alb, vec3(.33)) > .2) alb = mix(alb, vec3(.075, .068, .058), .28 * runs(p, n, k, seed, dist * 1.4 / PIXH));
    if (IS(SASHM) && n.y > .35 && CT[k * 6].x > -8. && dot(alb, vec3(.33)) > .2 && lampEdge(vec2(abs(p.x), p.z), k * 6, true) < .004) { float px = dist * 1.4 / PIXH; alb = vec3(.40, .40, .39) * (.42 + .58 * mix(.5 + .5 * sin(p.x * 850.), .5, smoothstep(.0012, .0035, px))) * mix(.35, 1., smoothstep(.0, -.012, lampEdge(vec2(abs(p.x), p.z), k * 6, true))); rough = .073; return true; }      // clear part of the tail lamp
    alb = mix(alb, film, f * (WORKS(k) ? .62 : dot(alb, vec3(.33)) < .05 ? .24 : .46)); return false;
}
