// Vehicles: cabins behind the glass, clear coat with a winter's road film, lamps. models.cpp writes the kind of vehicle into the last extra byte of every vertex:
// 1 sedan, 2 suv, 3 hatch, 4 yellow or green cab, 5 cargo van, 6 minibus, 7 city bus, 8 full-size suv, 9 box truck, 10 step van with a kitchen, 11 kitchen on a van's cab. vI.w holds the switches of one car: 1 lights, 2 brakes.
// Model space: front at -y, left (the driver) at +x. A: half width of the cabin, floor, headliner, belt line; B: back edge of the dashboard, rear wall, first seat back, distance between rows;
// C: rows, top of the seat backs, y behind which the glass is tinted, what it lets through; D: front and rear axle, height the spray reaches, wheel radius
const vec4 CA[12] = vec4[12](vec4(1), vec4(.72, .3, 1.37, .96), vec4(.76, .45, 1.57, 1.11), vec4(.69, .3, 1.4, .97), vec4(.76, .45, 1.57, 1.12), vec4(.88, .62, 2.05, 1.24), vec4(.9, .7, 2.4, 1.26), vec4(1.17, .42, 2.44, 1.33), vec4(.84, .48, 1.76, 1.27), vec4(.88, .62, 2.05, 1.24), vec4(1.06, .8, 2.62, 1.46), vec4(.88, .62, 2.05, 1.24));
const vec4 CB[12] = vec4[12](vec4(1), vec4(-.62, 1.62, .04, .92), vec4(-.58, 2., .05, .92), vec4(-.56, 1.62, -.02, .88), vec4(-.58, 2., .05, .92), vec4(-1.45, -.55, -.92, 9.), vec4(-1.45, 2.85, -.92, .88), vec4(-5.2, 5.75, -3.3, .78), vec4(-.8, 2.42, .1, .96), vec4(-1.45, -.55, -.92, 9.), vec4(-2.12, -1.3, -1.55, 9.), vec4(-1.45, -.55, -.92, 9.));
const vec4 CC[12] = vec4[12](vec4(1), vec4(2., 1.08, 9., 1.), vec4(2., 1.27, .24, .3), vec4(2., 1.08, 9., 1.), vec4(2., 1.27, .24, .3), vec4(1., 1.62, 9., 1.), vec4(5., 1.66, -.55, .28), vec4(9., 1.62, -5.3, .55), vec4(3., 1.44, .04, .22), vec4(1., 1.62, 9., 1.), vec4(1., 1.85, 9., 1.), vec4(1., 1.62, 9., 1.));
const vec4 CD[12] = vec4[12](vec4(1), vec4(-1.485, 1.34, .62, .335), vec4(-1.385, 1.305, .72, .362), vec4(-1.29, 1.31, .62, .325), vec4(-1.385, 1.305, .74, .362), vec4(-1.78, 1.52, .8, .345), vec4(-1.78, 1.7, .85, .345), vec4(-3.86, 3.34, .95, .485), vec4(-1.6, 1.48, .85, .41), vec4(-1.78, 2.02, 1., .345), vec4(-2.05, 1.85, 1., .39), vec4(-1.78, 2.02, 1., .345));
const vec4 CE[12] = vec4[12](vec4(1., 1., 1., 1.), vec4(.6, .642, .68, .652), vec4(.635, .88, .755, .884), vec4(.6, .667, .69, .685), vec4(.66, .91, .77, .913), vec4(.72, .875, .82, .915), vec4(.72, .875, .82, .915), vec4(.8, .775, .985, .785), vec4(.7, 1.01, .83, 1.01), vec4(.72, .875, .82, .915), vec4(.78, .96, .78, .96), vec4(.72, .875, .82, .915));
const float CR[12] = float[12](1., .03, .036, .03, .034, .044, .044, .06, .052, .044, .1, .044);      // CE, CR: height and place of the two projectors in each headlamp, their radius
const vec3 CF[12] = vec3[12](vec3(1), vec3(-2.4, 2.4, .9), vec3(-2.28, 2.27, .92), vec3(-2.1, 2.1, .88), vec3(-2.28, 2.27, .92), vec3(-2.65, 2.72, .98), vec3(-2.65, 2.98, .98), vec3(-6.15, 6.1, 1.27), vec3(-2.62, 2.62, 1.), vec3(-2.65, 3.65, 1.05), vec3(-3.2, 3.25, 1.08), vec3(-2.65, 3.75, 1.05));      // outline on the ground: front, rear, half width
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
    vec3 trim = h < .62 ? vec3(.030, .031, .034) : h < .88 ? vec3(.075, .075, .078) : vec3(.16, .13, .095), hit = vec3(0); if (k == 7) trim = vec3(.035, .10, .26); if (k >= 4 && k != 8) trim = min(trim, vec3(.05, .08, .24)); float y0 = B.x - .62;
    vec3 lo = vec3(-A.x, y0, A.y), hi = vec3(A.x, B.y, A.z), e = (mix(lo, hi, step(0., d)) - o) * iv; float te = min(e.x, min(e.y, e.z)); vec3 p = o + d * te;
    if (k == 7) {       // bus: rows of blue seats on both sides, only those near the ray
        float i0 = floor((o.y + d.y * (.55 - o.x * sign(d.x)) * abs(iv.x) - B.z) / B.w + .5); for (float i = max(0., i0 - 3.); i < min(11., i0 + 4.); i++) for (float s = -1.; s < 2.; s += 2.) { float y = B.z + i * B.w; if (s < 0. && abs(y - 1.75) < .8) continue; carBox(o, iv, vec3(s * .72, y, 1.25), vec3(.42, .035, .37), trim, t, hit); carBox(o, iv, vec3(s * .72, y - .22, .88), vec3(.42, .22, .04), trim, t, hit); }
        for (float i = -2.; i < 3.; i++) carBox(o, iv, vec3(.28 * (mod(i, 2.) * 2. - 1.), i * 1.55, 1.4), vec3(.017, .017, 1.), vec3(.55, .38, .04), t, hit);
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
    if (t < te) { p = o + d * t; c = hit * (.45 + .75 * smoothstep(A.y, A.w + .1, p.z)); if (k == 7) c *= 1.5; }
    else {
        bool open = false; if (te == e.z) c = d.z > 0. ? vec3(.34, .335, .32) * .7 : trim * .5;
        else if (te == e.x) { float bp = B.z + .16; open = p.z > A.w && p.z < A.z - .09 && (k == 7 ? abs(fract((p.y + .36) / 1.54) - .5) < .47 : abs(p.y - bp) > .05 && p.y < B.y - .12 && !(k == 5 || k >= 9 ? p.y > -.72 : false)); c = trim * (.5 + .4 * step(A.w - .22, p.z)); }
        else open = !(k == 7 && d.y > 0.) && p.z > A.w + (d.y < 0. ? -.02 : .06) && p.z < A.z - .06 && abs(p.x) < A.x - .12 && (d.y < 0. || !(k == 5 || k >= 9));
        if (open) c = mix(vec3(.10), vec3(1.5), up * up) * mix(vec3(1), vec3(.93, .97, 1.), up) * (p.y > C.z ? C.w : 1.); else if (!(te == e.z)) c *= .8;
    }
    vec3 L = sky * .75; if (k == 7) L += vec3(.86, .95, 1.) * LAMPS * 46. * (t < te || te != e.z ? 1. : 2.) * step(0., float(k)); return c * L;
}
float roadFilm(vec3 p, vec3 n, int k, float seed) {       // 0 clean .. 1: grey water thrown up from the road and dried, most behind the wheels
    float g = vnoise(vec2(p.y * 2.7 + seed * 61., p.z * 6. + p.x * 2.)) * .6 + vnoise(vec2(p.y * 13. + p.x * 11., p.z * 21. + seed * 9.)) * .4, am = mix(.10, .72, pow(hash11(seed * 91.3), 1.5)), D = CD[k].z; float f = smoothstep(D * 1.45, D * .25, p.z + .34 * (g - .5));
    vec2 yb = vec2(p.y) - CD[k].xy; vec2 w = smoothstep(vec2(.12), vec2(.42), yb) * smoothstep(vec2(1.25), vec2(.40), yb); f = max(f, .85 * max(w.x, w.y) * smoothstep(D * 1.7, D * .5, p.z + .4 * (g - .5))); if (n.y > .5) f = max(f, .55 * smoothstep(D * 2.1, D * .5, p.z + .3 * (g - .5)));
    return sat(f * (.55 + .75 * g) + .10 * smoothstep(.45, .8, g)) * am;
}
// ---- number plates: 5 x 7 dot letters, joined up and thresholded
const int PA[33] = int[33](145909950, 136306944, 154431682, 158425249, 266635800, 145842855, 154297660, 10647681, 154297526, 87188678, 38029692, 154297599, 137388222, 137388287, 154297599, 19023103, 170942654, 16909439, 133193760, 71631999, 135274623, 4653439, 33686143, 19023103, 86394111, 154297510, 4178049, 135274559, 68161567, 135143487, 42076771, 10355203, 162688225);
const int PB[9] = int[9](826671166, 53557520, 914103862, 21052962, 1090617203, 109018944, 1057043014, 56835871, 67);
const vec4 CN[12] = vec4[12](vec4(1., 1., 0., 0.), vec4(.4, .7, 0., 0.), vec4(.5, .815, 0., 0.), vec4(.375, .728, 0., 0.), vec4(.69, .815, 0., 3.), vec4(.53, .8, 0., 2.), vec4(.53, .8, 0., 2.), vec4(9., .5, .45, 2.), vec4(.61, .9, 0., 1.), vec4(.53, .49, -.45, 2.), vec4(.52, .51, .5, 2.), vec4(.53, .49, -.45, 2.));      // height of the front and of the rear plate, sideways place of the rear one; 0 private, 1 for hire, 2 commercial, 3 yellow cab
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
// true: the surface keeps its clear coat and is reflected by mirror.frag
bool shadeCar(int mat, int k, vec3 V, float dist, inout vec3 N, inout vec3 alb, inout float rough, inout vec3 emit) {
    vec3 p = vL, n = vLN; float seed = vI.z; int sw = int(vI.w + .5); bool on = (sw & 1) != 0, brake = (sw & 2) != 0; vec3 dl = vec3(-V.x * vYaw.x - V.y * vYaw.y, V.x * vYaw.y - V.y * vYaw.x, -V.z); dl.z -= dot(dl.xy, vI.xy); float nv = sat(dot(N, V)), day = dot(uFogCol.rgb, vec3(.33));
    if (mat == CARGLASS) {
        if (n.y > .8 && p.y < 0.) { alb = vec3(.62, .65, .68); rough = .04; emit = vec3(0); return false; }      // door mirrors
        float tint = p.y > CC[k].z && abs(n.z) < .75 && n.y > -.2 ? CC[k].w : k == 4 ? .6 : .9; vec3 c = cabin(p + dl * .02, dl, k, seed) * tint * vec3(.93, 1., .97);
        if (n.y < -.3 && k != 7) { vec2 q = vec2(p.x - CA[k].x * .80, p.z - CA[k].w - .13); if (abs(q.y) < .036) { if (abs(q.x) < .024) c = vec3(.75, .74, .70) * day * .9; else if (abs(q.x + .062) < .026) c = vec3(.10, .22, .50) * day * .9; } }      // registration and inspection stickers
        emit = c * (1. - pow(1. - nv, 5.)) * .92; alb = vec3(.058, .064, .064); rough = .04; return false;
    }
    float f = roadFilm(p, n, k, seed); vec3 film = mix(vec3(.105, .098, .088), vec3(.27, .265, .25), smoothstep(.35, .75, vnoise(p.yz * vec2(1.3, 9.) + seed * 17.)));
    if (mat == CARPAINT) {
        float fl = hash11(seed * 37.1); if (fl > .3 && k != 4 && k < 9 && k != 7) alb *= .74 + .42 * nv * nv;      // metallic base coat turns darker at the edge
        N = normalize(N + (vec3(vnoise(p.yz * 2.3 + seed), vnoise(p.xz * 2.1 + 5.), vnoise(p.xy * 2.6 + 9.)) - .5) * .011); alb = mix(alb, film, f * .50); bool coat = f * 1.15 < .35 + .65 * ign(gl_FragCoord.xy + 5.588 * mod(FRAME, 64.)); rough = coat ? .085 : .42; return coat;
    }
    if (mat == TAILLT) {      // ribbed red lens over a dark tray; light guides glow when switched on
        float px = dist * 1.4 / uRes.y, bar = smoothstep(.30, .42, abs(fract(p.z * 21.) - .5) * 2. + .02), rib = .5 + .5 * sin(p.x * 330.) * sin(p.z * 330.); rib = mix(rib, .5, sat(px * 260.)); bar = mix(bar, .6, sat(px * 60.)); alb = vec3(.40, .010, .014) * (.30 + .55 * bar + .30 * rib); emit = vec3(1., .022, .016) * (.15 + 1.05 * bar) * (brake ? day * 1.1 + LAMPS * 34. : on ? day * .20 + LAMPS * 12. : 0.); rough = .085; return true;
    }
    if (mat == HEADLT) {      // light guides and bare bulbs; a tinted panel is the clear lens over a black housing with two projectors in chrome bezels, set back and moving behind it
        rough = .085; vec3 glow = vec3(1., .95, .87) * (day * 3. + LAMPS * 70.); if (vC.r > .5) { alb = vec3(.46, .47, .48); emit = on ? glow * .5 : vec3(0); return true; }
        float t = .055 / max(.35, abs(dl.y)), r = CR[k]; vec2 q = vec2(abs(p.x + dl.x * t), p.z + dl.z * t); vec4 e = CE[k]; float a = length(q - e.xy) / r, b = length(q - e.zw) / r, m = min(a, b), px = dist * 1.4 / uRes.y / r; vec2 w = (a < b ? q - e.xy : q - e.zw) / r;
        float bez = smoothstep(1. - px, 1. + px, m) * (1. - smoothstep(1.22 - px, 1.22 + px, m)), in_ = 1. - smoothstep(1. - px, 1. + px, m); alb = vec3(.055, .058, .062) + vec3(.10) * step(.5, fract(q.y * 55.)) * (1. - in_) * sat(1. - px * 4.); alb = mix(alb, vec3(.34) * (.30 + .70 * sat(.5 - .7 * w.y / max(m, .3))), bez); alb = mix(alb, vec3(.030, .034, .040) + .35 * smoothstep(.45, .1, length(w - vec2(-.3, .35))), in_);
        if (abs(p.y - CD[k].x) < (k > 4 && k != 8 ? .43 : CR[k] * 13.5)) alb = mix(alb, vec3(.42, .13, .012), .55);      // side marker
        emit = on ? glow * (in_ + .10 * bez + .02) : vec3(0); return true;
    }
    if (mat == SIGNM && abs(n.y) > .8 && CN[k].w < .5) { vec2 q = n.y < 0. ? vec2(p.x, p.z - CN[k].x) : vec2(CN[k].z - p.x, p.z - CN[k].y); if (abs(q.x) < .154 && abs(q.y) < .078) { alb = mix(plateFace(p, n, k, seed, dist * 1.4 / uRes.y, q), film, f * .35); rough = .3; emit = alb * (on && n.y > .5 ? LAMPS * 9. : 0.); return false; } }
    if (mat == SIGNM && abs(n.y) > .8) { vec3 c = vC.rgb * 255.; if (abs(c.x - 237.) < 1.6 && (abs(c.z - 39.) < .5 || abs(c.z - 231.) < .5)) { alb = mix(alb, vec3(.006, .014, .075), plateText(p, n, k, seed, dist * 1.4 / uRes.y)); alb = mix(alb, film, f * .35); rough = .3; emit = alb * (on && n.y > .5 ? LAMPS * 9. : 0.); return false; } }
    if (mat == SIGNM) { bool glow = k == 4 ? p.z > 1.69 && on : k == 7 ? p.z > 2. : k >= 10 ? p.z > 1.3 && p.z < 2.30 && n.x < -.5 && hash11(seed * 5.) > .35 : false; emit = alb * (glow ? LAMPS * 60. + (k == 7 ? day * .8 : k == 4 && p.y > .3 ? day * 1.1 : .002) : on && n.y > .5 ? LAMPS * 9. : 0.); return false; }
    if (mat == RUBBERM && n.z > .9 && p.z < .06) {      // the dark under the car: covers fewer and fewer pixels toward the open road
        vec3 F = CF[k]; vec2 q = abs(p.xy - vec2(0., (F.x + F.y) * .5)) - vec2(F.z, (F.y - F.x) * .5); float sd = length(max(q, 0.)) + min(max(q.x, q.y), 0.); if (ign(gl_FragCoord.xy + 5.588 * mod(FRAME, 64.)) > .94 * (1. - smoothstep(-.40, .42, sd))) discard; alb = vec3(.012); rough = .95; return false; }
    if (mat == RUBBERM) { alb = mix(alb, film, .05 + .22 * f); return false; }
    vec2 wh = vec2(min(abs(p.y - CD[k].x), abs(p.y - CD[k].y)), p.z - CD[k].w); if (abs(p.x) > .55 && k != 7 && k < 9 && dot(alb, vec3(.33)) > .2 && dot(wh, wh) < CD[k].w * CD[k].w) { float r = k == 4 ? .6 : hash11(seed * 71.9); alb *= r < .15 ? .07 : r < .5 ? .42 : .86; rough = .32; f *= .8; }      // black, grey and silver wheels
    alb = mix(alb, film, f * .42); return false;
}
