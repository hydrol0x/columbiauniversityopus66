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
#define LIT 2.2
#define GLOW .5
vec3 cabin(vec3 o, vec3 d, int k, float seed, bool on) {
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
    // Light: by day the street's, which comes in through the windscreen and fades towards the back; by night that of the lamps outside
    vec3 out_ = sky * .75 + vec3(1., .88, .72) * LAMPS * LIT, c = vec3(0.); p = o + d * min(t, te); bool open = false; float in_ = k == 7 ? 1. : BUSES(k) ? .14 : mix(.62, .26, smoothstep(B.x - .5, B.x + 1.7, p.y));
    if (t < te) c = hit * (.45 + .75 * smoothstep(A.y, A.w + .1, p.z)) * in_ * (k == 7 ? 1.5 : 1.);
    else {
        if (te == e.z) c = d.z > 0. ? vec3(.34, .335, .32) * .7 * in_ : trim * .5 * in_;
        else if (te == e.x) { float bp = B.z + .16; open = p.z > A.w && p.z < A.z - .09 && (k > 17 ? abs(fract(p.y / .92) - .5) < .455 : k == 7 ? abs(fract((p.y + .36) / 1.54) - .5) < .47 : abs(p.y - bp) > .05 && p.y < B.y - .12 && !(HOLD(k) ? p.y > CB[k].y - .17 : false)); c = trim * (.5 + .4 * step(A.w - .22, p.z)) * in_; }
        else { open = !(BUSES(k) && d.y > 0.) && p.z > A.w + (d.y < 0. ? -.02 : .06) && p.z < A.z - .06 && abs(p.x) < A.x - .12 && (d.y < 0. || !HOLD(k)); c = d.y > 0. && HOLD(k) ? vec3(.24, .24, .235) * in_ * (.25 + .75 * smoothstep(A.w - .35, A.z - .25, p.z)) * mix(.35, 1., smoothstep(.0, .38, A.x - abs(p.x))) * (.86 + .14 * smoothstep(.25, .75, abs(fract(p.x * 5.5) - .5) * 2.)) * mix(.62, 1., smoothstep(.16, .42, abs(abs(p.x) - .37))) : trim * .4 * in_; }      // the wall between cab and hold, ribbed, in shade behind the seats and in its corners
        if (open) {      // the street on the far side: road, then cars, doorways and walls some way off, sky above them
            vec2 q = vec2(p.x + p.y * .7, p.z) + vec2(d.x + d.y * .7, d.z) * (7. / max(length(d.xy), .3)); float g = vnoise(vec2(q.x * .62 + seed * 13., q.y * .55)) * .65 + vnoise(vec2(q.x * 2.1 + seed * 5., q.y * 1.7)) * .35, up = smoothstep(.34, .80, d.z + (g - .5) * .3);
            c = mix(mix(vec3(.055, .054, .053), vec3(.095, .091, .085) * (.35 + 1.3 * g), smoothstep(-.10, .02, d.z)), vec3(.34, .36, .38) * (sky.r + sky.g + sky.b) / max(dot(out_, vec3(1.)), 1e-6), up) * (p.y > C.z ? C.w : 1.) * .7 /* through two panes */; out_ = sky * .75 + (out_ - sky * .75) * .15; }
    }
    vec3 L = out_; if (k == 7 && !open) L += vec3(.86, .95, 1.) * LAMPS * 46. * (t < te || te != e.z ? 1. : 2.) * step(0., float(k)); vec3 way = p - vec3(.36, B.x - .05, A.w + .05); return c * L + (on && !open && !BUSES(k) ? vec3(.10, .20, .34) * LAMPS * GLOW * exp(-dot(way, way) * 5.) : vec3(0.));      // where somebody drives, the instruments light what is round them
}
float roadFilm(vec3 p, vec3 n, int k, float seed) {       // 0 clean .. 1: grey water thrown up from the road and dried, most behind the wheels
    float g = vnoise(vec2(p.y * 2.7 + seed * 61., p.z * 6. + p.x * 2.)) * .6 + vnoise(vec2(p.y * 13. + p.x * 11., p.z * 21. + seed * 9.)) * .4, am = WORKS(k) && k != 4 ? mix(.62, 1.05, hash11(seed * 91.3)) : mix(.07, .78, pow(hash11(seed * 91.3), 3.)), D = CD[k].z * (TRUCKS(k) ? 1.25 : 1.); float f = smoothstep(D * 1.45, D * .25, p.z + .34 * (g - .5));
    vec2 yb = vec2(p.y) - CD[k].xy; vec2 w = smoothstep(vec2(.12), vec2(.42), yb) * smoothstep(vec2(1.25), vec2(.40), yb); f = max(f, .85 * max(w.x, w.y) * smoothstep(D * 1.7, D * .5, p.z + .4 * (g - .5))); if (n.y > .5) f = max(f, .55 * smoothstep(D * 2.1, D * .5, p.z + .3 * (g - .5)));
    return sat(f * (.55 + .75 * g) + .10 * smoothstep(.45, .8, g)) * am;
}
// dirt washed down by rain from the edge of the roof, from under seams, ribs and handles: thin upright runs. 0 .. 1
float runs(vec3 p, vec3 n, int k, float seed, float px) {
    if (abs(n.z) > .5) return 0.; float u = abs(n.x) > .6 ? p.y : p.x + 7.3, top = CA[k].z + (TRUCKS(k) ? .85 : .1), am = WORKS(k) && k != 4 ? .9 : .28 * step(.6, hash11(seed * 63.1)); if (px > .05) return 0.;
    float a = vnoise(vec2(u * 31. + seed * 77., p.z * .9)), b = vnoise(vec2(u * 9. + seed * 23., p.z * .5 + 4.)), from = CA[k].w - .11 - .5 * hash11(floor(u * 2.6) + seed * 19.), l = p.z > from ? smoothstep(1.5, .0, top - p.z) : smoothstep(.75, .0, from - p.z);
    return am * smoothstep(.60, .95, a * .7 + b * .45) * l * smoothstep(.05, .012, px);
}
vec3 lampSky(vec3 r) { return mix(vec3(.020, .021, .022), vec3(.66, .69, .72), smoothstep(-.05, .70, r.z)) + vec3(.05) * smoothstep(.0, -.5, r.z); }      // what bright parts within a lamp have to mirror: sky above, some road below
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
// ---- number plates: pressed signs (plate_font.glsl), small print, bolts, a dealer's frame, road dirt
#include "plate_font.glsl"
int pgAt(int g, ivec2 c) { int i = g * 200 + clamp(c.y, 0, 19) * 10 + clamp(c.x, 0, 9); return (PG[i >> 3] >> (4 * (i & 7))) & 15; }
// distance to the edge of a sign, negative within, in heights of the sign; u from its middle
float sign_(int g, vec2 u) { if (g < 0 || abs(u.x) > .40 || abs(u.y) > .65) return .13; vec2 c = vec2(u.x / .80 + .5, .5 - u.y / 1.30) * vec2(10., 20.) - .5, f = fract(c); ivec2 a = ivec2(floor(c)); return .13 - .26 / 15. * mix(mix(float(pgAt(g, a)), float(pgAt(g, a + ivec2(1, 0))), f.x), mix(float(pgAt(g, a + ivec2(0, 1))), float(pgAt(g, a + ivec2(1, 1))), f.x), f.y); }
int plateChar(int i, int style, int st, float seed) {      // style 1 for hire, 2 commercial, 3 yellow cab; st: 0, 1 New York in gold and in white, 2 New Jersey, 3 Connecticut
    float h = hash12(vec2(seed * 917., float(i) * 3.7 + 1.)); int d = int(h * 9.99), l = 10 + int(h * 25.99); if (l == 18 || l == 24 || l == 26) l++;
    if (style == 1) return i == 0 ? 29 : i == 7 ? 12 : d; if (style == 2) return i < 5 ? d : i == 5 ? -1 : l; if (style == 3) return i == 2 ? 7 : i == 3 ? 20 : i == 4 ? 4 : i == 5 ? 2 : -1;
    if (st == 2) return i == 0 ? l : i < 3 ? d : i == 3 ? 37 : i < 7 ? l : -1; if (st == 3) return i < 2 ? l : i == 2 ? -1 : i < 8 ? d : -1; return i < 3 ? (i == 0 ? 17 + int(h * 4.99) : l) : i == 3 ? 36 : d; }
