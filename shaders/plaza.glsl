// The floor of Low Plaza, laid out in tools/campus_layout.py: ten squares, each of two brick frames set in slabs of old concrete, cut round the two fountains. The outer frames and the walks
// to the side stairs are herringbone between two courses of stretchers; the inner frames are nine courses that follow the edge, mitred at the corners, between two rows of bricks on end.
// The whole floor was taken up and laid again between March and September 2026, to the old plan: near-white slabs in place of the tan concrete, new red bricks, and a small square stone at every
// corner where brick and slab meet, so that no brick is cut to a point (the owner's photographs of 25 September, 3 and 23 November and 10 December 2026; widths of the courses from the last).
// Everything is found from the place on the ground. x is counted from the axis (-.5).
const float P1 = 1.16, P2 = 1.95, P3 = 2.78, PR = 3.73, PFX = 23.05, PFY = -71., PC = .0706;      // edges of the bands from the outside in, radius of the fountains' ring, the fountains, width of a course
struct Cell { vec2 c, q, C; float e, s, arc; };      // square, place in it, direction inwards from the nearest edge, metres in from that edge, metres along it (angle on an arc) in the direction of C turned left, radius on an arc
float around(vec2 v, float o) { return atan(v.y * o, v.x * o); }      // angle seen from a fountain, 0 towards o (1 east, -1 west)
Cell plazaCell(vec2 p) {
    Cell k; float x = p.x + .5, i = clamp(floor(x / 9.16 + .5), -2., 2.); k.c = vec2(i, step(-71.3, p.y)); k.q = vec2(x - i * 9.16, p.y + 76.35 - 10.1 * k.c.y); vec2 d = vec2(3.88, 4.35) - abs(k.q); k.arc = 0.;
    k.C = d.x < d.y ? vec2(k.q.x < 0. ? 1. : -1., 0.) : vec2(0., k.q.y < 0. ? 1. : -1.); k.e = min(d.x, d.y); k.s = dot(k.q, vec2(-k.C.y, k.C.x));
    if (abs(i) > 1.5) { vec2 v = vec2(x - sign(i) * PFX, p.y - PFY); float r = length(v); if (r - PR < k.e) { k.e = r - PR; k.C = v / r; k.s = around(v, -sign(i)); k.arc = r; } }
    return k;
}
float open(float a, float b, float r) { return min(a, b) + .0004 + .0026 * r; }      // joints worn wide and washed out: drawn as a dark line round every brick
// a brick of the course that holds the point e metres in from an edge (C points inwards) and s metres along it; W: width of the course; on end: bricks set across, .10 deep, only their heads and tails left
Brick course(float s, float e, vec2 C, float seed, float W) { float row = floor(e / W), u = s / PL + .5 * mod(row, 2.) + .16 * (hash11(row * 3.1 + seed) - .5); Brick b = single(vec2((fract(u) - .5) * PL, (row + .5) * W - e), vec2(-C.y, C.x), vec2(floor(u) + seed * 91., row), PW / W); b.gap = open(min(fract(u), 1. - fract(u)) * PL, min(fract(e / W), 1. - fract(e / W)) * W, b.r.x); return b; }
Brick onEnd(float s, float e, vec2 C, float seed) { const float W = .0670; float u = s / W; Brick b = single(vec2(e < .0675 ? e - .5 * PL : .5 * PL - .135 + e, (fract(u) - .5) * W), C, vec2(floor(u) + seed * 91., 700.), PW / W); b.gap = open(min(fract(u), 1. - fract(u)) * W, min(e, .135 - e), b.r.x); return b; }
// The brick at p, fetched and turned as in paving.glsl.
Brick plazaBrick(vec2 p) {
    Cell k = plazaCell(p); vec2 C = k.C; float s = k.s, e = k.e, B = 2. * PC, gap = 9., seed = k.c.x * 7. + k.c.y * 3. + 40.;
    if (e > P1 + .1) {                                      // inner frame: nine courses between two rows on end
        e -= P2; bool far = e > .695, on = e < .135 || far; if (k.arc > 0.) s *= PR + P2 + (far ? .76 : on ? .07 : .166 + .0622 * floor((e - .135) / .0622));
        if (on) return onEnd(s, clamp(far ? e - .695 : e, 0., .135), C, seed + (far ? .5 : 0.)); Brick b = course(s, e - .135, C, seed, .0622); b.gap = min(b.gap, min(e - .135, .695 - e)); return b;
    }
    if (e > -.02) {                                         // outer frame: two courses along both edges
        float o = P1 - e; bool in0 = o < e; e = max(min(e, o), 0.); if (e < B) { float m = PC * (floor(e / PC) + .5); if (k.arc > 0.) s *= PR + (in0 ? P1 - m : m); Brick b = course(in0 ? -s : s, e, in0 ? -C : C, seed + (in0 ? 2. : 0.), PC); b.gap = min(b.gap, min(e, B - e)); return b; } gap = e - B;
    } else {                                                // the bricks round the back of the fountain and beside the walk from there to the stair
        float x = p.x + .5, g = x < 0. ? -1. : 1., X = abs(x), h = p.y < PFY ? -1. : 1.; vec2 v = vec2(x - g * PFX, p.y - PFY); float R = length(v), a = abs(v.y); bool walk = v.x * g > 0.;
        float i1 = R - PR, i2 = walk ? a - .72 : 9., o1 = 4.89 - R, o2 = walk ? 2. - a : -9., e1 = X - 23.5, e2 = X < 31.5 ? 30.7 - X : X - 32.3; e = max(min(min(min(i1, i2), max(o1, o2)), min(e1, e2)), 0.);
        if (e < B) {
            C = e == i1 ? v / R : e == i2 ? vec2(0., h) : e == o1 ? -v / R : e == o2 ? vec2(0., -h) : vec2(e == e1 || X > 31.5 ? g : -g, 0.); s = e == i1 ? around(v, g) * (PR + PC) : e == o1 ? -around(v, g) * (4.89 - PC) : dot(p, vec2(-C.y, C.x));
            Brick b = course(s, e, C, 90. + g, PC); b.gap = min(b.gap, min(e, B - e)); return b;
        }
        gap = e - B;
    }
    const mat2 M = mat2(0., -1., 1., 0.); vec2 q = M * p; vec3 id = herring(q, PW); vec2 n = id.xy + vec2(0., id.z * 5000. + 911.); Brick b; b.r = hash22(n + 1031.); b.at = q + floor(hash22(n + 1007.) * vec2(14., 4.)) * vec2(PW, PL) * 1.41421356; b.M = M;
    float a = (q.x + q.y) * .70710678 - id.y * PL, c = (q.y - q.x) * .70710678 - id.y * PL; vec2 l = id.z < .5 ? vec2(a - id.x * PW, c + id.x * PW) : vec2(c + id.x * PW, a - PL - id.x * PW); b.gap = min(gap, open(min(l.x, PL - l.x), min(l.y, PW - l.y), b.r.x)); return b;      // herringbone, rows along y in every square
}
// The small square stones, 12 cm wide, that stand in the brick at the corners of every band. The result is the distance in from the edge of the nearest one, below 0 outside.
float keySquare(vec2 p, vec2 c, vec2 to) { vec2 d = abs(p - c - .06 * to); return .06 - max(d.x, d.y); }
float cornerStone(vec2 p) {
    Cell k = plazaCell(p); float x = p.x + .5, m = -9.; bool cut = abs(k.c.x) > 1.5; vec2 H = vec2(3.88, 4.35), q = k.q;
    if (k.e > -.02) {
        if (cut) q = vec2(k.q.x * sign(k.c.x), k.c.y < .5 ? k.q.y : -k.q.y); vec2 F = vec2(PFX - 18.32, k.c.y < .5 ? 5.35 : 4.75);      // turned so that the fountain lies to the upper right
        for (int i = 0; i < 4; i++) {
            float P = i == 0 ? 0. : i == 1 ? P1 : i == 2 ? P2 : P3, o = i == 1 || i == 3 ? 1. : -1.; vec2 h = H - P, g = vec2(q.x < 0. ? -1. : 1., q.y < 0. ? -1. : 1.);
            if (cut && g.x > 0. && g.y > 0.) { float R = PR + P; vec2 a = F - h, b = sqrt(max(vec2(0.), R * R - a.yx * a.yx)); m = max(m, max(keySquare(q, vec2(F.x - b.x, h.y), vec2(o)), keySquare(q, vec2(h.x, F.y - b.y), vec2(o)))); }
            else m = max(m, keySquare(q, h * g, o * g));
        }
        return m;
    }
    vec2 v = vec2(abs(x) - PFX, abs(p.y - PFY));      // round the back of the fountain
    m = max(keySquare(v, vec2(.45, 3.703), vec2(1.)), keySquare(v, vec2(.45, 4.869), vec2(1., -1.))); m = max(m, max(keySquare(v, vec2(3.660, .72), vec2(1.)), keySquare(v, vec2(4.462, 2.), vec2(1., -1.))));
    m = max(m, max(keySquare(v, vec2(30.7 - PFX, .72), vec2(-1., 1.)), keySquare(v, vec2(30.7 - PFX, 2.), vec2(-1.)))); return max(m, max(keySquare(v, vec2(32.3 - PFX, .72), vec2(1.)), keySquare(v, vec2(32.3 - PFX, 2.), vec2(1., -1.))));
}
vec4 gFresh = vec4(0.);      // colour of the new stone and 1 where it lies
// one joint every L metres along s: distance to the nearest, number of the slab
float cuts(float s, float L, out float n) { float t = s / L; n = floor(t); t -= n; return min(t, 1. - t) * L; }
// The slabs: tan concrete with its fine gravel laid bare by eighty years of feet. Multiplies the albedo, w the roughness.
vec4 plazaSlab(vec2 p, float px) {
    vec4 a = vec4(1.); Cell k = plazaCell(p); float x = p.x + .5, X = abs(x), jd = 9., ed = 9., n = 0., j2; vec2 id = k.c * vec2(3., 17.) + 5.; bool grey = false, flag = false; float wob = .005 * (vnoise(p * 2.7) - .5); Slab sl;
    if (slabHere(p, sl)) { jd = sl.d; n = sl.n; id = vec2(31., 400.); gTilt = slabTilt(sl.n); a.rgb *= slabLip(sl.n, sl.nb, sl.d, px); }      // laid by tools/paving.py
    else if (k.e > 0.) {
        vec2 h = hash22(id + 3.); bool cut = abs(k.c.x) > 1.5; float in0 = k.c.y < .5 ? 1. : -1., sx = sign(k.c.x);      // in0: towards the walk between the two rows
        if (k.e > P3 - .1) {                                // the field in the middle
            ed = k.e - P3; id += 40.;
            if (cut) { vec2 q = vec2(k.q.x * -sx, k.q.y * in0); float d1 = abs(q.x) + step(.2, q.y) * 9., d2 = abs(q.y - .2) + step(q.x, 0.) * 9., d3 = abs(dot(q - vec2(0., .2), vec2(.94, .34))) + step(q.y, .2) * 9. + 9. * step(.02, q.x); jd = min(d1, min(d2, d3)); n = q.y > .2 ? 2. : step(0., q.x); }
            else if (h.x < .35) { jd = abs(k.q.y - (h.y - .5)); n = step(h.y - .5, k.q.y); }
        } else {
            ed = min(k.e - P1, P2 - k.e); bool sideY = abs(k.q.y) > 2.40;
            if (cut && k.arc > 0.) { jd = cuts(k.s * 5.28 + 9.3, 1.93, n); id += 60.; }
            else if (sideY) { float j0 = .5 * (h.x - .5); jd = abs(k.q.x - j0); n = step(j0, k.q.x) + (k.q.y > 0. ? 2. : 0.); id += 80.; if (cut && k.q.y * in0 > 0.) { float jx = -sx * .32; jd = min(jd, abs(k.q.x - jx)); } }
            else { float j0 = .7 * (h.y - .5); jd = min(abs(k.q.y - j0), abs(abs(k.q.y) - 2.40)); n = step(j0, k.q.y) + (k.q.x > 0. ? 2. : 0.); id += 100.; if (cut && k.q.x * sx > 0.) jd = min(jd, abs(p.y + 71. - in0 * -5.15)); }
        }
    } else if (p.y < -82.) {                                // great flags of pinkish granite above the steps, one deep, pale mortar between them
        float t = x / 3.02, m = floor(t + .5); m += .26 * (hash11(m + 17.) - .5); jd = abs(t - m) * 3.02; n = floor(m + .5) - step(t, m); ed = -82. - p.y; id = vec2(3., 300.); flag = true;
    } else if (p.y < -80.7) {                               // along the top of the steps: a narrow course, then blocks of a greyer mix
        float r = step(p.y, -81.15) + step(p.y, -81.80); jd = min(cuts(x + r * .7 + .4 * hash11(floor(x / 6.) + r), r > .5 && r < 1.5 ? 1.52 : 2.05, n), min(abs(p.y + 81.15), abs(p.y + 81.80))); id += 120. + r * 7.; grey = r > .5 && r < 1.5; ed = r < .5 ? -80.7 - p.y : 9.;
    } else if (X < 22.2) {
        if (abs(p.y + 71.3) < .70) { float h = hash12(id + 9.); ed = abs(k.q.x) < 3.88 ? .70 - abs(p.y + 71.3) : 9.; jd = min(abs(abs(k.q.x) - 3.88), abs(k.q.x - .3 * (h - .5))); if (h > .6) jd = min(jd, abs(abs(k.q.x) - 1.95)); n = floor(k.q.x * (h > .6 ? .5 : .25) + .5) + step(3.88, abs(k.q.x)) * 9.; id += 140.; }
        else { float m = floor(x / 9.16); jd = cuts(p.y + .9 * (hash11(m) - .5), 2.17, n); ed = -k.e; n += step(-71.3, p.y) * 7.; id = vec2(m, 160.); }
    } else {                                                // outside the squares: the strips by the lawns and the walks between them
        float ay = abs(p.y - PFY), g = x < 0. ? 0. : 31.;
        if (X < 23.5) { jd = cuts(p.y + 76.5, 2.05, n); id = vec2(g, 180.); } else if (p.y > -62.) { jd = cuts(X, 1.5, n); id = vec2(g, 200.); } else if (X > 30.6 && X < 32.4) { jd = min(cuts(p.y, 1.5, n), ay < 1.0 ? abs(ay - .72) : 9.); id = vec2(g, 220.); }
        else if (ay < .73) { jd = cuts(X, 1.52, n); id = vec2(g, 240.); } else { jd = cuts(p.y, 1.6, n); if (X > 40.) jd = min(jd, abs(X - 40.5)); id = vec2(g, 260. + step(40.5, X)); }
    }
    id += n * vec2(1.7, 5.3); jd = abs(jd + wob); gJoint = jd; vec2 h = hash22(id + 11.), g = hash22(id * 1.3 + 47.); float m1 = vnoise(p * .73 + 5.), m2 = vnoise(p * 2.9 + 11.), m3 = mix(.5, vnoise(p * 13.), clamp(1.5 - px * 14., 0., 1.));
    a.rgb *= mix(.84, 1.10, h.x) * mix(vec3(1.05, 1., .89), vec3(.985, 1., 1.03), h.y); if (g.x > .93) a.rgb *= vec3(1.22, 1.25, 1.30); else if (g.x < .07) a.rgb *= vec3(.90, .91, .93); if (grey) a.rgb *= mix(vec3(.80, .83, .94), vec3(.98, 1.02, 1.10), g.y);
    a.rgb *= 1.06 - .13 * smoothstep(.35, .80, m1 * .6 + m2 * .4) - .07 * smoothstep(.45, .75, m3); a.rgb *= 1. - .14 * smoothstep(.56, .80, vnoise(p * vec2(.41, .57) + 31.)) * (.6 + .8 * m2);      // slow clouds, a few darker stains
    if (!flag && !grey && X < 51. && p.y > -82. && p.y < -38.) {      // the floor of 2026: saw cuts filled with grey mortar, a thin shadow where the slab meets the brick
        vec3 c = freshStone(p, id, px); c *= 1. - .05 * exp(-jd * 26.) - .06 * exp(-max(ed, 0.) * 22.) * (.5 + m2); c = mix(c, vec3(.300, .292, .270) * (.85 + .3 * m2), .82 * line(jd * 2., .016, px)); c *= 1. - .35 * line(ed, .005, px); gFresh = vec4(c, 1.); return vec4(1., 1., 1., .97);
    }
    if (h.x * h.y > .74) { float c = dot(p, normalize(g - .5 + .01)) + .16 * (vnoise(p * 1.9 + 7.) - .5) + .035 * (vnoise(p * 11.) - .5); c = (fract(c / 3.1 + g.x) - .5) * 3.1; a.rgb *= 1. - .50 * line(c, .0045, px) * smoothstep(.35, .5, vnoise(p * .9 + 2.)); }
    if (flag) { a.rgb = mix(a.rgb * mix(vec3(1.26, 1.03, 1.06), vec3(1.16, 1.05, 1.06), smoothstep(.3, .7, vnoise(p * .8 + 40.))) * (1. - .12 * exp(-jd * 30.)), vec3(1.42, 1.46, 1.62), .9 * line(jd * 2., .027, px)); jd = 9.; }
    a.rgb *= 1. - .11 * exp(-jd * 22.) - .17 * exp(-max(ed, 0.) * 16.) * (.5 + m2); a.rgb *= 1. - .66 * max(line(jd * 2., .021, px) * .8, line(ed, .016, px));      // dirt drawn to the joints and to the bricks
    a.rgb *= 1. - .30 * spots(p, .9, .008, .022, .32, px) - .16 * spots(p + 5.1, 1.9, .04, .15, .30, px); float gr = clamp(1.4 - px * 330., 0., 1.); if (gr > 0.) { vec2 q = p * 118.; a.rgb *= 1. + gr * .24 * (vnoise(q) - .5) + gr * .18 * (vnoise(q * 2.3 + 9.) - .5); }
    return a;
}
