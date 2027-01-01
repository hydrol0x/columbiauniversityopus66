// Brick paving, laid brick by brick out of one scanned-and-cooked sheet of herringbone (tools/cook_ground.py, layer 07). Any bond can be laid from it, because
// every brick of the sheet carries its own half joints. The nearest edges and the direction of each walk come from src/paving.cpp.
uniform highp usampler2D uEdge; uniform vec4 uEdgeR;
const float PW = .0590, PL = .2065, PT = 1.168140, FW = .10325;      // module of one brick on edge (57 x 203 mm and its joints), size of the sheet, module of a brick laid flat (102 mm)
// Poured slabs (src/paving_slabs.cpp): distance to the nearest joint, the way it runs, the number of the slab (0 to 31), or false where none are laid
const ivec2 EDGEN = ivec2(880, 980);      // the map of the brick walks; below it the table of the tiles of slabs and the tiles
vec2 gBrk = vec2(0.);      // place in the brick (m): along it, across it; for streaks across a clinker
vec2 gMid = vec2(0.);      // from here to the middle of the brick, on the ground: what is asked there holds for the whole brick
struct Slab { float d; vec2 dir; float n, wide, nb; };      // wide: an open joint, not a scored one; nb: number of the slab across the nearest joint
float gJoint = -1.;      // distance to the nearest joint of the slabs at this place, for the dirt that lies in it
float slabNo(uvec4 e, int r) { return float(r == 0 ? e.x >> 13u | (e.y >> 15u) << 3u | (e.z >> 15u) << 4u : (r == 1 ? e.y : r == 2 ? e.z : e.w) >> 10u & 31u); }
bool slabHere(vec2 p, out Slab s) {
#ifdef NO_SLABS
    s.d = 9.; s.dir = vec2(1., 0.); s.n = s.wide = s.nb = 0.; return false;
#endif
    s.d = 9.; s.dir = vec2(1., 0.); s.n = s.wide = s.nb = 0.; ivec2 c = ivec2(floor((p - vec2(-760., -1320.)) * 2.)), t = c >> 4; if (any(lessThan(c, ivec2(0))) || t.x >= 195 || t.y >= 315) return false;
    int i = t.y * 195 + t.x, k = i >> 2, n = int(texelFetch(uEdge, ivec2(k % EDGEN.x, EDGEN.y + k / EDGEN.x), 0)[i & 3]) - 1; if (n < 0) return false; uvec4 e = texelFetch(uEdge, ivec2(n % 55, n / 55) * 16 + (c & 15) + ivec2(0, EDGEN.y + 18), 0); int kind = int(e.x >> 10u & 7u); vec2 f = p - (vec2(c) + .5) * .5 - vec2(-760., -1320.);
    if (kind == 7) { if (e.y == 0u) return false; ivec2 g = clamp(ivec2(floor(f * 8. + 2.)), 0, 3); f -= (vec2(g) - 1.5) * .125; e = texelFetch(uEdge, ivec2(int(e.z) * 4, int(e.w) + (int(e.y) - 1) * 4) + g, 0); kind = int(e.x >> 10u & 7u); if (kind == 7) return false; }      // more joints than one cell holds: sixteen smaller ones
    float a = float(e.x & 1023u) * .00306796158, b = float(e.z & 1023u) * .00306796158; vec2 u = vec2(cos(a), sin(a)), v = vec2(cos(b), sin(b)); float o1 = dot(f, vec2(-u.y, u.x)) + float(int(e.y & 1023u) - 512) * .001, o2 = dot(f, vec2(-v.y, v.x)) + float(int(e.w & 1023u) - 512) * .001; int r = 0; bool two = false;
    if (kind > 4) { float g = dot(u, v) < 0. ? -o2 : o2; if (kind == 5 ? g > o1 : g < o1) { o1 = g; u = v; } }      // a joint that bends here
    if (kind > 0) { s.d = abs(o1); s.dir = u; s.wide = float(e.w >> 15u) * .45 /* the filling has weathered: a little paler than the slab, never white */; if (o1 > 0.) r = 1; } if (kind == 2 || kind == 3 && o1 > 0. || kind == 4 && o1 <= 0.) { if (abs(o2) < s.d) { s.d = abs(o2); s.dir = v; s.wide = 0.; two = true; } if (o2 > 0.) r += 2; }
    int o = two ? r ^ 2 : kind == 3 ? (r == 0 ? (o2 > 0. ? 3 : 1) : 0) : kind == 4 ? (r == 1 ? (o2 > 0. ? 2 : 0) : 1) : r ^ 1; s.n = slabNo(e, r); s.nb = kind == 0 ? s.n : slabNo(e, o); return true;
}
vec2 gFlag = vec2(-1.);      // number of the flag here and of the one across the nearest joint (slabHere() in paving.glsl); -1: no flag of a street
vec2 gTilt = vec2(0.);      // slabs settle, each a little its own way: added to the normal
// one slab in three has sunk or risen by up to 8 mm: a dark line of shade and grit under the lip of the higher one, whose own edge is worn pale
float slabLip(float n, float nb, float d, float px) { vec2 h = vec2(hash11(n * 3.7 + 5.), hash11(nb * 3.7 + 5.)); h = sign(h - .5) * max(abs(h - .5) - .33, 0.) * .048; float s = h.y - h.x, near = clamp(1.5 - px * 60., 0., 1.); return s > 0. ? 1. - near * min(1., s * 170.) * .60 * exp(-d / (s * 1.6 + .002)) : 1. + near * min(1., -s * 170.) * .22 * smoothstep(.010, .003, d); }
vec2 slabTilt(float n) { return (hash22(vec2(n, 907.)) - .5) * .018; }
// no brick lies quite like its neighbours; one in sixty stands a few millimetres proud on one side and catches the low sun (film of early autumn, 1012, 1268)
vec2 brickTilt(vec2 r) { vec2 q = fract(r * vec2(37.7, 53.3) + r.yx * 11.9) - .5; return q * (r.y > .983 ? .15 : .022); }
// The sand under the bricks gives way: hollows and humps of 5 to 15 mm, one to three metres across. One height for the whole bed, and its slope from it, so that light, sheen and wet follow the same hollow (rise in metres per metre along x and y)
float bedHigh(vec2 p) { return .024 * vnoise(p * .55 + 11.) + .010 * vnoise(p * 1.25 + 53.); }
vec2 bedSlope(vec2 p) { float h = bedHigh(p); return vec2(bedHigh(p + vec2(.14, 0.)) - h, bedHigh(p + vec2(0., .14)) - h) / .14; }
// 0 to 1: blots of grey-black resin or asphalt poured over lost or broken bricks, 20 to 50 cm across, two or three together (820, 1010: Revson's bridge)
float resin(vec2 p) {
#if TIER < 1
    return 0.;
#endif
   float m = 0.; vec2 c = floor(p / 1.9); if (vnoise(p * .13 + 41.) < .54) return 0.; for (int k = 0; k < 4; k++) { vec2 g = c + vec2(k & 1, k >> 1) - step(fract(p / 1.9), vec2(.5)), h = hash22(g + 611.); if (hash12(g + 87.) > .34) continue; vec2 d = p - (g + .5 + (h - .5) * .6) * 1.9; m = max(m, 1. - length(d * vec2(1., 1.2 + .8 * h.x)) / (.10 + .17 * h.y)); }
    return m <= 0. ? 0. : smoothstep(.0, .12, m + 1.1 * (vnoise(p * 6.3 + 5.) * .55 + vnoise(p * 17.) * .45 - .62));
}
// the pavers of the Law School's plaza: a darker streak through the middle of the face, along the row in one and across it in the next, strong in some, hardly seen in others (autumn film 944 to 964)
float streak(vec2 r) { vec2 h = fract(r * vec2(17.3, 29.1) + r.yx * 5.7); float v = (h.x < .5 ? gBrk.x : gBrk.y) + (h.y - .5) * .036, w = .016 + .016 * fract(h.y * 9.7); return smoothstep(w + .009, w - .004, abs(v)) * smoothstep(.10, .75, fract(h.x * 7.9 + h.y * 3.1)); }
struct Brick { vec2 at; mat2 M; vec2 r; float gap; };   // place on the sheet (m), turn from the ground to the sheet, two random numbers, distance to the nearest line where two bonds or a kerb meet
// herringbone of bricks W wide with zigzag rows along x: number of the brick at p, orientation in z
vec3 herring(vec2 p, float W) {
    float a = (p.x + p.y) * .70710678, b = (p.y - p.x) * .70710678, j0 = floor((a + b) / (2. * PL)); vec3 id = vec3(0); float m = -9.;
    for (int n = 0; n < 3; n++) {
        float j = j0 - float(n) + 1., i = -floor((b - j * PL) / W), q = a - i * W - j * PL, e = min(q, PL - q); if (e > m) { m = e; id = vec3(i, j, 0.); }
        i = floor((a - j * PL - PL) / W); q = b + i * W - j * PL; e = min(q, PL - q); if (e > m) { m = e; id = vec3(i, j, 1.); }
    }
    return id;
}
// a brick lying along d (unit), local place l (along, across), number id; k: narrowness of the sheet's bricks against this one (bricks laid flat are 102 mm wide: the face is stretched, the joints are not)
Brick single(vec2 l, vec2 d, vec2 id, float k) {
    gBrk = l; gMid = -d * l.x - vec2(-d.y, d.x) * l.y; Brick b; b.r = hash22(id + 1031.); vec2 h = hash22(id + 1007.), g = hash22(id * 1.3 + 77.); vec2 e = sign(g - .5) + step(abs(g - .5), vec2(0.)); float i = floor(h.x * 14.), j = floor(h.y * 4.), ca = PL * .5 + i * PW + j * PL, cb = PW * .5 - i * PW + j * PL; const float s = .70710678, J = .012;
    if (k < 1.) { float H = .5 * PW / k, t = abs(l.y); k = t > H - J ? 1. : (.5 * PW - J) / (H - J); l.y = sign(l.y) * (k == 1. ? t - H + .5 * PW : t * k) / k; }
    mat2 A = mat2(vec2(s, s) * e.x, vec2(-s, s) * e.y * k); b.at = vec2(ca - cb, ca + cb) * s + A * l; b.M = A * transpose(mat2(d, vec2(-d.y, d.x))); b.gap = 9.; return b;
}
// Microsoft's compiler writes a function out anew for each place that calls it, and its time grows faster than the text. So whoever may need one of many bricks only writes down which, and calls single() once at the end.
// run: a running bond along d instead, with l the place along and across its rows, id.x its seed and k the width of a row
Brick lay(bool run, vec2 l, vec2 d, vec2 id, float k) {
    if (run) { float row = floor(l.y / k), x = l.x / PL + .5 * mod(row, 2.) + .06 * (hash11(row * 1.7 + id.x) - .5); l = vec2((fract(x) - .5) * PL, l.y - (row + .5) * k); id = vec2(floor(x) + id.x * 13., row); k = PW / k; }
    return single(l, d, id, k);
}
// the bands between the slabs of the north plaza, five flat bricks wide: 1 bricks along x, 2 along y; 3 rings of headers round the foot of Mudd's drum (650), 4 round the sundial, a ring of headers outside and inside; 5 as 1 with a course along either edge
Brick band(vec2 p, int k) {
    const float B = 5. * PL; const vec2 X = vec2(1., 0.), Y = vec2(0., 1.); bool run = true; vec2 l = p, d = X, id = vec2(3., 0.); float w = FW; int by = -1;
    if (k == 2 && p.x < 0. && p.x > -36.3) { const int K[10] = int[10](688, 705, 722, 757, 773, 790, 808, 825, 842, 859); for (int i = 0; i < 10; i++) { float e = p.y - float(K[i]) * PL; if (e > 0. && e < B) { by = i; l.y = e; break; } } }
    if (by >= 0) { if (l.y < FW) id.x = 5.; else if (l.y > B - FW) id.x = 6.; else { l = vec2(l.y - FW, -p.x); d = Y; id.x = 4.; } }      // beside the deck: a course along either edge here too
    else if (k == 2) { l = vec2(p.y, -p.x); d = Y; id.x = 4.; }
    else if (k == 5) { float e = p.x + (p.x < -31.5 ? 33.866 : 30.3555); if (e < FW) { l = vec2(p.y, e); d = Y; id.x = 5.; } else if (e > B - FW) { l = vec2(p.y, e); d = Y; id.x = 6.; } else l = vec2(e - FW, p.y); }
    else if (k > 2) {
        vec2 q = p - (k == 4 ? vec2(-33.35, 153.21) : vec2(42.41, 170.72)); float r = length(q), a = atan(-q.y, -q.x), R = k == 4 ? 2.52 : 6.81, v = R - r, row = k == 3 ? floor(v / PL) : v < PL ? 0. : v > 1.033 - PL ? (1.033 / PL - 1.) : 9.; vec2 n = q / r;
        if (row < 9.) { float m = R - (row + .5) * PL, u = a * m / FW + .37 * row, i = floor(u); run = false; l = vec2(v - (row + .5) * PL, (i + .5 - u) * FW); d = -n; id = vec2(i, row + 40.); w = PW / FW; }
        else id.x = 7.;      // between the two rings of headers the bricks lie straight, cut to the curve
    }
    return lay(run, l, d, id, w);
}
float zoneOf(vec2 p, vec4 r) { vec2 d = min(p - r.xz, r.yw - p); return smoothstep(-2., 2., min(d.x, d.y)); }      // r: x0 x1 y0 y1, soft over four metres
// The paving was laid and mended at different times, and its red differs from court to court: measured on the autumn film in sun and shade, area by area. Low Plaza is an even crimson with fine pale joints; along College Walk and to the north it is greyer.
// mean: colour of the sheet as a whole, j: 1 in a joint
void brickArea(vec2 p, bool deck, vec3 mean, float j, inout vec3 alb) {
#if TIER < 1
    return;
#endif
   if (deck) { if (p.x > 115.) alb *= vec3(.80, .895, .88); alb *= mix(vec3(1.), vec3(.76, .95, 1.16), zoneOf(p, vec4(-70., 40., 58., 160.))); return; }
    float low = zoneOf(p, vec4(-46., 46., -106., -38.)), up = low * smoothstep(-64., -60., p.y) /* the walk at the head of the steps; the one at their foot has dark joints (kid 144, tour 186) */, w = zoneOf(p, vec4(-120., 118., -142., -106.));
    vec3 k = mix(vec3(1.), vec3(1.0, 1.05, 1.0), w); k = mix(k, vec3(1.24, 1.05, .89), zoneOf(p, vec4(46., 115., -106., 40.))); k = mix(k, vec3(.83, 1.04, 1.27), max(max(zoneOf(p, vec4(-120., 115., 63., 215.)), zoneOf(p, vec4(-120., -32., 57., 215.))), zoneOf(p, vec4(40., 118., 40., 215.))));
    k = mix(k, vec3(.86, 1.00, .88), zoneOf(p, vec4(-120., -46., -106., 60.)));      /* the walks round Earl Hall: 16 April 2026 */ k = mix(k, vec3(1.06, 1.03, 1.05), zoneOf(p, vec4(-120., 66., -265., -142.))); k = mix(k, vec3(.69, .87, 1.11), zoneOf(p, vec4(-120., -66., -166., -138.))); k = mix(k, vec3(.95, .80, .84), low);
    // a path is laid of one delivery: brick by brick the tone hardly changes, and the joints are thin and half full of dust, not black (sept 186 to 196, 228, 350 to 396, tour 676)
    { float even = 1. - low; float l = dot(alb, vec3(.3, .6, .1)), l0 = dot(mean, vec3(.3, .6, .1)) * 1.05; alb = mix(alb, mix(alb * clamp(l0 / max(l, 1e-4), .5, 2.), mean * 1.05, .45), .60 * even * (1. - j)); alb = mix(alb, mean * .40, .62 * even * j); }
    k = mix(k, vec3(1.12, 1.42, 1.21), smoothstep(44., 48., abs(p.x + .5)) * smoothstep(120., 116., abs(p.x)) * smoothstep(18., 16., abs(p.y + 104.75)));      // the walks beside College Walk, from gate to gate: tan and orange, no crimson (dated photographs of 16 April 2026); without an end it turned the terrace on Morningside Drive green
    float south = smoothstep(3.0, 2.6, abs(p.y + 117.6)) * smoothstep(58., 52., abs(p.x + .8)); alb = mix(alb, mean, south * mix(.60, .34, j)); k *= mix(vec3(1.), vec3(1.07, .80, .75), south);      // the walk at the head of the steps to South Lawn: one even orange red, hardly a dark brick (sept 504 to 510, 1884 to 1896)
    if (up > 0.) {      // joints pinkish from the dust of the bricks, about every third stretch of a hand's length filled with it (film 1776, 570)
        float s = smoothstep(.36, .60, vnoise(p * .37 + 5.) * .35 + vnoise(p * 1.9) * .25 + vnoise(p * 9.7) * .40); alb = mix(alb, mean, .84 * up * (1. - j)); alb = mix(alb, mix(mean * 1.08, vec3(.250, .152, .146), .15 + .85 * s), .88 * up * j);
    } alb *= k;
}
// The oldest brick of the campus, the strip between the steps of Low Plaza and the lawns of College Walk: carts have driven over it for decades. Its courses wander, most bricks lie joint to joint, pale mortar shows in stretches,
// corners are broken off and filled, here and there mortar was spread over several bricks, single bricks are plum-coloured (sept 528 to 534, kid 142 to 150)
float gOld = 0.;
float oldHere(vec2 p) {
#if TIER < 1
    return 0.;
#endif
    vec2 d = min(p - vec2(-63., -99.), vec2(63., -84.) - p); return smoothstep(0., .4, min(d.x, d.y));
}
void oldBrick(vec2 p, vec2 r, float j, float px, float pk, vec3 mean, inout vec3 alb, inout float rough, inout float ao) {
    if (gOld <= 0.) return; vec3 was = alb; vec2 h = hash22(r * 391. + 5.), g = hash22(r * 173. + 31.); float n37 = vnoise(p * 37.), n9 = vnoise(p * 9.), n83 = vnoise(p * 83.); vec3 lime = vec3(.262, .182, .168) * (.66 + .68 * n37), base = mean * vec3(1.13, .94, 1.15);
    // crimson and even; from one brick to the next a tenth, a dozen in a hundred are plum, one or two nearly slate
    float v = vnoise(p * .55 + 3.) * .55 + vnoise(p * 2.3 + 9.) * .25 + .30 * r.x; alb = mix(alb, base * (.94 + .12 * r.y), .90 * (1. - j)); alb *= mix(vec3(1.), mix(vec3(1.03, .985, .96), vec3(.95, .95, 1.05), smoothstep(.38, .72, v)), 1. - j); alb *= mix(vec3(1.), h.x > .993 ? vec3(.46, .76, .84) : vec3(.74, .78, .90), pk * step(.965, h.x) * (1. - j));
    alb *= 1. + .16 * (n37 - .5) + .14 * (n9 - .5);
    float f = vnoise(p * .62 + 71.) * .46 + vnoise(p * 2.7 + 13.) * .30 + n9 * .24, pale = smoothstep(.61, .72, f) * smoothstep(8.5, 3.5, abs(p.x - 2. + 4. * (n9 - .5)));      /* the mortar lies in the middle, where people come down the steps, in patches a stride or two across; between them and to either side the joints are dark (tour 190, sept 528, kid 144). It used to lie in every second joint and stood there as a net of white dashes */ alb = mix(alb, base * .40, .50 * j * (1. - pale)); float fill = pale * j; alb = mix(alb, lime, .90 * fill * (1. - .5 * smoothstep(.004, .014, px)));
    if (pk > 0.) {
        // the joint itself: a line of mortar as wide as the brick is worn, thicker where two corners meet, broken off here and there; without mortar an open dark slit
        vec2 q = abs(gBrk) - vec2(PL, PW) * .5 + .011; float d = length(max(q, vec2(0.))) + min(max(q.x, q.y), 0.) - .011 + (n83 - .5) * .0045 + (n37 - .5) * .004, w = mix(.0006, .0032, pale * smoothstep(.30, .60, n9 * .6 + .4 * g.y)) * (.55 + .9 * n37), m = pk * smoothstep(-w - px, -w + px, d) * min(1., 1.5 * w / px); alb = mix(alb, lime, .70 * m * pale); alb = mix(alb, base * .30, .70 * pk * smoothstep(-.0022 - px, -.0022 + px, d) * min(1., .006 / px) * (1. - pale) * smoothstep(.35, .60, n9 * .5 + .5 * h.y)); fill = max(fill, m * pale);
        q = abs(gBrk) - vec2(PL, PW) * .5 + .007; m = pk * step(0., min(q.x, q.y)) * smoothstep(.0035, .0055, length(max(q, vec2(0.)))) * smoothstep(.52, .62, n9 * .6 + .4 * h.y) * min(1., .008 / px) * (.10 + .90 * pale); alb = mix(alb, lime, .85 * m); fill = max(fill, m);      // a crumb of mortar left where corners meet
        if (g.x < .16) { vec2 e = vec2(PL, PW) * .5 - gBrk * (sign(h - .5) + step(abs(h - .5), vec2(0.))); float big = .008 + .026 * g.y * g.y, c = e.x * .62 + e.y + (n83 - .5) * .014 + (n37 - .5) * .022; m = pk * smoothstep(big + px, big - px, c); alb = mix(alb, pale > .35 ? lime * .90 : base * .34, .90 * m); fill = max(fill, m * step(.35, pale)); }      // a corner gone, filled with mortar where there is any, else with dirt
        vec2 s = p / 1.7, c = floor(s); for (int k = 0; k < 4; k++) { vec2 n = c + vec2(k & 1, k >> 1) - step(fract(s), vec2(.5)), o = hash22(n + 233.); if (hash12(n + 19.) > .16 || pale <= 0.) continue; vec2 d = p - (n + .5 + (o - .5) * .6) * 1.7; d = mat2(.8, .6, -.6, .8) * d; float m = 1. - length(d * vec2(1., 1.7 + o.y)) / (.10 + .20 * o.x); if (m <= 0.) continue;
            m = smoothstep(.08, .34, m * .55 + .80 * (vnoise(p * 11. + 3.) * .35 + vnoise(gBrk * vec2(23., 90.) + r * 91.) * .65) - .45 + .16 * j) * pale; alb = mix(alb, lime * 1.05, .66 * m); fill = max(fill, m); }      // mortar spread over several bricks and worn through again
    }
    float end = smoothstep(62., 49., abs(p.x)); end = mix(end, step(hash12(r * 57. + 3.), end), .6 * pk * (1. - j)); alb = mix(was, alb, end); fill *= end;      // past the ends of the steps the old brick gives way to the younger one brick by brick; it stopped at a straight line across the walk
    ao = mix(ao, 1., .55 * fill); rough = mix(rough, .93, fill);
}
bool gBorder = false;      // the brick belongs to the courses along a kerb
// Where most people walk the field of two paths is worn to a grey-brown, while the courses along the kerb keep their red: from John Jay north nearly to Hamilton (film of early autumn, 352 to 396) and the one past Lewisohn to Dodge (1544, 1552), not its neighbour down to Broadway, which is evenly red (1542); before John Jay's doors and round the temple the brick stayed red (336, 346, 368). Lightness stays.
void wornField(vec2 p, vec2 unit, inout vec3 alb) {
    float k = max(smoothstep(-222.5, -219., p.y) * (1. - .7 * smoothstep(-205., -200., p.y) * smoothstep(-182., -188., p.y)) * smoothstep(-156., -172., p.y) * step(abs(p.x - 79.9), 4.5), .65 * step(abs(p.x + 86.6), 2.2) * smoothstep(-16.6, -17.8, p.y) * step(-33.24, p.y)); if (k <= 0. || gBorder) return;
    k *= .72 + .5 * vnoise(p * .9 + 17.) - .22 * smoothstep(.8, .95, unit.x); alb = mix(alb, dot(alb, vec3(.2126, .7152, .0722)) * mix(vec3(1.52, .86, .68), vec3(1.32, .90, .84), unit.y), min(k, 1.) * .88);
}
// kind 0: the walks; 1: Revson's bridge, bricks laid flat in basket weave (978 to 1200), 2: the plaza by the Law School, rows of 21 cm along x, the pavers nearly square (autumn film 944 to 964)
// zones of the walks: 1, 2 herringbone of bricks on edge, rows along x or y; 3, 4 running bond of the same; 5 herringbone of bricks laid flat, rows along y; 6, 7 running bond of flat bricks along x or y
Brick pave(vec2 p, int kind) {
    ivec2 c = ivec2(floor((p - uEdgeR.xy) * uEdgeR.z)); uvec4 e = uvec4(32u, 0u, 0u, 0u); if (all(greaterThanEqual(c, ivec2(0))) && all(lessThan(c, EDGEN))) e = texelFetch(uEdge, c, 0); int zone = int(e.x >> 4u & 7u), n = int(e.x & 15u), k0 = int(e.y | e.z << 16u); float gap = 9., k = 1.; bool run = false, set = false; vec2 l = p, d = vec2(1., 0.), id = vec2(0.);      // set: the brick is found
    if (n > 0) {
        // the strips of border that touch this cell (Strips in src/paving.cpp), each with its own two ends. A border along a kerb runs through and bands end at it; where two bands meet the one running uptown goes through
        const float WIDE[8] = float[8](0., .0590, .2065, .3245, .2655, .2655, .1770, .10325); vec2 f = p - (vec2(c) + .5) / uEdgeR.z - uEdgeR.xy, D = vec2(1., 0.); float best = 9e3, near = 9., side = 0., O = 0., cut = 9., under = 9.; int prof = 0, ph = 0, by = 0;
        for (int i = 0; i < n; i++) {
            int q = k0 + 2 * i; ivec2 at = ivec2(q % EDGEN.x, int(uEdgeR.w) + q / EDGEN.x); uvec4 a = texelFetch(uEdge, at, 0), b = texelFetch(uEdge, at + ivec2(1, 0), 0); float an = float(a.x) * 9.58737992e-5; vec2 d = vec2(cos(an), sin(an)); if (min(abs(d.x), abs(d.y)) < 2e-5) d = floor(d + .5);
            float o = dot(f, vec2(-d.y, d.x)) + float(a.y) * .0001 - 3.2768, s = dot(f, d), s0 = (float(b.x) - 32768.) * .000125, s1 = (float(b.y) - 32768.) * .000125, e0 = (s - (float(a.z) * .0001 - 3.2768 + s0 * o)) / sqrt(1. + s0 * s0), e1 = (float(a.w) * .0001 - 3.2768 + s1 * o - s) / sqrt(1. + s1 * s1), in1 = min(e0, e1); int w = int(b.z), pr = w >> 5 & 7, rank = w >> 13; bool on = (int(b.w) >> (e0 < e1 ? 0 : 1) & 1) == 1;
            if ((w >> 9 & 1) == 1) { float r0 = length(vec2(max(-in1, 0.), o)), r = r0 + (in1 < 0. ? 2. : 0.); if (r < near - 1e-3 || r < near + 1e-3 && abs(o) > abs(side)) { near = r; side = o; by = r0 < (in1 < 0. ? .35 : .75) ? o >= 0. ? 2 : w >> 10 & 7 : 0; } }      // the bond changes along a band
            if (kind > 0 || pr == 0) { if (in1 > 0.) under = min(under, abs(o)); continue; }
            float B = WIDE[pr], low = rank > 0 ? 0. : (w >> 8 & 1) == 1 ? -.30 : -.03;
            if (in1 > 0. && o > low && o < B) { float key = float(rank) * 10. + (o < 0. ? 5. - o : o); if (key < best) { if (rank == 0 && best < 5.) gap = min(gap, (best - key) * .7); best = key; prof = pr; ph = w & 31; D = d; O = o; cut = on ? 9. : in1; } else if (rank == 0 && key < 5.) gap = min(gap, (key - best) * .7); }
            else { float far = max(o - B, low - o); if (far > -in1 || !on) { if (rank > 0) under = min(under, max(far, -in1)); else gap = min(gap, max(far, -in1)); } }      // how far off its edge
        }
        if (by > 0) zone = by;
        if (best > 9.) gap = min(gap, under);      // a band ends at the border: its lines do not run on through it
        if (prof > 0) {      // 1 one along, 2 one across, 3 a course set across between two along; 4, 5 one across and one along, that on the field or on the kerb; 6 three along; 7 one along of bricks laid flat. On a curve the bricks are counted along it
            gBorder = set = true; float B = WIDE[prof], u = dot(p, D) + (ph > 0 ? float(ph - 1) * .0142414 : 0.), h = prof == 3 || prof == 5 ? O - PW : prof == 2 || prof == 4 ? O : -1.; bool across = h >= 0. && h < PL;
            if (across) { float i = floor(u / PW); l = vec2(h - .5 * PL, (i + .5) * PW - u); d = vec2(-D.y, D.x); id = vec2(i, 60.); } else { run = true; l = vec2(u, h >= PL ? h - PL + PW : O); d = D; id = vec2(3., 0.); k = prof == 7 ? FW : PW; }
            gap = min(min(gap, cut), min(O > -.004 ? abs(O) : 9., min(B - O, h > -1. ? min(abs(h), abs(h - PL)) : 9.)));
        }
    }
    if (set) {} else if (kind == 2) {
#if TIER > 0
        vec2 j = p - vec2(218.40, -19.20); bool ew = abs(j.y) < PL && p.x > 203.7 && p.x < 239.9, ns = abs(j.x) < PL && p.y > -24. && p.y < 13.; if (ew || ns) {      // rows of half pavers on either side of the two expansion joints (photograph of 30 November 2026)
            if (ew && ns) ew = abs(j.y) < abs(j.x); float a = ew ? j.y : j.x, u = ew ? p.x : p.y, side = a < 0. ? 0. : 1., i = floor(u / FW + side * .37); vec2 d = ew ? vec2(0., 1.) : vec2(1., 0.); float v = u - (i + .5 - side * .37) * FW; Brick b = single(vec2(a - (side - .5) * PL, ew ? -v : v), d, vec2(i, 90. + side + (ew ? 0. : 7.)), PW / FW); b.gap = min(gap, abs(abs(a) - PL)); return b; }
#endif
        const float LS = .217; float row = floor(p.y / PL), x = p.x / LS + hash11(row * 1.7 + 3.), i = floor(x); vec4 e = i + vec4(-1., 0., 1., 2.); e.x += .14 * (hash12(vec2(e.x, row)) - .5); e.y += .14 * (hash12(vec2(e.y, row)) - .5); e.z += .14 * (hash12(vec2(e.z, row)) - .5); e.w += .14 * (hash12(vec2(e.w, row)) - .5);      // where the joints of this row fall
        if (x < e.y) { e.z = e.y; e.y = e.x; i -= 1.; } else if (x > e.z) { e.y = e.z; e.z = e.w; i += 1.; } float h = .5 * LS * (e.z - e.y), a = LS * (x - .5 * (e.y + e.z)), t = h - abs(a); a = sign(a) * (t < .012 ? .5 * PL - t : abs(a) * (.5 * PL - .012) / (h - .012));
        set = true; l = vec2(a, p.y - (row + .5) * PL); id = vec2(i, row); k = PW / PL;
    }
    else if (kind == 1) { vec2 c = floor(p / PL), m = (fract(p / PL) - .5) * PL; set = true; k = PW / FW;
        if (mod(c.x + c.y, 2.) < .5) { float r = floor(m.y / FW); l = vec2(m.x, m.y - (r + .5) * FW); id = c * vec2(1., 2.) + vec2(0., r); } else { float r = floor(-m.x / FW); l = vec2(m.y, -m.x - (r + .5) * FW); d = vec2(0., 1.); id = c * vec2(1., 2.) + vec2(700., r); }
    }
    else if (zone == 5) {
        const float R2 = .70710678; vec2 q = vec2(p.y, -p.x); vec3 h = herring(q, FW); float a = (q.x + q.y) * R2 - h.y * PL - h.x * FW, c = (q.y - q.x) * R2 - h.y * PL + h.x * FW; set = true; k = PW / FW;
        if (h.z > .5) { l = vec2(c - .5 * PL, PL + .5 * FW - a); d = vec2(-R2, -R2); id = vec2(h.x, h.y + 5003.); } else { l = vec2(a - .5 * PL, c - .5 * FW); d = vec2(-R2, R2); id = h.xy; }
    }
    else if (zone > 2) { set = run = true; k = zone > 4 ? FW : PW; if (zone < 5 && p.y < -184. && p.x > 70.) gBorder = true; /* the eight narrow courses along the court before John Jay */ if (zone == 3 || zone == 6) id.x = 3.; else { l = vec2(p.y, -p.x); d = vec2(0., 1.); id.x = 4.; } }
    if (set) { Brick b = lay(run, l, d, id, k); b.gap = gap; return b; }
    bool ns = zone == 2; mat2 M = ns ? mat2(0., -1., 1., 0.) : mat2(1., 0., 0., 1.); vec2 q = M * p; gOld = kind == 0 ? oldHere(p) : 0.; if (gOld > 0.) q += gOld * ((vec2(vnoise(p * .83 + 3.), vnoise(p * .83 + 57.)) - .5) * .056 + (vec2(vnoise(p * 2.6 + 17.), vnoise(p * 2.6 + 91.)) - .5) * .016); vec3 h = herring(q, PW); id = h.xy + vec2(0., h.z * 5003. /* times .1030 no whole number: with 5000 the two bricks of every corner were given the same chance numbers and stood there as pairs */ + (ns ? 911. : 0.)); Brick b; b.r = hash22(id + 1031.);
    if (gOld > 0.) {      // place in the brick; it is turned by up to two degrees, pushed by some millimetres and its joints are closed more or less
        const float R2 = .70710678; float a = (q.x + q.y) * R2 - h.y * PL - h.x * PW, c = (q.y - q.x) * R2 - h.y * PL + h.x * PW; bool z = h.z > .5; vec2 u = z ? vec2(-R2, R2) : vec2(R2, R2), w = z ? vec2(R2, R2) : vec2(-R2, R2), l = z ? vec2(c - .5 * PL, a - PL - .5 * PW) : vec2(a - .5 * PL, c - .5 * PW), j = hash22(id + 67.) - .5, g = hash22(id + 401.); gBrk = l;
        float t = j.x * .062, tight = mix(1., .885, smoothstep(.28, .52, vnoise(p * 1.1 + 29.) * .5 + g.x * .5)); vec2 n = (l + t * vec2(-l.y, l.x)) * vec2(mix(1., tight, .35), tight) + vec2(j.y, g.y - .5) * .004; q += gOld * (u * (n.x - l.x) + w * (n.y - l.y)); }
    b.at = q + floor(hash22(id + 1007.) * vec2(14., 4.)) * vec2(PW, PL) * 1.41421356; b.M = M; b.gap = gap; return b;
}
// anisotropic filtering by hand: where bricks fetched from different places meet, some drivers take the footprint from the jump instead of the given gradients and dot the joint
void brickTex(vec3 st, vec2 gx, vec2 gy, out vec4 c, out vec4 n) {
    float a = length(gx), b = length(gy);
#ifdef NO_ANISO
    b = a = max(a, b);
#endif
    vec2 mj = a > b ? gx : gy; float hi = max(a, b), lo = max(min(a, b), hi / 7.), k = clamp(ceil(hi / lo - .25), 1., 7.), lod = log2(max(lo * float(textureSize(uAlb, 0).x), 1e-6)); c = vec4(0); n = vec4(0);
    for (float i = 0.; i < k; i++) { vec3 q = vec3(st.xy + mj * ((i + .5) / k - .5), st.z); c += textureLod(uAlb, q, lod); n += textureLod(uNrm, q, lod); } c /= k; n = (n / k).agbr;
}