#ifdef ONCE
// All that is written on a plate at this place: 0 its signs, 1 and 2 the same a little to the right and higher up, for the pressing (distances); 3 the small print above, 4 below, 5 that on the frame (how much ink). In one loop, so that sign_() is
// called at one place only: Microsoft's compiler writes a function out anew for each, and this one took it ten seconds.
void plateText(vec2 b, vec2 q, int style, int st, float seed, float px, int head, int foot, int frame, out float L[6]) {
    L[0] = L[1] = L[2] = .13; L[3] = L[4] = L[5] = 0.; float n = st == 2 && style == 0 ? 7. : 8.;
    for (int j = 0; j < (frame < 0 ? 5 : 6); j++) {
        int g = -1; vec2 u = vec2(0.); float y = 0., h = j == 3 ? .0135 : j == 4 ? .0098 : .0062;
        if (j < 3) { if (j > 0 && px >= .004) continue; vec2 c = b + vec2(j == 1 ? .0012 : 0., j == 2 ? .0012 : 0.); const float pitch = .0330; float i = floor(c.x / pitch + n * .5); if (i < 0. || i >= n) continue; g = plateChar(int(i), style, st, seed); u = vec2((c.x - (i + .5 - n * .5) * pitch) * 1.27, c.y) / .069; }
        else { vec2 c = j == 3 ? q - vec2(0., .0600) : j == 4 ? q + vec2(0., .0610) : vec2(q.x, abs(q.y) - .0719); int id = j == 3 ? head : j == 4 ? foot : frame, a = TO[id], m = TO[id + 1] - a; float w = h * .70, i = floor(c.x / w + float(m) * .5); if (i < 0. || i >= float(m) || abs(c.y) > h * .65) continue; y = abs(c.y); g = TX[a + int(i)]; u = vec2(c.x - (i + .5 - float(m) * .5) * w, c.y) / h; }
        float s = sign_(g, u); L[j] = j < 3 ? s : mix(smoothstep(px / h * .8 + .02, -px / h * .8 - .02, s), .32 * step(y, h * .5), smoothstep(.10, .30, px / h));
    }
}
#else
float small_(int id, vec2 q, float h, float px) { int a = TO[id], n = TO[id + 1] - a; float w = h * .70, i = floor(q.x / w + float(n) * .5); if (i < 0. || i >= float(n) || abs(q.y) > h * .65) return 0.; float s = sign_(TX[a + int(i)], vec2(q.x - (i + .5 - float(n) * .5) * w, q.y) / h); return mix(smoothstep(px / h * .8 + .02, -px / h * .8 - .02, s), .32 * step(abs(q.y), h * .5), smoothstep(.10, .30, px / h)); }
float plateSign(vec2 q, int style, int st, float seed) { float pitch = .0330, n = st == 2 && style == 0 ? 7. : 8., i = floor(q.x / pitch + n * .5); if (i < 0. || i >= n) return .13; return sign_(plateChar(int(i), style, st, seed), vec2((q.x - (i + .5 - n * .5) * pitch) * 1.27, q.y) / .069); }
void plateText(vec2 b, vec2 q, int style, int st, float seed, float px, int head, int foot, int frame, out float L[6]) {      // the same without a loop
    L[0] = L[1] = L[2] = plateSign(b, style, st, seed); if (px < .004) { L[1] = plateSign(b + vec2(.0012, 0.), style, st, seed); L[2] = plateSign(b + vec2(0., .0012), style, st, seed); }
    L[3] = small_(head, q - vec2(0., .0600), .0135, px); L[4] = small_(foot, q + vec2(0., .0610), .0098, px); L[5] = frame < 0 ? 0. : small_(frame, vec2(q.x, abs(q.y) - .0719), .0062, px);
}
#endif
vec3 plate(vec3 n, int k, float seed, float px, vec2 q, float film, float day, inout vec3 N, inout float rough) {
    int style = int(CN[k].w); float h = hash11(seed * 23.7), old = hash11(seed * 47.1); int st = style > 0 ? 1 : h < .44 ? 0 : h < .80 ? 1 : h < .93 ? 2 : 3;
    vec3 navy = vec3(.010, .017, .070), c = st == 0 ? vec3(.80, .36, .020) : st == 1 ? vec3(.72, .73, .74) : st == 2 ? mix(vec3(.80, .74, .42), vec3(.78, .66, .13), smoothstep(.05, -.06, q.y)) : mix(vec3(.74, .77, .80), vec3(.24, .42, .66), smoothstep(-.01, .07, q.y)), ink = st == 2 ? vec3(.012) : navy; vec2 b = q * 1.09 - vec2(0., -.004);      // clear of the frame
   
    if (st == 1 && style != 2) { float m = vnoise(vec2(q.x * 34. + 3., 1.)) * .016 + vnoise(vec2(q.x * 95., 7.)) * .005, e = smoothstep(.045, .13, abs(q.x)); c = mix(c, mix(vec3(.36, .46, .56), vec3(.12, .17, .24), step(.09, abs(q.x)) * .7), e * smoothstep(px, -px, q.y + .066 - m * e * 1.4) * .85); c = mix(c, vec3(.62, .38, .05), smoothstep(px + .0004, 0., abs(q.y - .0475) - .0007) * step(abs(q.x), .135) * .8); }      // falls and hills in grey blue along the foot
    if (st == 0) c = mix(c, navy, smoothstep(-px, px, q.y - .0465));
    int head = st < 2 ? 0 : st == 2 ? 3 : 5, foot = style == 1 ? 9 : style == 2 ? 10 : st == 0 ? 1 : st == 1 ? 2 : st == 2 ? 4 : 6; bool framed = style == 0 && hash11(seed * 61.3) < .34; vec2 fa = abs(q) - vec2(.1462, .0675); float ff = max(fa.x, fa.y), L[6]; plateText(b, q, style, st, seed, px, head, foot, framed && ff > -px ? q.y > 0. ? 7 : 8 : -1, L);
    float s = L[0], e = max(px / .069, .006), v = mix(smoothstep(e, -e, s), .40 * step(abs(b.y), .034) * step(abs(b.x), .125), smoothstep(.012, .030, px));
    if (px < .004) { float dx = L[1] - s, dz = L[2] - s, m = smoothstep(.055, .02, abs(s - .005)) * smoothstep(.004, .0015, px); vec2 g = vec2(dx, dz) * (.069 / .0012) * m * .42; float sx = n.y < 0. ? 1. : -1.; vec3 d = vec3(g.x * sx, 0., g.y); N = normalize(N + vec3(d.x * vYaw.x, d.x * vYaw.y, d.z)); c *= 1. - .22 * m * smoothstep(-.02, .03, s); }      // the signs are pressed up from behind and their tops rolled with ink
    float wear = px < .003 && hash11(seed * 67.1) < .2 ? smoothstep(.86, .95, vnoise(q * 420. + seed * 90.) * .6 + vnoise(q * 95. + seed * 31.) * .5) : 0.;      // chipped ink: one plate in five, and only a few spots
    c = mix(c, ink, v * (1. - .55 * wear) * mix(1., .92, old));
    c = mix(c, st == 0 ? vec3(.80, .36, .020) : ink, L[3]); c = mix(c, ink, L[4] * .92);
    vec2 bq = vec2(abs(abs(q.x) - .0885), abs(abs(q.y) - .0615)); float bd = length(bq), bolt = smoothstep(.0052 + px, .0052 - px, bd); if (q.y < 0. && hash11(seed * 7.7) < .6) { c = mix(c, vec3(.02), smoothstep(.0035 + px, .0035 - px, bd / vec2(1.6, 1.).y)); bolt = 0.; } c *= 1. - .5 * smoothstep(.0085, .005, bd) * (1. - bolt) * step(0., q.y); c = mix(c, vec3(.24, .235, .23) * (.7 + .6 * smoothstep(-.004, .004, q.y - sign(q.y) * .0615)), bolt); c = mix(c, vec3(.17, .070, .022), old * .55 * smoothstep(.006, .001, abs(abs(q.x) - .0885)) * step(0., q.y) * smoothstep(.030, .0, .0595 - q.y) * step(q.y, .0575));      // rust runs down from the upper bolts
    c *= .36 * mix(1., .86, old) * (.93 + .14 * vnoise(q * 31. + seed * 11.)); c = mix(c, vec3(.13, .115, .095) * mix(.16, 1., smoothstep(.0, .12, dot(c, vec3(.33)))), sat(film * .55 + old * .22 * smoothstep(.30, .95, vnoise(q * 34. + seed * 5.) * .6 + vnoise(mat2(.8, .6, -.6, .8) * q * 130.) * .4) + old * .25 * smoothstep(-.02, -.075, q.y)));      // a thin film of dust greys the pale ground more than the dark ink, which would show every blotch
    rough = .50 + .14 * old;
    if (framed) { float f = ff; if (f > -px) { vec3 bl = hash11(seed * 5.9) < .75 ? vec3(.010) : vec3(.42, .42, .43); bl = mix(bl, bl.r > .1 ? vec3(.02) : vec3(.62), L[5]); c = mix(c, bl, smoothstep(-px, px, f)); rough = .28; } else c *= mix(.6, 1., smoothstep(0., -.005, f)); }      // the dealer's frame
    { float u = hash11(seed * 3.3); vec2 w = (vec2(vnoise(vec2(q.x * 13. + seed * 40., q.y * 9.)), vnoise(vec2(q.x * 11., q.y * 15. + seed * 70.))) - .5) * (.10 + .30 * u * u); N = normalize(N + vec3(w.x * vYaw.x, w.x * vYaw.y, w.y)); }      // none is quite flat after a few years of parking by ear
    return c;
}
// The body of a working van, which its mesh has smooth: panels pressed into doors and flanks, a strip of black plastic along them, bumpers of the same. slope: how the steel leans along y and z. Returns 1 where it is plastic
#define VANS(k) (k == 5 || k == 6 || k == 9 || k == 11 || k == 17)
float vanBody(vec3 p, vec3 n, int k, float px, out vec2 slope) {
    slope = vec2(0.); bool old = k == 17; float w = px * .5 + .0015, end = max(CD[k].x - p.y, p.y - CD[k].y); if (end > .33) { float bump = mix(.36, p.y < 0. ? .575 : .50, smoothstep(.36, .70, end)); return smoothstep(bump + w, bump - w, p.z); }      /* towards the wheel its edge runs down in a curve */
    if (abs(n.x) < .6) return 0.; float arch = min(length(vec2(p.y - CD[k].x, p.z - CD[k].w)), length(vec2(p.y - CD[k].y, p.z - CD[k].w))) - CD[k].w, strip = min(.055 - abs(p.z - .56), arch - .115);
    for (float i = 0.; i < 4.; i++) {      // lower half of the door, of the load door, of the flank behind it; above, over the last two, one long field
        vec4 b = i < .5 ? vec4(-1.50, -.62, .74, 1.10) : i < 1.5 ? vec4(-.33, .71, .74, 1.10) : i < 2.5 ? vec4(1.00, 2.30, .92, 1.10) : vec4(p.y < .85 ? -.33 : 1.00, p.y < .85 ? .71 : 2.30, 1.30, old ? 1.66 : 1.94); if (old) b.xy += vec2(i < .5 ? -.19 : i > 1.5 && i < 2.5 || p.y > .8 ? .04 : -.13, i < .5 ? -.18 : -.06); if (i > 2.5 && k != 5 && !old || i > .5 && TRUCKS(k)) break;
        vec2 h = (b.yw - b.xz) * .5 - .07, q = vec2(p.y, p.z) - (b.xz + b.yw) * .5, e = abs(q) - h; float d = length(max(e, 0.)) + min(max(e.x, e.y), 0.) - .07; vec2 g = (e.x > 0. && e.y > 0. ? normalize(e) : e.x > e.y ? vec2(1., 0.) : vec2(0., 1.)) * sign(q); float u = (d + .016) / .016; if (abs(u) < 1.) slope -= g * .42 * (1. - u * u) * (1. - u * u);
    }
    slope.y += .5 * smoothstep(.008 + px, 0., abs(strip)) * sign(p.z - .56); slope *= smoothstep(.022, .006, px); return smoothstep(-w, w, strip); }
