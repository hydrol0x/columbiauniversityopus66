// The floor of Low Plaza, laid out in tools/campus_layout.py: ten squares, each of two brick frames set in slabs of old concrete, cut round the two fountains. The outer frames and the walks
// to the side stairs are herringbone between two courses of stretchers; the inner frames are nine courses that follow the edge, mitred at the corners, between two rows of bricks on end.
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
// The brick at p: the scan of the herringbone walk is cut up and one of its bricks taken for each brick here. Returns the place on the sheet in metres and turns the frame T, B to it; r: two numbers of the brick's own.
vec2 plazaBrick(vec2 p, inout vec3 T, inout vec3 B, out vec2 r) {
    Cell k = plazaCell(p); vec2 C = k.C; float s = k.s, e = k.e, W = PC, row = -1., rc, seed = k.c.x * 7. + k.c.y * 3.; bool end = false;      // e becomes the metres across the course
    if (e > -.02 && e < P1 + .02) { float e0 = e < .5 * P1 ? 0. : P1 - 2. * PC; e -= e0; if (e < 2. * PC && e > -.03) { row = clamp(floor(e / PC), 0., 1.); e -= row * PC; rc = PR + e0 + (row + .5) * PC; row += e0 * 9.; } if (k.arc > 0.) s *= rc; }
    else if (e > 0.) { e -= P2; if (e < .10) { end = true; W = .10; row = 20.; rc = .05; } else if (e > .73) { end = true; W = .10; e -= .73; row = 21.; rc = .78; } else { W = .07; row = floor((e - .10) / W); e -= .10 + row * W; rc = .135 + row * W; } if (k.arc > 0.) s *= PR + P2 + rc; }
    else {                                                  // the bricks round the back of the fountain and the walk from there to the stair
        float x = p.x + .5, g = x < 0. ? -1. : 1., X = abs(x), h = p.y < PFY ? -1. : 1.; vec2 v = vec2(x - g * PFX, p.y - PFY); float R = length(v), a = abs(v.y); bool walk = v.x * g > 0.;
        float i1 = R - PR, i2 = walk ? a - .72 : 9., o1 = 4.89 - R, o2 = walk ? 2. - a : -9., e1 = X - 23.95, e2 = X < 31.5 ? 30.7 - X : X - 32.3; e = min(min(min(i1, i2), max(o1, o2)), min(e1, e2));
        if (e < 2. * PC) {
            C = e == i1 ? v / R : e == i2 ? vec2(0., h) : e == o1 ? -v / R : e == o2 ? vec2(0., -h) : vec2(e == e1 || X > 31.5 ? g : -g, 0.); s = e == i1 ? around(v, g) * (PR + PC) : e == o1 ? -around(v, g) * (4.89 - PC) : dot(p, vec2(-C.y, C.x));
            row = clamp(floor(e / PC), 0., 1.); e -= row * PC; row += 30.;
        }
    }
    if (row < 0.) { T = vec3(0., 1., 0.); B = vec3(-1., 0., 0.); vec2 q = vec2(p.y, -p.x); return q + twin(q, false, r); }
    float L = end ? .0665 : .2125, u = s / L + (end ? 0. : .5 * mod(row, 2.) + .16 * (hash11(row * 3.1 + seed) - .5)), n = floor(u); u = (u - n) * L; vec2 id = vec2(n + seed * 91., row), h = hash22(id + 907.), A = vec2(-C.y, C.x), Ua, Ub, t; r = hash22(id + 1031.);
    if (end) { Ua = C; Ub = A; t = vec2(e < .05 ? e : e + .1125, u * .94); } else { Ua = A; Ub = -C; t = vec2(u, (W - e) * .0625 / W); }
    h = floor(h * vec2(17., 5.)); t += vec2(h.x * .0625 + h.y * .2125, h.y * .2125 - h.x * .0625); T = vec3((Ua - Ub) * .70710678, 0.); B = vec3((Ua + Ub) * .70710678, 0.); return vec2(t.x - t.y, t.x + t.y) * .70710678;
}
// one joint every L metres along s: distance to the nearest, number of the slab
float cuts(float s, float L, out float n) { float t = s / L; n = floor(t); t -= n; return min(t, 1. - t) * L; }
// The slabs: tan concrete with its fine gravel laid bare by eighty years of feet. Multiplies the albedo, w the roughness.
vec4 plazaSlab(vec2 p, float px) {
    vec4 a = vec4(1.); Cell k = plazaCell(p); float x = p.x + .5, X = abs(x), jd = 9., ed = 9., n = 0., j2; vec2 id = k.c * vec2(3., 17.) + 5.; bool grey = false; float wob = .012 * (vnoise(p * 2.7) - .5);
    if (k.e > 0.) {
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
    } else if (p.y < -80.7) {                               // along the top of the steps: a narrow course, then blocks of a greyer mix
        float r = step(p.y, -81.15) + step(p.y, -81.80); jd = min(cuts(x + r * .7 + .4 * hash11(floor(x / 6.) + r), r > .5 && r < 1.5 ? 1.52 : 2.05, n), min(abs(p.y + 81.15), abs(p.y + 81.80))); id += 120. + r * 7.; grey = r > .5 && r < 1.5; ed = r < .5 ? -80.7 - p.y : 9.;
    } else if (X < 22.2) {
        if (abs(p.y + 71.3) < .70) { float h = hash12(id + 9.); ed = abs(k.q.x) < 3.88 ? .70 - abs(p.y + 71.3) : 9.; jd = min(abs(abs(k.q.x) - 3.88), abs(k.q.x - .3 * (h - .5))); if (h > .6) jd = min(jd, abs(abs(k.q.x) - 1.95)); n = floor(k.q.x * (h > .6 ? .5 : .25) + .5) + step(3.88, abs(k.q.x)) * 9.; id += 140.; }
        else { float m = floor(x / 9.16); jd = cuts(p.y + .9 * (hash11(m) - .5), 2.17, n); ed = -k.e; n += step(-71.3, p.y) * 7.; id = vec2(m, 160.); }
    } else {                                                // outside the squares: the strips by the lawns and the walks between them
        float ay = abs(p.y - PFY), g = x < 0. ? 0. : 31.;
        if (X < 23.95) { jd = cuts(p.y + 76.5, 2.05, n); id = vec2(g, 180.); } else if (p.y > -62.) { jd = cuts(X, 1.5, n); id = vec2(g, 200.); } else if (X > 30.6 && X < 32.4) { jd = min(cuts(p.y, 1.5, n), ay < 1.0 ? abs(ay - .72) : 9.); id = vec2(g, 220.); }
        else if (ay < .73) { jd = cuts(X, 1.52, n); id = vec2(g, 240.); } else { jd = cuts(p.y, 1.6, n); if (X > 40.) jd = min(jd, abs(X - 40.5)); id = vec2(g, 260. + step(40.5, X)); }
    }
    id += n * vec2(1.7, 5.3); jd = abs(jd + wob); vec2 h = hash22(id + 11.), g = hash22(id * 1.3 + 47.); float m1 = vnoise(p * .73 + 5.), m2 = vnoise(p * 2.9 + 11.), m3 = mix(.5, vnoise(p * 13.), clamp(1.5 - px * 14., 0., 1.));
    a.rgb *= mix(.92, 1.07, h.x) * mix(vec3(1.02, 1., .96), vec3(.975, 1., 1.045), h.y); if (g.x > .92) a.rgb *= vec3(1.20, 1.22, 1.30); else if (g.x < .07) a.rgb *= vec3(.86, .88, .93); if (grey) a.rgb *= mix(vec3(.80, .83, .94), vec3(.98, 1.02, 1.10), g.y);
    a.rgb *= 1.06 - .13 * smoothstep(.35, .80, m1 * .6 + m2 * .4) - .07 * smoothstep(.45, .75, m3); a.rgb *= 1. - .14 * smoothstep(.56, .80, vnoise(p * vec2(.41, .57) + 31.)) * (.6 + .8 * m2);      // slow clouds, a few darker stains
    if (g.y < .20) { float b = clamp((.085 + .05 * h.x - abs(jd - .085 - .05 * h.x)) / px + .5, 0., 1.); a.rgb *= mix(vec3(1.), vec3(1.26, 1.27, 1.33), b * smoothstep(.25, .45, m2)); }      // a strip renewed along the joint
    if (h.x * h.y > .52) { float c = dot(p, normalize(g - .5 + .01)) + .16 * (vnoise(p * 1.9 + 7.) - .5) + .035 * (vnoise(p * 11.) - .5); c = (fract(c / 3.1 + g.x) - .5) * 3.1; a.rgb *= 1. - .50 * line(c, .0045, px) * smoothstep(.35, .5, vnoise(p * .9 + 2.)); }
    a.rgb *= 1. - .11 * exp(-jd * 22.) - .17 * exp(-max(ed, 0.) * 16.) * (.5 + m2); a.rgb *= 1. - .66 * max(line(jd * 2., .021, px) * .8, line(ed, .016, px));      // dirt drawn to the joints and to the bricks
    a.rgb *= 1. - .30 * spots(p, .9, .008, .022, .32, px) - .16 * spots(p + 5.1, 1.9, .04, .15, .30, px); float gr = clamp(1.4 - px * 330., 0., 1.); if (gr > 0.) { vec2 q = p * 118.; a.rgb *= 1. + gr * .36 * (vnoise(q) - .5) + gr * .26 * (vnoise(q * 2.3 + 9.) - .5); }
    return a;
}
