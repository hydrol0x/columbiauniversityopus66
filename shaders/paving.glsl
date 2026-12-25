// Brick paving, laid brick by brick out of one scanned-and-cooked sheet of herringbone (tools/cook_ground.py, layer 07). Any bond can be laid from it, because
// every brick of the sheet carries its own half joints. The nearest edges and the direction of each walk come from src/paving.cpp.
uniform highp usampler2D uEdge; uniform vec4 uEdgeR;
const float PW = .0590, PL = .2065, PT = 1.168140, FW = .10325;      // module of one brick on edge (57 x 203 mm and its joints), size of the sheet, module of a brick laid flat (102 mm)
// Poured slabs (src/paving_slabs.cpp): distance to the nearest joint, the way it runs, the number of the slab (0 to 31), or false where none are laid
const ivec2 EDGEN = ivec2(880, 980);      // the map of the brick walks; below it the table of the tiles of slabs and the tiles
vec2 gBrk = vec2(0.);      // place in the brick (m): along it, across it; for streaks across a clinker
struct Slab { float d; vec2 dir; float n, wide, nb; };      // wide: an open joint, not a scored one; nb: number of the slab across the nearest joint
float gJoint = -1.;      // distance to the nearest joint of the slabs at this place, for the dirt that lies in it
float slabNo(uvec4 e, int r) { return float(r == 0 ? e.x >> 13u | (e.y >> 15u) << 3u | (e.z >> 15u) << 4u : (r == 1 ? e.y : r == 2 ? e.z : e.w) >> 10u & 31u); }
bool slabHere(vec2 p, out Slab s) {
#ifdef NO_SLABS
    s.d = 9.; s.dir = vec2(1., 0.); s.n = s.wide = s.nb = 0.; return false;
#endif
    s.d = 9.; s.dir = vec2(1., 0.); s.n = s.wide = s.nb = 0.; ivec2 c = ivec2(floor((p - vec2(-760., -1320.)) * 2.)), t = c >> 4; if (any(lessThan(c, ivec2(0))) || t.x >= 195 || t.y >= 315) return false;
    int i = t.y * 195 + t.x, k = i >> 2, n = int(texelFetch(uEdge, ivec2(k % EDGEN.x, EDGEN.y + k / EDGEN.x), 0)[i & 3]) - 1; if (n < 0) return false; uvec4 e = texelFetch(uEdge, ivec2(n % 55, n / 55) * 16 + (c & 15) + ivec2(0, EDGEN.y + 18), 0); int kind = int(e.x >> 10u & 7u); if (kind == 7) return false;
    vec2 f = p - (vec2(c) + .5) * .5 - vec2(-760., -1320.); float a = float(e.x & 1023u) * .00306796158, b = float(e.z & 1023u) * .00306796158; vec2 u = vec2(cos(a), sin(a)), v = vec2(cos(b), sin(b)); float o1 = dot(f, vec2(-u.y, u.x)) + float(int(e.y & 1023u) - 512) * .001, o2 = dot(f, vec2(-v.y, v.x)) + float(int(e.w & 1023u) - 512) * .001; int r = 0; bool two = false;
    if (kind > 4) { float g = dot(u, v) < 0. ? -o2 : o2; if (kind == 5 ? g > o1 : g < o1) { o1 = g; u = v; } }      // a joint that bends here
    if (kind > 0) { s.d = abs(o1); s.dir = u; s.wide = float(e.w >> 15u); if (o1 > 0.) r = 1; } if (kind == 2 || kind == 3 && o1 > 0. || kind == 4 && o1 <= 0.) { if (abs(o2) < s.d) { s.d = abs(o2); s.dir = v; s.wide = 0.; two = true; } if (o2 > 0.) r += 2; }
    int o = two ? r ^ 2 : kind == 3 ? (r == 0 ? (o2 > 0. ? 3 : 1) : 0) : kind == 4 ? (r == 1 ? (o2 > 0. ? 2 : 0) : 1) : r ^ 1; s.n = slabNo(e, r); s.nb = kind == 0 ? s.n : slabNo(e, o); return true;
}
vec2 gTilt = vec2(0.);      // slabs settle, each a little its own way: added to the normal
// one slab in three has sunk or risen by up to 8 mm: a dark line of shade and grit under the lip of the higher one, whose own edge is worn pale
float slabLip(float n, float nb, float d, float px) { vec2 h = vec2(hash11(n * 3.7 + 5.), hash11(nb * 3.7 + 5.)); h = sign(h - .5) * max(abs(h - .5) - .33, 0.) * .048; float s = h.y - h.x, near = clamp(1.5 - px * 60., 0., 1.); return s > 0. ? 1. - near * min(1., s * 170.) * .60 * exp(-d / (s * 1.6 + .002)) : 1. + near * min(1., -s * 170.) * .22 * smoothstep(.010, .003, d); }
vec2 slabTilt(float n) { return (hash22(vec2(n, 907.)) - .5) * .018; }
// no brick lies quite like its neighbours; one in sixty stands a few millimetres proud on one side and catches the low sun (film of early autumn, 1012, 1268)
vec2 brickTilt(vec2 r) { vec2 q = fract(r * vec2(37.7, 53.3) + r.yx * 11.9) - .5; return q * (r.y > .983 ? .15 : .022); }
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
    gBrk = l; Brick b; b.r = hash22(id + 1031.); vec2 h = hash22(id + 1007.), g = hash22(id * 1.3 + 77.); vec2 e = sign(g - .5) + step(abs(g - .5), vec2(0.)); float i = floor(h.x * 14.), j = floor(h.y * 4.), ca = PL * .5 + i * PW + j * PL, cb = PW * .5 - i * PW + j * PL; const float s = .70710678, J = .012;
    if (k < 1.) { float H = .5 * PW / k, t = abs(l.y); k = t > H - J ? 1. : (.5 * PW - J) / (H - J); l.y = sign(l.y) * (k == 1. ? t - H + .5 * PW : t * k) / k; }
    mat2 A = mat2(vec2(s, s) * e.x, vec2(-s, s) * e.y * k); b.at = vec2(ca - cb, ca + cb) * s + A * l; b.M = A * transpose(mat2(d, vec2(-d.y, d.x))); b.gap = 9.; return b;
}
Brick running(float u, float v, vec2 d, float seed, float W) { float row = floor(v / W), x = u / PL + .5 * mod(row, 2.) + .06 * (hash11(row * 1.7 + seed) - .5); return single(vec2((fract(x) - .5) * PL, v - (row + .5) * W), d, vec2(floor(x) + seed * 13., row), PW / W); }
// the bands between the slabs of the north plaza, five flat bricks wide: 1 bricks along x, 2 along y; 3 rings of headers round the foot of Mudd's drum (650), 4 round the sundial, a ring of headers outside and inside; 5 as 1 with a course along either edge
Brick band(vec2 p, int k) {
    const float B = 5. * PL; if (k == 2 && p.x < 0. && p.x > -36.3) { const int K[10] = int[10](688, 705, 722, 757, 773, 790, 808, 825, 842, 859); for (int i = 0; i < 10; i++) { float e = p.y - float(K[i]) * PL; if (e > 0. && e < B) { if (e < FW) return running(p.x, e, vec2(1, 0), 5., FW); if (e > B - FW) return running(p.x, e, vec2(1, 0), 6., FW); return running(e - FW, -p.x, vec2(0, 1), 4., FW); } } }      // beside the deck: a course along either edge here too
    if (k == 2) return running(p.y, -p.x, vec2(0, 1), 4., FW); if (k < 2) return running(p.x, p.y, vec2(1, 0), 3., FW);
    if (k == 5) { float e = p.x + (p.x < -31.5 ? 33.866 : 30.3555); if (e < FW) return running(p.y, e, vec2(0, 1), 5., FW); if (e > B - FW) return running(p.y, e, vec2(0, 1), 6., FW); return running(e - FW, p.y, vec2(1, 0), 3., FW); }
    vec2 q = p - (k == 4 ? vec2(-33.35, 153.21) : vec2(42.41, 170.72)); float r = length(q), a = atan(-q.y, -q.x), R = k == 4 ? 2.52 : 6.81, v = R - r, row = k == 3 ? floor(v / PL) : v < PL ? 0. : v > 1.033 - PL ? (1.033 / PL - 1.) : 9.; vec2 n = q / r;
    if (row < 9.) { float m = R - (row + .5) * PL, u = a * m / FW + .37 * row, i = floor(u); return single(vec2(v - (row + .5) * PL, (i + .5 - u) * FW), -n, vec2(i, row + 40.), PW / FW); }
    return running(p.x, p.y, vec2(1, 0), 7., FW);      // between the two rings of headers the bricks lie straight, cut to the curve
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
    vec3 k = mix(vec3(1.), vec3(.90, 1.06, 1.16), w); k = mix(k, vec3(1.24, 1.05, .89), zoneOf(p, vec4(46., 115., -106., 40.))); k = mix(k, vec3(.83, 1.04, 1.27), max(max(zoneOf(p, vec4(-120., 115., 63., 215.)), zoneOf(p, vec4(-120., -32., 57., 215.))), zoneOf(p, vec4(40., 118., 40., 215.))));
    k = mix(k, vec3(1.05, 1.11, 1.17), zoneOf(p, vec4(-120., -46., -106., 60.))); k = mix(k, vec3(1.06, 1.03, 1.05), zoneOf(p, vec4(-120., 66., -265., -142.))); k = mix(k, vec3(.69, .87, 1.11), zoneOf(p, vec4(-120., -66., -166., -138.))); k = mix(k, vec3(.95, .80, .84), low);
    if (up > 0.) {      // joints pinkish from the dust of the bricks, about every third stretch of a hand's length filled with it (film 1776, 570)
        float s = smoothstep(.36, .60, vnoise(p * .37 + 5.) * .35 + vnoise(p * 1.9) * .25 + vnoise(p * 9.7) * .40); alb = mix(alb, mean, .74 * up * (1. - j)); alb = mix(alb, mix(mean * 1.12, vec3(.27, .215, .200), .22 + .78 * s), .88 * up * j);
    } alb *= k;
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
    ivec2 c = ivec2(floor((p - uEdgeR.xy) * uEdgeR.z)); uvec4 e = uvec4(65535u, 16384u, 65535u, 0u); if (all(greaterThanEqual(c, ivec2(0))) && all(lessThan(c, EDGEN))) e = texelFetch(uEdge, c, 0); int zone = int(e.y >> 13u); float gap = 9.;
    if ((e.x & 4095u) != 4095u) {
        vec2 f = p - (vec2(c) + .5) / uEdgeR.z - uEdgeR.xy; float a = float(e.x & 4095u) * .00153548127; vec2 d = vec2(cos(a), sin(a)); float o = dot(f, vec2(-d.y, d.x)) + float(e.y & 4095u) * .001 - 2., low = -.03; uint ph = e.x >> 12u | (e.y >> 12u & 1u) << 4u; int kerb = int(e.w >> 14u); bool two = kerb == 1 && zone < 3 && (abs(p.y + 74.) > 126. || p.x > 70. && abs(p.y + 67.) < 6.); float W = zone > 4 ? FW : PW, B = two ? PL + PW : kerb == 3 ? PL + 2. * PW : kerb == 2 ? PL : float(kerb) * W;
        if ((e.z & 4095u) != 4095u) { float a2 = float(e.z & 4095u) * .00153548127; vec2 d2 = vec2(cos(a2), sin(a2)); float o2 = dot(f, vec2(-d2.y, d2.x)) + float(e.w & 4095u) * .001 - 2.; bool notch = (e.w >> 13u & 1u) == 1u; if (notch) low = -.17; /* bricks at a mitre reach the round of the kerb */ uint ph2 = e.z >> 12u | (e.w >> 12u & 1u) << 4u;
            bool k1 = ph > 29u, k2 = ph2 > 29u, t; float l1 = k1 ? 0. : low, l2 = k2 ? 0. : low, B1 = ph == 30u ? 3. * PW : B, B2 = ph2 == 30u ? 3. * PW : B;      // 31: a band across the walk, 30: three courses along. The border on the kerb runs through and bands end at it; where two bands meet the one running uptown goes through
            if (notch) t = o2 > o; else if (k1 && k2 && abs(dot(d, d2)) < .5) t = min(o, o2) < 0. ? o2 < o : abs(d2.y) > .5 ? o2 < B2 : o >= B1; else t = o <= l1 || o2 > l2 && (k1 == k2 ? o2 < o : k1 && o2 < B2 || o >= B1);
            if (t) { d = d2; o = o2; ph = ph2; } } if (ph == 30u) { kerb = 0; two = false; W = PW; B = 3. * PW; }
        if (ph > 29u) low = 0.;      // only at a kerb the border reaches under the stone; a band that lies free begins at its line
        if (kind > 0) gap = abs(o); else if (o > low) {
            float u = dot(p, d) + (ph > 0u && ph < 30u ? float(ph - 1u) * .0142414 : 0.), s = 3., sh = 0.; o = max(o, 0.); if (two) { sh = ph == 31u && p.x > 70. ? 0. : PW; /* the frames of Kent's covers have the soldiers inside */ o += sh; B += sh; kerb = 3; }      // 3: a course set across between two along the kerb; before Uris Hall, Kent and Butler it touches the kerb; 2: that course alone. On a curve the bricks are counted along it
            if (o < B) { gBorder = true; Brick b; float c = kerb == 2 ? o : o - PW; if (kerb >= 2 && c >= 0. && c < PL) { float k = floor(u / PW); b = single(vec2(c - .5 * PL, (k + .5) * PW - u), vec2(-d.y, d.x), vec2(k, s + 57.), 1.); } else b = running(u, kerb == 3 && c > 0. ? c - PL + PW : o, d, s, W); b.gap = min(min(o - sh, B - o), kerb == 3 ? min(abs(c), abs(c - PL)) : 9.); return b; } gap = o - B;
        } else if (ph > 29u) gap = -o;
    }
    if (kind == 2) {
        const float LS = .217; float row = floor(p.y / PL), x = p.x / LS + hash11(row * 1.7 + 3.), i = floor(x); vec4 e = i + vec4(-1., 0., 1., 2.); e.x += .14 * (hash12(vec2(e.x, row)) - .5); e.y += .14 * (hash12(vec2(e.y, row)) - .5); e.z += .14 * (hash12(vec2(e.z, row)) - .5); e.w += .14 * (hash12(vec2(e.w, row)) - .5);      // where the joints of this row fall
        if (x < e.y) { e.z = e.y; e.y = e.x; i -= 1.; } else if (x > e.z) { e.y = e.z; e.z = e.w; i += 1.; } float h = .5 * LS * (e.z - e.y), a = LS * (x - .5 * (e.y + e.z)), t = h - abs(a); a = sign(a) * (t < .012 ? .5 * PL - t : abs(a) * (.5 * PL - .012) / (h - .012));
        Brick b = single(vec2(a, p.y - (row + .5) * PL), vec2(1, 0), vec2(i, row), PW / PL); b.gap = gap; return b;
    }
    if (kind == 1) { vec2 c = floor(p / PL), l = (fract(p / PL) - .5) * PL; Brick b;
        if (mod(c.x + c.y, 2.) < .5) { float r = floor(l.y / FW); b = single(vec2(l.x, l.y - (r + .5) * FW), vec2(1, 0), c * vec2(1., 2.) + vec2(0., r), PW / FW); } else { float r = floor(-l.x / FW); b = single(vec2(l.y, -l.x - (r + .5) * FW), vec2(0, 1), c * vec2(1., 2.) + vec2(700., r), PW / FW); }
        b.gap = gap; return b;
    }
    if (zone == 5 && kind == 0) {
        const float R2 = .70710678; vec2 q = vec2(p.y, -p.x); vec3 h = herring(q, FW); float a = (q.x + q.y) * R2 - h.y * PL - h.x * FW, c = (q.y - q.x) * R2 - h.y * PL + h.x * FW; Brick b;
        if (h.z > .5) b = single(vec2(c - .5 * PL, PL + .5 * FW - a), vec2(-R2, -R2), vec2(h.x, h.y + 5000.), PW / FW); else b = single(vec2(a - .5 * PL, c - .5 * FW), vec2(-R2, R2), h.xy, PW / FW); b.gap = gap; return b;
    }
    if (zone > 2) { float W = zone > 4 ? FW : PW; Brick b; if (zone < 5 && p.y < -184. && p.x > 70.) gBorder = true; /* the eight narrow courses along the court before John Jay */ if (zone == 3 || zone == 6) b = running(p.x, p.y, vec2(1, 0), 3., W); else b = running(p.y, -p.x, vec2(0, 1), 4., W); b.gap = gap; return b; }
    bool ns = zone == 2; mat2 M = ns ? mat2(0., -1., 1., 0.) : mat2(1., 0., 0., 1.); vec2 q = M * p; vec3 id = herring(q, PW); vec2 k = id.xy + vec2(0., id.z * 5000. + (ns ? 911. : 0.)); Brick b; b.r = hash22(k + 1031.); b.at = q + floor(hash22(k + 1007.) * vec2(14., 4.)) * vec2(PW, PL) * 1.41421356; b.M = M; b.gap = gap; return b;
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