// true: the surface keeps its clear coat and is reflected by mirror.frag
bool shadeCar(int mat, int k, vec3 V, float dist, inout vec3 N, inout vec3 alb, inout float rough, inout vec3 emit) {
    if (k > 19) return false;      // a bicycle
    vec3 p = vL, n = vLN; float seed = vI.z; int sw = int(vI.w + .5); bool on = (sw & 1) != 0, brake = (sw & 2) != 0; vec3 dl = vec3(-V.x * vYaw.x - V.y * vYaw.y, V.x * vYaw.y - V.y * vYaw.x, -V.z); dl.z -= dot(dl.xy, vI.xy); float nv = sat(dot(N, V)), day = dot(uFogCol.rgb, vec3(.33));
    int part = AUTO(k) ? int(vE.w * 255. + .5) : 0; if (part > 0) { if (part == A_BODY) N = toWorld(bodyNormal(vUV, p.x < 0. ? -1. : 1., k)); else if (part != A_EDGE && part != A_PLATE) return autoPart(part, k, p, n, seed, roadFilm(p, n, k, seed), vec3(.19, .183, .170), on, brake, sw, day, dist, N, alb, rough, emit); }
    if (IS(CARGLASS)) {
        if (n.y > .8 && p.y < 0.) { alb = vec3(.62, .65, .68); rough = .04; emit = vec3(0); return false; }      // door mirrors
        float tint = p.y > CC[k].z && abs(n.z) < .75 && n.y > -.2 ? CC[k].w : k == 4 ? .6 : .9; vec3 c = cabin(p + dl * .02, dl, k, seed, on) * tint * vec3(.93, 1., .97);
        if (n.y < -.3 && !BUSES(k) && hash11(seed * 29.3) < .6) { vec2 q = vec2(p.x - CA[k].x * .80, p.z - CA[k].w - .13); if (abs(q.y) < .036) { if (abs(q.x) < .024) c = vec3(.40, .39, .36) * day * .12; else if (abs(q.x + .062) < .026) c = vec3(.06, .10, .18) * day * .16; } }      // registration and inspection stickers
        if (n.y < -.3 && !BUSES(k) && (sw & 17) == 0 && hash11(seed * 83.9) < .035) { vec2 q = mat2(.96, .28, -.28, .96) * vec2(p.x + .22, p.z - CA[k].w - .10); if (abs(q.x) < .10 && abs(q.y) < .038) { c = (abs(q.x) < .085 && abs(abs(q.y) - .012) < .005 ? vec3(.30, .11, .02) : vec3(.80, .30, .035)) * day * .8; emit = c; alb = vec3(.10, .04, .006); rough = .55; return false; } }      // a parking ticket in its orange envelope under the wiper
        bool ws = n.z > .22 && n.z < .9 && abs(n.x) < .75; float dust = 0.; if (ws) { float w = vnoise(p.xy * 2.3 + seed * 31.) * .6 + vnoise(p.xy * 11. + seed * 7.) * .4; vec2 a = vec2(p.x - (p.x > -.12 ? .46 : -.14), p.y - (n.y < 0. ? CB[k].x - .30 : 99.)); float r = length(a * vec2(1., 1.25)), swept = n.y < 0. ? smoothstep(.66, .62, r) * step(0., a.y) : 0.; dust = (.35 + .9 * w) * mix(1., .35, swept) * mix(.3, 1., hash11(seed * 41.7)); }      // dust and dried rain, thin where the wipers reach
        c = mix(c, vec3(.9, .95, 1.) * day, dust * (abs(n.x) > .6 ? .010 : .026)); emit = c * (1. - pow(1. - nv, 5.)) * .92; alb = ws ? vec3(.150, .164, .168) : tint < .85 ? vec3(.050, .054, .053) : vec3(.046, .051, .050); rough = .04; return false;      // raked panes carry a coat that keeps the sun's heat out and mirrors more
    }
    float f = roadFilm(p, n, k, seed); vec3 film = mix(vec3(.105, .098, .088), vec3(.27, .265, .25), smoothstep(.35, .75, vnoise(p.yz * vec2(1.3, 9.) + seed * 17.)));
    if (IS(CARPAINT)) {
        if (n.z > .35) f = max(f, smoothstep(.35, .9, n.z) * mix(.015, .17, pow(hash11(seed * 29.9), 2.)) * (.55 + .9 * vnoise(p.xy * 3.1 + seed * 21.)) * (.75 + .5 * vnoise(p.xy * 41.)));      // dust settles on whatever lies flat
        float lum = dot(alb, vec3(.33)); bool flake = !WORKS(k) && (lum < .30 ? lum > .035 || hash11(seed * 37.1) > .45 : lum < .50 || hash11(seed * 37.1) > .75); vec3 deep = alb * alb / max(max(alb.r, max(alb.g, alb.b)), 1e-3); if (!WORKS(k)) alb = mix(alb, deep, .45); if (!WORKS(k)) alb *= mix(1., .80, smoothstep(.45, .75, lum));      // through the lacquer light meets the colour twice
        if (LAMPS > 0. && !WORKS(k)) { float l = dot(alb, vec3(.30, .59, .11)), night = LAMPS * LIT / (LAMPS * LIT + day); alb = mix(alb, mix(alb, vec3(l), .30) * mix(.45, 1., smoothstep(.01, .30, l)), night); }      // by night a deep colour is nearly black but for what it mirrors: under the lamps blue and green cars shone as if lit from within. How much (.30, .45, .30) is a guess: no photograph was at hand
        { float F = .04 + .96 * pow(1. - nv, 5.); alb *= (1. - F) * 1.04; }      // what the lacquer mirrors never reaches the colour below it
        alb *= (flake ? .92 : .70) + (flake ? .08 : .30) * smoothstep(-.35, .75, n.z);      // flanks face the cars, walls and road across the way more than the sky, which the lights here know only roughly
        if (n.z < .6) alb *= mix(flake ? .90 : .74, 1., smoothstep(.10, .92, p.z / CA[k].w));      // low on the doors there is only dark road to look at
        if (flake) { float px = dist * 1.4 / PIXH, size = exp2(ceil(log2(max(px * .75, .00026)))), w = smoothstep(.0028, .0008, px); if (w > 0.) { vec3 h = hash33(vec3(floor((abs(n.x) > .6 ? p.yz : abs(n.y) > .6 ? p.xz : p.xy) / size), abs(n.x) > .6 ? 1. : 2.) + seed * 91.);
            float sun = uSunCol.w > 0. ? exp(-42. * (1. - dot(reflect(-V, N), uSunDir.xyz))) * step(0., dot(N, uSunDir.xyz)) : 0., turn = .5 + .5 * sin(6.2831853 * h.x + dot(V, vec3(h.yz - .5, h.x - .5)) * 90.), gl = smoothstep(mix(.95, .86, sun), 1., turn) * h.z * h.z; alb *= 1. + w * (.24 * (h.y - .5) - .05); alb += (alb * 1.1 + .003) * gl * w * (1. + .8 * sun); } }      // every flake lies a little askew: it lights up for one eye and not for the next, and round the mirrored sun many do at once
        { float px = dist * 1.4 / PIXH; vec2 q = abs(n.x) > .6 ? vec2(p.y * 1.5, p.z * 4.2) : p.xy * vec2(2.4, 1.7); q += seed * 37.; N += (vec3(vnoise(q), vnoise(q.yx + 5.3), vnoise(q * 1.3 + 9.)) - .5) * .012 + (vec3(vnoise(q * 3.7), vnoise(q.yx * 3.9 + 2.), .5) - .5) * .005; if (px < .0016) { vec2 o = (abs(n.x) > .6 ? p.yz : p.xy) * 210.; N += (vec3(vnoise(o), vnoise(o.yx + 7.), .5) - .5) * .006 * smoothstep(.0016, .0006, px); } N = normalize(N); }      // pressed steel is never quite flat, and lacquer dries with a peel: what it mirrors swims
        float wn = hash11(seed * 73.9), scr = 0., drop = 0., chip = 0.; { float px = dist * 1.4 / PIXH, sd = p.x > 0. ? 1. : 2.;      // what a year in the street does to it, of one car more and of another less
            if (abs(n.x) > .6 && !BUSES(k)) for (float i = 0.; i < 3.; i++) { vec3 h = hash33(vec3(seed * 311., i, sd)); if (h.x > .10 + .80 * wn * wn * wn) continue; bool big = i < 1. && h.x < .55 * wn * wn * wn; vec2 c = vec2(mix(CF[k].x + .5, CF[k].y - .4, h.y), CA[k].w - .12 - .42 * h.z), d = vec2(p.y, p.z) - c; float r = big ? mix(.11, .24, h.z) : mix(.018, .055, fract(h.x * 37.)), g; if (big) d.y *= 1.7; g = dot(d, d) / (r * r); if (g < 9.) { vec2 s = d / r * exp(-g) * (big ? .11 : .055); N += vec3(-s.x * vYaw.y, s.x * vYaw.x, s.y); } }      // door dings
            if (p.y < CD[k].x + .10 && p.y < CF[k].x + 1.0 && abs(n.x) < .75 && px < .004 && !BUSES(k)) { vec2 u = (n.y < -.6 ? vec2(p.x, p.z) : p.xy) / .021 + seed * 77., c = floor(u); vec3 h = hash33(vec3(c, 4.)); float much = mix(.006, .07, hash11(seed * 21.7) * hash11(seed * 21.7)) * smoothstep(CF[k].x + 1.0, CF[k].x + .15, p.y) * smoothstep(.30, .55, p.z); if (h.x < much) { vec2 d = fract(u) - .25 - .5 * h.yz; float e = length(d + .35 * d.yx * (h.y - .5)) * .021, rc = mix(.0007, .0024, fract(h.x / much * 13.)); chip = smoothstep(rc + px * .5, rc - px * .5, e) * min(1., rc * 2. / px); } }      // chips from stones, thickest on the leading edge
            N = normalize(N); if (abs(n.x) > .6 && wn > .55) { vec3 h = hash33(vec3(seed * 77., sd, 3.)); vec2 d = vec2(p.y - mix(CF[k].x + .6, CF[k].y - .9, h.x), p.z - mix(.45, CA[k].w - .10, h.y)); float lg = .10 + .5 * h.z * h.z, y = d.y - d.x * (h.x - .5) * .35 - (vnoise(vec2(d.x * 9., seed * 50.)) - .5) * .012; if (d.x > 0. && d.x < lg) scr = smoothstep(.0011 + px * .6, .0002, abs(y)) * min(1., .0022 / max(px, .0008)) * mix(.35, 1., smoothstep(.25, .5, vnoise(vec2(d.x * 40., seed * 9.)))) * smoothstep(0., .02, min(d.x, lg - d.x)); }      // a key, a handlebar
            if (n.z > .55 && hash11(seed * 19.1) < .17) for (float i = 0.; i < 3.; i++) { vec3 h = hash33(vec3(seed * 53., i, 9.)); vec2 c = vec2((h.x - .5) * 1.3, mix(CF[k].x + .35, CF[k].y - .4, h.y)), d = p.xy - c; float a = atan(d.y, d.x), r = length(d) * (1. + .5 * vnoise(vec2(a * 2.5 + 9., i + seed * 40.))), rr = mix(.010, .024, h.z); drop = max(drop, max(smoothstep(rr + px, rr - .002 - px, r), .8 * smoothstep(.72, .80, vnoise(d * 150. + 7.)) * smoothstep(rr * 3.6, rr * 1.2, r))); } }      // pigeons
        if (!WORKS(k)) { bool bump = p.y < 0. ? p.z < CN[k].x + .10 && p.y < CD[k].x : p.z < .62 && p.y > CD[k].y; float m = hash11(seed * 41.9) - .5; if (bump) alb *= 1. + .13 * m; else if (hash11(seed * 87.7) < .05 && abs(p.y - CD[k].x) < .75 && p.x * m > 0.) alb = alb * .86 + vec3(.012, .013, .014); }      // bumpers of plastic never quite match the steel; now and then a wing has been replaced
        if (VANS(k)) { vec2 lean; float px = dist * 1.4 / PIXH, plastic = vanBody(p, n, k, px, lean); N = normalize(N + vec3(-lean.x * vYaw.y, lean.x * vYaw.x, lean.y)); alb *= 1. - .35 * min(1., dot(lean, lean) * 4.); if (plastic > .5) { alb = mix(vec3(.030, .031, .032) * (.75 + .5 * vnoise(vec2(p.y + p.x, p.z) * 240.)), film, f * .20 + .02); rough = .50; return false; } }
         float rn = runs(p, n, k, seed, dist * 1.4 / PIXH); alb = mix(alb, film, f * .62); alb = mix(alb, vec3(.075, .068, .058), rn * .30); float sc = 0.; if (hash11(seed * 57.7) < (WORKS(k) ? .8 : k == 2 || k == 3 ? 0. : .38) && p.z < CA[k].w * .72 && p.z > .34) { vec2 cr = vec2(abs(p.y) - (CF[k].y - .28), abs(p.x) - (CF[k].z - .30)); if (min(cr.x, cr.y) > 0. && hash11(floor(seed * 90.) + step(0., p.x) + 2. * step(0., p.y)) < .55) sc = smoothstep(.76, .88, vnoise(vec2((p.x + p.y) * 9. + seed * 71., p.z * 85.)) * .75 + vnoise(vec2((p.x - p.y) * 23., p.z * 90. + seed * 13.)) * .3) * smoothstep(0., .1, min(cr.x, cr.y)); }
        alb = mix(alb, dot(alb, vec3(.33)) > .25 ? vec3(.09) : alb + .10, max(sc * .55, scr * .85)); alb = mix(alb, dot(alb, vec3(.33)) > .25 ? mix(vec3(.07, .06, .055), vec3(.10, .035, .012), wn) : alb * .5 + vec3(.060, .059, .056), chip * .9); alb = mix(alb, mix(vec3(.52, .51, .47), vec3(.16, .15, .11), smoothstep(.55, .8, vnoise(p.xy * 240.))), drop * .9); if (k == 12 || k == 13) { float ar = length(vec2(min(abs(p.y - CD[k].x), abs(p.y - CD[k].y)), p.z - CD[k].w)) - CD[k].w, ru = smoothstep(.075, .040, ar) * smoothstep(.62, .80, vnoise(vec2(p.y, p.z) * 34. + seed * 60.) * .6 + vnoise(vec2(p.y, p.z) * 9. + seed * 13.) * .5) * step(.72, hash11(seed * 15.7)) * step(.6, abs(n.x)); alb = mix(alb, vec3(.12, .040, .012) * (.6 + .8 * vnoise(p.yz * 160.)), ru * .9); sc = max(sc, ru); } sc = max(sc, max(max(drop, chip), scr * .5));      // corners rubbed by other people's bumpers
        bool coat = sc < .4 && f * 1.25 + rn * .35 < .35 + .65 * ign(gl_FragCoord.xy + 5.588 * mod(FRAME, 64.)); rough = coat ? (flake ? FLAKES : SOLID) + mix(.002 * hash11(seed * 19.7), .012, sat(f * 1.6)) : .42; return coat;
    }
    if (IS(TAILLT)) {      // ribbed red lens over a dark tray; light guides glow when switched on
        float px = dist * 1.4 / PIXH, tq = .028 / max(.3, -dot(dl, n)), e0 = -1., e1 = -1.; vec2 qt = vec2(dl.x * (p.x < 0. ? -1. : 1.), dl.z) * tq; if (CT[k * 6].x > -8.) { vec2 q0 = vec2(abs(p.x), p.z);
#ifdef ONCE
            for (int j = 0; j < (dist < 1e6 ? 2 : 0); j++) { e0 = e1; e1 = lampEdge(q0 + qt * float(j), k * 6, true); }
#else
            e0 = lampEdge(q0, k * 6, true); e1 = lampEdge(q0 + qt, k * 6, true);
#endif
        } float bar;
        if (e1 > -.9 || CT[k * 6].x > -8.) alb = tailTray(vec2(abs(p.x), p.z) + qt, e1, k, px, bar) * mix(1., .25, smoothstep(-.012, .0, e1));
        else { bar = smoothstep(.30, .42, abs(fract(p.z * 21.) - .5) * 2. + .02); bar = mix(bar, .6, sat(px * 60.)); alb = vec3(.40, .010, .014) * (.27 + .62 * bar); }
        alb = mix(alb, vec3(.010), smoothstep(-.010 - px, -.005, e0)); emit = vec3(1., .022, .016) * (.15 + 1.05 * bar) * (brake ? day * 1.1 + LAMPS * 34. : on ? day * .20 + LAMPS * 12. : 0.); emit *= 1. - smoothstep(-.010 - px, -.005, e0); if ((sw & (p.x > 0. ? 32 : 64)) != 0 && abs(p.x) > CF[k].z * .72) { alb = vec3(.5, .2, .02); emit = vec3(1., .30, .012) * (.4 + .9 * bar) * (day * 1.5 + LAMPS * 36.); }      // turn signal
        rough = .073; return true;
    }
    if (IS(HEADLT)) {      // light guides and bare bulbs; a tinted panel is the clear lens over a black housing with two lenses, set back and moving behind it; of older cars a bright bowl
        rough = .073; float ahead = sat(-dl.y * sign(p.y)); ahead *= ahead * ahead; vec3 glow = vec3(1., .95, .87) * (day * 3. + LAMPS * (uHour.w > .5 ? 90. + 1100. * ahead * ahead : 70.));      /* they dazzle whoever stands before the car, not beside it */ if (vC.r > .5) { alb = vec3(.17, .175, .18); emit = on ? glow * .5 : vec3(0); return true; }
        // seen into: under the clear cover (which mirrors, mirror.frag) a black stepped housing, in it two barrels with a lens each, and the light guide every kind draws its own line with. Old cars: bright bowls with a bulb
        float dn = 1. / max(.30, -dot(dl, n)), sx = p.x < 0. ? -1. : 1., px = dist * 1.4 / PIXH, r = CR[k].x, mark = 0., in_ = 0., bez = 0., wall = 0.; vec3 o = vec3(abs(p.x), p.y, p.z), d = vec3(dl.x * sx, dl.y, dl.z); bool old = k == 12 || k == 13, poly = CH[k * 6].x > -8.; vec4 e = CE[k];
        vec3 b = o + d * .034 * dn; vec2 g = (o + d * .010 * dn).xz; float L[7]; L[0] = L[1] = -.05;
#ifdef ONCE
        for (int j = 0; j < (!poly ? 0 : old ? 2 : 7); j++) L[j] = lampEdge(j < 1 ? o.xz : j < 2 ? b.xz : g + vec2(j < 5 ? 0. : j < 6 ? -.028 : .028, j == 3 ? -.028 : j == 4 ? .028 : 0.), k * 6, false);      // the outline at the cover, in the housing, and a little under it: there, below, above, inside, outside; called at one place only, because Microsoft's compiler writes it out for each
#else
        if (poly) { L[0] = lampEdge(o.xz, k * 6, false); L[1] = lampEdge(b.xz, k * 6, false); } if (poly && !old) { L[2] = lampEdge(g, k * 6, false); L[3] = lampEdge(g - vec2(0., .028), k * 6, false); L[4] = lampEdge(g + vec2(0., .028), k * 6, false); L[5] = lampEdge(g - vec2(.028, 0.), k * 6, false); L[6] = lampEdge(g + vec2(.028, 0.), k * 6, false); }
#endif
        float e0 = L[0], seal = smoothstep(-.008 - px, -.004, e0), eb = L[1], near = smoothstep(.007, .002, px);
        if (old) { bool a = length(b.xz - e.xy) < length(b.xz - e.zw); vec2 c = a ? e.xy : e.zw, q = b.xz - c; float w = a ? .085 : .070; vec3 m = normalize(vec3(-q.x / w + .16 * near * sin(b.x * 620.), -1., -q.y / w)); alb = lampSky(reflect(d, m)) * (a ? .95 : .75); alb = mix(alb, vec3(.018), smoothstep(.004 + px, .0, abs(length(b.xz - e.xy) - length(b.xz - e.zw)) * .5) * .8);
            float bu = length(q); alb = mix(alb, vec3(.55, .53, .46) * (.55 + .45 * smoothstep(.010, -.006, q.y)), smoothstep(.0125 + px, .0125 - px, bu)); alb = mix(alb, vec3(.05), smoothstep(.0055 + px, .0055 - px, bu)); in_ = smoothstep(w * .8, w * .2, bu); }
        else {
            float fin = abs(fract((b.z + .25 * b.x) * 62.) - .5) * 2.; alb = mix(vec3(.013, .014, .015), vec3(.055, .058, .062), smoothstep(.55, .95, fin) * near) * (.8 + .7 * smoothstep(-.03, -.01, eb));
            for (int j = 0; j < 2; j++) { vec3 c = vec3(j == 0 ? e.x : e.z, CY[k][j], j == 0 ? e.y : e.w); if (d.y < .12) continue; float t = (c.y + .013 - o.y) / d.y; if (t < -.02) continue; vec3 h = o + d * max(t, 0.); vec2 q = h.xz - c.xz; bool rnd = k == 1 || k == 3 || k == 4 || k > 14; float m = rnd ? length(q) : pow(pow(abs(q.x), 5.) + pow(abs(q.y) * 1.12, 5.), .2);
                if (m > r * 1.28 + px) continue; float rim = smoothstep(r - px, r + px, m); vec3 ringN = normalize(vec3(q.x / r * .8, -.7, q.y / r * .8)), inner = lampSky(reflect(d, normalize(vec3(-q.x, -.25 * r, -q.y)))) * .42;
                float R2 = r * 1.18; vec3 cc = vec3(c.x, c.y + .020 + R2, c.z), oc = h - cc; float B = dot(oc, d), D = B * B - dot(oc, oc) + R2 * R2; float lens = 0.; if (D > 0.) { vec3 s = h + d * (-B - sqrt(D)), sn = (s - cc) / R2; float rad = length(s.xz - c.xz) / r; lens = smoothstep(.94, .88, rad); vec3 rr = reflect(d, sn); vec3 col = vec3(.010, .013, .020) + vec3(.16, .19, .24) * smoothstep(.10, -.75, sn.z) * smoothstep(.95, .4, rad) + lampSky(rr) * (.06 + .5 * pow(1. - abs(dot(d, sn)), 3.)) + vec3(.55) * smoothstep(.80, .93, rr.z); inner = mix(inner, col, lens); }
                alb = mix(alb, mix(inner, lampSky(reflect(d, ringN)) * .55 + .015, rim), smoothstep(r * 1.28 + px, r * 1.28 - px, m)); in_ = max(in_, lens); }
        }
        if (eb > -.004 && poly) { wall = 1.; alb = mix(old ? vec3(.32) : vec3(.075), old ? vec3(.10) : vec3(.016), sat(eb * 30.)); }      // the side walls of the housing
        if (poly && !old) { float eg = L[2], below = L[3], above = L[4], inside = L[5], outside = L[6];
            float line = smoothstep(.0046 + px, .0046 - px, abs(eg + .0185)), at = k == 4 ? step(0., above) : k == 8 ? max(step(0., above), step(0., outside)) : k == 14 ? max(step(0., below), step(0., inside)) : k == 2 || k == 15 ? 0. : k == 1 ? step(0., below) : step(0., inside); bez = line * at; alb = mix(alb, vec3(.46, .47, .48) * (.75 + .25 * near * step(.5, fract((g.x + g.y) * 160.))), bez); }
        float haze = smoothstep(.45, .95, hash11(seed * 33.1)) * (old ? .70 : .14); alb = mix(alb, vec3(.40, .36, .24) * (.6 + .5 * smoothstep(-.2, .9, n.z)), haze * (.55 + .6 * vnoise(p.xz * vec2(14., 22.) + seed * 8.)));      // lenses of old cars yellowed and dull
        alb += vec3(.05) * smoothstep(.0020 + px, .0, abs(e0 + .0105)) * near;      // the welded edge of the cover
        if (abs(p.y - CD[k].x) < CR[k].y) { alb = mix(alb, vec3(.42, .13, .012), .55); mark = 1.; }      // side marker, turn signal
        alb = mix(alb, vec3(.008), seal); emit = on ? glow * (in_ * (1. - wall) + .16 * bez + .02 + .05 * wall) * (1. - seal) : vec3(0); if ((sw & (p.x > 0. ? 32 : 64)) != 0) emit = mix(emit, vec3(1., .36, .015) * (day * 1.6 + LAMPS * 40.), max(mark, .5 * bez + .35 * step(.86, abs(p.x) / CF[k].z))); return true;
    }
    if (IS(SIGNM) && abs(n.y) > .8) { vec2 q = n.y < 0. ? vec2(p.x, p.z - CN[k].x) : vec2(CN[k].z - p.x, p.z - CN[k].y); if (abs(q.x) < .154 && abs(q.y) < .078) { alb = plate(n, k, seed, dist * 1.4 / PIXH, q, f, day, N, rough); emit = alb * (on && n.y > .5 ? LAMPS * 9. : 0.); return false; } }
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
    if (abs(p.x) > .55 && !PAIR(k) && k != 7 && !TRUCKS(k) && wr < .74) alb *= mix(.05, 1., smoothstep(-.010, .062, abs(p.x) - CX[k])); // between the spokes it is dark
    if (abs(p.x) > .55 && !BUSES(k) && !TRUCKS(k) && dot(vC.rgb * vC.rgb, vec3(.33)) > .2 && wr < 1.) { float r = k == 4 ? .6 : hash11(seed * 71.9); alb *= r < .22 ? .06 : r < .50 ? .24 : .50; rough = .30; float bd = hash11(seed * 27.3), sp = abs(n.x); alb *= mix(.38, 1.05, smoothstep(.25, .92, sp)) * mix(.62, 1.12, smoothstep(-.7, .8, n.z)); alb = mix(alb, vec3(.050, .039, .031), (.12 + .68 * bd * bd) * mix(1., .45, smoothstep(.5, .95, sp)) * (.45 + .75 * vnoise(p.yz * 38. + seed * 5.)) * smoothstep(.80, .35, abs(wr - .42) * 1.6) * (abs(p.y - CD[k].x) < .5 ? 1. : .6)); f *= .8;
        float id = (p.x > 0. ? 1. : 2.) + (abs(p.y - CD[k].x) < .5 ? 0. : 2.), hw = hash11(seed * 39.1 + id * 7.7);
        if (k == 12 && hw < .11) { alb = vec3(.022, .021, .021) * (.7 + .6 * vnoise(p.yz * 30.)); alb = mix(alb, vec3(.13, .045, .014), .8 * smoothstep(.52, .75, vnoise(p.yz * 26. + seed * 9.) * .7 + vnoise(p.yz * 90.) * .3)); rough = .6; }      // the cap is gone: a bare steel wheel
        else if (k == 12 && hw < .17) alb = alb * .55 + .02;      // or was bought elsewhere
        else if (wr > .60) { float an = atan(wq.y, wq.x), s = smoothstep(.54, .70, vnoise(vec2(an * 2.2 + 9., seed * 80. + id)) + .22 * (hash11(seed * 44.3) - .5)) * smoothstep(.40, .62, vnoise(vec2(an * 34., wr * 150.))) * step(.45, hash11(seed * 17.3 + id)); s *= smoothstep(.62, .665, wr) * step(.4, sp); alb = mix(alb, r < .5 ? vec3(.36, .36, .355) : vec3(.17, .165, .16), s * .85); rough = mix(rough, .55, s); } }      // black, grey and silver wheels, their edges scraped along kerbs
    if (dot(alb, vec3(.33)) < .03 && p.z < .95 && abs(n.z) < .9 && !IS(CARGLASS)) { float old = hash11(seed * 13.3); alb += vec3(.020, .020, .021) * old * old * (.7 + .6 * vnoise(p.xy * 5. + p.z * 9.)); rough = max(rough, .52); }      // plastic greyed by sun and salt
    if (WORKS(k) && dot(alb, vec3(.33)) > .2) alb = mix(alb, vec3(.075, .068, .058), .28 * runs(p, n, k, seed, dist * 1.4 / PIXH));
    if (IS(SASHM) && n.y > .35 && CT[k * 6].x > -8. && dot(alb, vec3(.33)) > .2) { float e = lampEdge(vec2(abs(p.x), p.z), k * 6, true); if (e < .004) { float px = dist * 1.4 / PIXH; alb = vec3(.40, .40, .39) * (.42 + .58 * mix(.5 + .5 * sin(p.x * 850.), .5, smoothstep(.0012, .0035, px))) * mix(.35, 1., smoothstep(.0, -.012, e)); rough = .073; return true; } }      // clear part of the tail lamp
    alb = mix(alb, film, f * (WORKS(k) ? .62 : dot(alb, vec3(.33)) < .05 ? .24 : .46)); return false;
}
