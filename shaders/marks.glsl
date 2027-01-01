// What lies on and in the streets: paint, repairs, covers, drains. Nothing of it is a picture: src/area_markings.cpp writes the list of marks into one table and every
// pixel of asphalt works out from it how much of itself each mark covers (a box as wide as the pixel is laid over bars, dashes and strokes), so paint is sharp under the
// feet and fades to its mean grey far off. Table: a grid of squares of 2 m, up to eight numbers of 16 bits in each, in the order in which the marks were laid; then four
// texels to a mark; then the wear of the bars and the strokes of letters and arrows.
uniform highp usampler2D uMarks; uniform vec4 uMarksR;      // south-west corner, squares across and up
float gCrack = 0.;      // cracks and seams of the asphalt under the paint (wear())
vec4 markTexel(int n) { int w = int(uMarksR.z); return uintBitsToFloat(texelFetch(uMarks, ivec2(n % w, int(uMarksR.w) + n / w), 0)); }
// part of a pixel w wide at x that lies within h of 0; the same for bars of half width h that follow each other every p
float seg(float x, float h, float w) { return clamp((min(x + w * .5, h) - max(x - w * .5, -h)) / w, 0., 1.); }
float bars(float x, float p, float h, float w) { float a = x - w * .5, b = x + w * .5, i = floor(a / p + .5), j = floor(b / p + .5); return ((j - i) * 2. * h + clamp(b - j * p, -h, h) - clamp(a - i * p, -h, h)) / w; }
// What is left of paint that has lost the part w: it goes in flakes with sharp edges, first from the tops of the stones (g: height of the asphalt's grain), last from the
// pits and, where e is 1, along the rim of a bar, where it was laid thickest
float paintLeft(vec2 p, float w, float g, float e, float px) {
    p += .018 * vec2(vnoise(p * 21.), vnoise(p * 21. + 40.)); float n = vnoise(p * 4.7 + 13.) * .26 + vnoise(p * 14.3 + 5.) * .30 + vnoise(p * 37. + 31.) * .25 + mix(.5, vnoise(p * 103. + 3.), clamp(1.5 - px * 100., 0., 1.)) * .19, near = clamp(1.5 - px * 9., 0., 1.), s = max(.07, px * 7.);
    n = smoothstep(.24, .76, n + (.5 - g) * .34 * clamp(1.5 - px * 150., 0., 1.) + .16 * e * smoothstep(.45, .8, w)); float k = clamp((n - w * (1. + s)) / s + 1., 0., 1.) * smoothstep(0., .04, 1. - w);
    k = max(k, .22 * smoothstep(.52, .30, g) * step(.02, 1. - w)); return mix(1. - w, k, near);
}
// what stands H metres higher than its surroundings turns its slopes; from some metres on there is nothing of it
void raise(float H, vec2 ex, vec2 ey, inout vec3 N) { vec2 dh = vec2(dFdx(H), dFdy(H)); float det = ex.x * ey.y - ex.y * ey.x, k = max(length(ex), length(ey)); if (k < .006 && abs(det) > 1e-12) { vec2 s = vec2(dh.x * ey.y - dh.y * ex.y, dh.y * ex.x - dh.x * ey.x) / det; s *= min(1., .7 / (length(s) + 1e-5)) * smoothstep(.006, .002, k); N = normalize(N - vec3(s, 0.)); } }
// Tread plate of a cellar door (MeshBuilder: M_SASH with ex[1] 112, uv in metres from the middle of the leaf): lozenges in pairs, set crosswise, worn bright where people walk, rust between them and from the edges
void treadPlate(vec2 q, vec2 p, vec2 ex, vec2 ey, float seed, float px, inout vec3 alb, inout float rough, inout vec3 N, inout float ao) {
    vec2 u = vec2(q.x + q.y, q.x - q.y) * .7071 / .030, c = floor(u), f = fract(u) - .5; if (mod(c.x + c.y, 2.) > .5) f = f.yx; float near = clamp(1.6 - px * 150., 0., 1.), l = length(f / vec2(.46, .155)), h = smoothstep(1.12, .62, l);
    float worn = smoothstep(.62, .25, length(q * vec2(1.3, 1.)) + .25 * (vnoise(p * 3.1) - .5)), r = smoothstep(.44, .78, vnoise(p * 2.3 + seed) * .45 + vnoise(p * 9.) * .3 + vnoise(p * 41.) * .25 + .20 * smoothstep(.10, .0, .62 - abs(q.y)) - .12 * worn);
    vec3 base = alb; h = mix(.30, h, near); alb = base * mix(.62, mix(1.12, 1.75, worn), h) * (.88 + .24 * vnoise(p * 67.)); alb = mix(alb, mix(vec3(.050, .026, .014), vec3(.135, .066, .030), vnoise(p * 29. + 3.)) * (.75 + .5 * h), r * (1. - .55 * h * worn) * .85);
    alb = mix(alb, vec3(.115, .105, .090) * (.6 + .6 * vnoise(p * 130.)), .45 * (1. - h) * near * smoothstep(.40, .70, vnoise(p * 5.3 + 7.)));      // dust and sand between the lozenges
    rough = mix(mix(.78, .40, h * (.4 + .6 * worn)), .92, r * .8); ao *= 1. - .22 * (1. - h) * near * smoothstep(1.7, 1., l); raise(h * .0016 * near, ex, ey, N);
}
#ifndef INST
// strokes of a sign: a straight one with square ends, a round one, an oval ring, a triangle
float signStrokes(vec2 q, vec2 qx, vec2 qy, int first, int n) {
    float m = 0.;
    for (int k = 0; k < n; k++) {
        vec4 A = markTexel(first + k * 2), B = markTexel(first + k * 2 + 1); float c; int t = int(B.y + .5);
        if (t < 2) {
            vec2 e = A.zw - A.xy; float L = length(e); e /= max(L, 1e-4); vec2 nn = vec2(-e.y, e.x), d = q - A.xy; float s = dot(d, e), x = dot(d, nn), fn = length(vec2(dot(qx, nn), dot(qy, nn))) * .8 + 1e-4, fe = length(vec2(dot(qx, e), dot(qy, e))) * .8 + 1e-4;
            if (t == 0) c = seg(x, B.x, fn) * seg(s - L * .5, L * .5, fe); else { float o = max(max(-s, s - L), 0.), r = length(vec2(x, o)); c = seg(r, B.x, mix(fn, fe, o / max(r, 1e-4))); }
        } else if (t == 2) { vec2 d = q - A.xy; float r = length(d / A.zw), f = length(d / (A.zw * A.zw)) / max(r, 1e-3); vec2 g = normalize(d / (A.zw * A.zw) + 1e-5); c = seg((r - 1.) / max(f, 1e-3), B.x, length(vec2(dot(qx, g), dot(qy, g))) * .8 + 1e-4); }
        else { vec2 v[3]; v[0] = A.xy; v[1] = A.zw; v[2] = B.xz; c = 1.; for (int i = 0; i < 3; i++) { vec2 a = v[i], e = normalize(v[i == 2 ? 0 : i + 1] - a), nn = vec2(-e.y, e.x); c = min(c, clamp(dot(q - a, nn) / (length(vec2(dot(qx, nn), dot(qy, nn))) * .8 + 1e-4) + .5, 0., 1.)); } }
        m = max(m, c);
    }
    return m;
}
float gIron = 0.;      // share of iron here: no grain of the asphalt, no sand (silt.glsl)
// Cast iron in a road: black-brown in the pits, where dirt packs, grey and smooth on what tyres and soles touch (h), rust in clouds
void castIron(vec2 p, float h, float near, float dirt, float in_, inout vec3 alb, inout float rough, inout float ao) {
    float n = vnoise(p * 47.) * .6 + vnoise(p * 190.) * .4 * near + .2 * (1. - near), r = smoothstep(.45, .85, vnoise(p * 7. + 2.) * .6 + vnoise(p * 29.) * .4); vec3 c = mix(vec3(.026, .022, .018), vec3(.062, .060, .057), h * (.72 + .5 * n)) * (.80 + .4 * dirt); c = mix(c, c * vec3(1.55, 1.03, .68), r * (1. - .55 * h));
    alb = mix(alb, c, in_); rough = mix(rough, mix(.88, .44, h) + .12 * r, in_); ao = mix(ao, 1., in_); gIron = max(gIron, in_);
}
// ---- what lies on the flags of a sidewalk off the campus (src/walkmarks.cpp sets the marks) ----
// Gum trodden flat. many: how much of it lies here; mean: what a whole layer of it takes from the light. Few blots are still pale, most are grey-black, the oldest have worn down to a shadow.
// A blot smaller than about a pixel and a half is only its mean tone; a pixel that no blot reaches asks for one chance number and no noise
void gum(vec2 p, float G, float r0, float r1, float mean, float many, float px, inout vec3 alb, inout float rough) {
    float near = clamp((r0 * 2. + r1) * .4444 / px - 1., 0., 1.); if (near < 1.) alb *= 1. - mean * many * (1. - near); if (near == 0.) return;
    vec2 c = floor(p / G), g = hash22(c * 1.7 + 505.3); if (g.x > many) return; float r = mix(r0, r1, g.y * g.y), e = max(r * .12, px); vec2 h = hash22(c + 211.), d = p - c * G - mix(vec2(r * 1.6), vec2(G - r * 1.6), h); if (dot(d, d) > (r * 1.3 + e) * (r * 1.3 + e)) return;
    float a = h.x * 43.; d = vec2(cos(a) * d.x - sin(a) * d.y, (sin(a) * d.x + cos(a) * d.y) * (1. + .5 * h.y)); float k = near * (1. - smoothstep(r - e, r + e, length(d) + r * .60 * (vnoise(p * (1.4 / r) + c) - .5))) * min(1., r * r * 3. / (e * e)), age = fract(g.y * 37.7 + h.x * 5.3);
    alb *= age < .09 ? 1. + .32 * k : 1. - k * (age < .40 ? .60 : age < .72 ? .40 : .19); rough -= .10 * k * step(age, .72);
}
// lift: how far roots have moved the flags here (0 to 1), away: from the trunk
void flagWear(vec2 p, float px, float many, vec3 lift, inout vec3 alb, inout float rough, inout vec3 N) {
    float near = clamp(1.5 - px * 60., 0., 1.);
    if (lift.z > .01) {      // each leans its own way and all of them away from the trunk; under the lip of the higher one shade and grit, its own edge knocked pale, the joint agape
        N = normalize(N + vec3((hash22(vec2(gFlag.x, 331.)) - .5) * .085 * lift.z + lift.xy * .030 * lift.z, 0.)); float s = (hash11(gFlag.y * 3.7 + 5.) - hash11(gFlag.x * 3.7 + 5.)) * .040 * lift.z, d = gJoint;
        alb *= s > 0. ? 1. - min(1., s * 110.) * .72 * exp(-d / (s * 1.7 + .003)) * min(1., (s * 2. + .006) / px) : 1. + near * min(1., -s * 110.) * .20 * smoothstep(.016, .004, d) * (.5 + vnoise(p * 23.)); alb *= 1. - .66 * line(d, .010 + abs(s) * .7, px); }
    if (px < .044) {      // beyond that no blot is wider than a pixel and a half
        many = min(1., many + .05 + .16 * smoothstep(.31, .76, vnoise(p * .23 + 9.)));
        gum(p + 3.1, .37, .012, .030, .0027, many, px, alb, rough); gum(p + 11.7, .23, .008, .020, .0031, many * .8, px, alb, rough); gum(p, .13, .005, .012, .0036, many * .55, px, alb, rough); gum(p + 7.3, 1.1, .024, .052, .0011, many * .5, px, alb, rough);
    } else { many = min(1., many + .12); alb *= 1. - .0078 * many; }
    float dark = .10 * smoothstep(.10, .75, many); if (dark > .002) alb *= 1. - dark * (px < .10 ? .6 + .8 * vnoise(p * 3.3) : 1.);      // where many stand the concrete itself has gone darker
}
// Kerb of concrete with an angle of steel along its edge (kerbstones.cpp). w: 1 on the edge, falling to 0 at the foot and across the top; brown with rust, rubbed bright by tyres and soles, and the concrete under it stained
void steelEdge(vec3 p, float w, vec3 gN, float px, inout vec3 alb, inout float rough, inout float ao) {
    float s = p.x + p.y, n = vnoise(vec2(s * 9., p.z * 60.)) * .5 + vnoise(vec2(s * 37., p.z * 90.)) * .5, k = smoothstep(.60 - .02 - px, .60 + .02 + px, w + .025 * (vnoise(vec2(s * 5., 3.)) - .5)), rub = smoothstep(.45, .8, gN.z) * smoothstep(.97, .85, gN.z) * smoothstep(.30, .60, vnoise(vec2(s * 1.3, 7.)) * .6 + n * .4);
    alb *= mix(vec3(1.), vec3(.90, .72, .55), (1. - k) * smoothstep(.15, .60, w) * smoothstep(.40, .75, vnoise(vec2(s * 6.1, p.z * 3.))) * (1. - step(.8, gN.z))); vec3 c = mix(mix(vec3(.045, .028, .020), vec3(.150, .078, .042), n), vec3(.20, .19, .18), .75 * rub); alb = mix(alb, c, k); rough = mix(rough, mix(.80, .42, rub), k); ao *= 1. - .35 * smoothstep(.05 + px, .0, abs(w - .60)) * clamp(1.5 - px * 120., 0., 1.);
}
// p: place on the ground, ex and ey: how it changes from pixel to pixel, g: height of the asphalt's grain
void streetMarks(vec2 p, vec2 ex, vec2 ey, float g, vec3 gN, bool walk /* flags, no asphalt */, vec3 bare /* the paving without joints and dirt */, inout vec3 alb, inout float rough, inout vec3 N, inout float ao) {
    vec2 c = (p - uMarksR.xy) * .5; float H = 0., many = 0.; vec3 lift = vec3(0.);
    if ((!walk || gFlag.x >= 0.) /* nothing lies on the paving of the campus */ && all(greaterThan(c, vec2(0.))) && all(lessThan(c, uMarksR.zw))) {
        uvec4 ids = texelFetch(uMarks, ivec2(c), 0); vec3 base = walk ? bare : alb; float px = max(length(ex), length(ey)) * .7 + 1e-4, dirt = -1., iron = 0., crack = gCrack;
        for (int i = 0; i < 8; i++) {
            uint two = i < 2 ? ids.x : i < 4 ? ids.y : i < 6 ? ids.z : ids.w; int id = int((i & 1) == 0 ? two & 65535u : two >> 16u); if (id == 0) break; int at = (id - 1) * 4;
            // Half of a mark is read first: most of those in a square do not reach the pixel. The marks of the flags (walkmarks.cpp) come after all of the road
            vec4 A = markTexel(at), B = markTexel(at + 1), C; if (walk ? B.z < 2.5 || B.z == 4. : B.z > 6.5) { if (walk) continue; else break; } vec2 q = p - A.xy, d = A.zw, r = vec2(d.y, -d.x); q = vec2(dot(q, r), dot(q, d)); if (B.z < .5) C = markTexel(at + 2);
            vec2 o_ = abs(q) - B.xy; if (walk) { if (any(greaterThan(o_, max(vec2(.14 + px), B.xy * .5)))) continue; } else if (max(o_.x, o_.y - (B.z < .5 && C.x == 0. ? abs(C.w) * B.x : 0.)) > px + .6) continue;
            if (B.z > .5) C = markTexel(at + 2); vec4 D = B.z > 6.5 ? vec4(0., 0., 0., 1.) : markTexel(at + 3); if (walk != (D.w > .9)) { if (walk) continue; else break; } if (!walk && dirt < 0.) dirt = vnoise(p * .9 + 60.) * .6 + vnoise(p * 3.7) * .4;
            vec2 qx = vec2(dot(ex, r), dot(ex, d)), qy = vec2(dot(ey, r), dot(ey, d)), f = min(vec2(length(vec2(qx.x, qy.x)), length(vec2(qx.y, qy.y))) * .8 + 1e-4, vec2(2.)); int kind = int(B.z + .5); float cov = 0., w = D.x, tone = D.z, rim = 0., under = 0.;      // under: of an older coat
           
            if (kind == 0) {                                // a line or bar, broken (C.x: every so many metres, C.y half the length of a dash, C.z where) or slanting (C.w; C.y and C.z: how the ends at +x and -x lean)
                float y = q.y - C.w * q.x, fy = length(vec2(qx.y - C.w * qx.x, qy.y - C.w * qy.x)) * .8 + 1e-4, k = 0.; q.x += .006 * (vnoise(vec2(q.y * 3.1, B.w)) - .5) * clamp(1.5 - px * 90., 0., 1.);
                float cut = C.x > 0. ? 0. : q.x > 0. ? C.y : C.z; cov = seg(q.x - cut * y, B.x, f.x + abs(cut) * min(fy, 2.)); if (C.x > 0.) { cov *= bars(y - C.z, C.x, C.y, min(fy, 2.)) * seg(q.y, B.y, f.y); k = floor((y - C.z) / C.x + .5); } else cov *= seg(y, B.y, min(fy, 2.));
                w += D.w * (hash12(vec2(k, B.w)) - .5) + .35 * (vnoise(vec2(q.y * .23, B.w + 3.)) - .5);
            } else if (kind == 1) {                         // zebra: bars every C.x, half as wide as C.y; C.z where their own wear is written, C.w an older coat set off by so much
                float x = q.x + B.x, k = clamp(floor(x / C.x), 0., floor(B.x * 2. / C.x + .5) - 1.), near = clamp(1.6 - f.x / C.x * 2.6, 0., 1.); int n = int(k); vec4 T = markTexel(int(C.z) + n / 4); float own = (n & 3) == 0 ? T.x : (n & 3) == 1 ? T.y : (n & 3) == 2 ? T.z : T.w;
                vec2 h = hash22(vec2(k + 3., B.w)), h2 = hash22(vec2(k + 71., B.w)); x -= (k + .5) * C.x; float xb = x + near * (q.y * (h.x - .5) * .014 + (h2.x - .5) * .03 + .004 * (vnoise(vec2(q.y * 7., k + B.w)) - .5)), hy = B.y + near * ((q.y > 0. ? h.y : h2.y) - .5) * .12;
                cov = mix(bars(q.x + B.x - .5 * C.x, C.x, C.y, f.x) * seg(q.x, B.x, f.x), seg(xb, C.y, f.x), near) * seg(q.y, hy, f.y); w = mix(D.x, floor(own) / 100., near); tone = mix(D.z, fract(own), near); w += .30 * smoothstep(B.y * .55, B.y, abs(q.y)) * w * near; rim = near * max(smoothstep(C.y - .055, C.y - .02, abs(xb)), smoothstep(hy - .07, hy - .02, abs(q.y)));
                if (C.w != 0. && near > 0.) under = seg(xb - C.w, C.y, f.x) * seg(q.y + .12, hy, f.y) * near;
            } else if (kind == 2) cov = signStrokes(q, qx, qy, int(C.x), int(C.y));
            else if (kind == 3) {                           // cast cover: radius C.x, pattern C.y, and round it a collar of newer paving C.z wide (square when negative), tone C.w
                float l = length(q), R = C.x, near = clamp(1.6 - px * 60., 0., 1.), col = C.z < 0. ? min(seg(q.x, -C.z, f.x), seg(q.y, -C.z, f.y)) : seg(l, C.z, px); vec3 mend = base * C.w * mix(.93, 1.07, vnoise(p * 23.)); if (walk) dirt = 1.; if (C.z != 0.) { if (walk) H *= 1. - col; alb = mix(alb, mend, col); float e = C.z < 0. ? max(abs(q.x), abs(q.y)) + C.z : l - C.z; alb *= 1. - .45 * line(e, .014, px); }
                float disc = seg(l, R, px), gap = line(l - R * .925, .0035, px), h = 0.; if (C.y < .5) { vec2 u = abs(fract(q * 17.) - .5); h = smoothstep(.20, .30, max(u.x, u.y)); } else if (C.y < 1.5) { float a = atan(q.y, q.x), rr = l / R; h = smoothstep(.55, .75, abs(fract(rr * 5.) - .5) * 2.) * step(.12, abs(fract(a * (floor(rr * 5. + .5) * 6. + 6.) / 6.28318) - .5)); } else { vec2 u = q * 21.; u.x += .5 * mod(floor(u.y), 2.); u = fract(u) - .5; h = smoothstep(.36, .26, length(u)); }
                float pick = seg(length(vec2(abs(q.x) - R * .66, q.y)), .013, px); h = max(h * step(l, R * .86), smoothstep(R * .935, R * .95, l) * .8) * (1. - pick); near *= disc;
                castIron(p, mix(.45, h, near), near, dirt, disc, alb, rough, ao); if (walk) alb = mix(alb, alb * 1.45 + bare * .07 * (.4 + 1.2 * vnoise(p * 19.)), disc); /* soles keep it bright, dust lies in it */ alb = mix(alb, vec3(.020, .017, .013) * (.6 + .8 * vnoise(p * 61.)), max(gap, pick) * disc); alb *= 1. - .30 * line(l - R - .008, .010, px) * near; rough = mix(rough, .92, gap * disc); N = normalize(mix(N, gN, disc)); H = mix(H, h * .0048 * near - .006 * max(gap, pick), disc); ao *= 1. - .45 * max(gap, pick) * disc; iron = max(iron, disc); continue;
            } else if (kind == 4) {                         // drain at the kerb: a frame let into the road, in it a grate of two rows of slots over a shaft. The eye looks down past the bars: how deep it gets before it meets one follows from its slant
                float in_ = seg(q.x, B.x, f.x) * seg(q.y, B.y, f.y), P = C.x, hs = P * .29, hy = B.y * .5 - .045, row = q.y < 0. ? -1. : 1., x0 = q.x + P * .5, k = floor(x0 / P + .5), near = clamp(1.6 - px * 110., 0., 1.); vec2 u = vec2(x0 - k * P, abs(q.y) - B.y * .5 + .008), e = abs(u) - vec2(hs, hy) + .012; float d = min(max(e.x, e.y), 0.) + length(max(e, 0.)) - .012, inner = step(abs(x0) - P * .5, B.x - .075);
                float slot = mix(bars(x0, P, hs, f.x) * seg(q.x, B.x - .045, f.x) * seg(u.y, hy, f.y), clamp(.5 - d / px, 0., 1.) * inner, near), fd = max(abs(q.x) - B.x, abs(q.y) - B.y), gap = line(fd + .034, .0035, px) * near;
                vec3 v = vP - uCam.xyz; vec2 s2 = v.xy / max(-v.z, .15), sl = vec2(dot(s2, r), dot(s2, A.zw) * row); sl += vec2(sl.x < 0. ? -1e-4 : 1e-4, sl.y < 0. ? -1e-4 : 1e-4); vec2 t2 = (sign(sl) * vec2(hs, hy) - u) / sl; float t = min(t2.x, t2.y), full = step(.80, hash12(vec2(k + row * 7., B.w))) * smoothstep(-.02, .05, u.y * (hash12(vec2(k, B.w + 5.)) < .5 ? -1. : 1.) + .02 * vnoise(p * 60.));
                castIron(p, mix(.6, smoothstep(.0005, .0060, d) * (1. - .5 * step(-.034, fd)), near), near, dirt, in_, alb, rough, ao); vec2 deep = p + s2 * .5; vec3 pit = t < .045 ? vec3(.034, .027, .021) * (1. - .75 * t / .045) : vec3(.0055, .0050, .0042) * (.4 + 1.2 * vnoise(deep * 9.)) + vec3(.020, .014, .008) * step(.80, vnoise(deep * 27.)) * step(.5, vnoise(deep * 4.)); pit = mix(pit, vec3(.060, .046, .030) * (.45 + 1.1 * vnoise(p * 83.)), full); alb = mix(alb, mix(vec3(.006), pit, near), slot * in_); alb = mix(alb, vec3(.030, .025, .019) * (.6 + .8 * vnoise(p * 70.)), gap * in_);
                ao *= 1. - slot * in_ * mix(.80, mix(mix(.35, .80, clamp(t / .045, 0., 1.)), .30, full), near); rough = mix(rough, .95, slot * in_); N = normalize(mix(N, gN, in_)); H = mix(H, near * (.0030 * smoothstep(-.0005, .0060, d) + .0022 * step(-.034, fd) - .004 * gap) - slot * .006, in_); alb *= 1. - .45 * near * smoothstep(.030, .0, fd) * step(0., fd) * (.4 + .9 * vnoise(p * 33.)); iron = max(iron, in_); continue;
            } else if (kind == 6) {                         // crack: wanders within B.x of its line, C.x wide, run full of tar when C.y is 1
                float far = walk ? clamp(2.5 - px * 25., 0., 1.) : 1.; if (far == 0.) continue;
                float t = q.y / B.y, x = q.x - B.x * (1. - t * t) * (1.5 * vnoise(vec2(q.y * .9, B.w)) + .7 * vnoise(vec2(q.y * 3.7, B.w + 9.)) + .3 * vnoise(vec2(q.y * 13., B.w + 5.)) - 1.25) - (walk ? .034 * (vnoise(vec2(q.y * 6.7, B.w + 21.)) - .5) + .013 * (vnoise(vec2(q.y * 23., B.w + 31.)) - .5) + .005 * (vnoise(vec2(q.y * 71., B.w)) - .5) : 0.), k = line(x, C.x * (.35 + 1.3 * vnoise(vec2(q.y * 5.3, B.w + 2.))) * (1. - t * t * t * t), f.x) * step(abs(t), 1.) * far;
                crack = max(crack, k); if (walk && px < .02 && abs(x) < .020 && abs(t) < 1.) { alb *= 1. - .20 * smoothstep(.020, .0, abs(x)) * step(abs(t), 1.) * vnoise(p * 29.); alb *= 1. - .45 * smoothstep(.55, .72, vnoise(p * 41.) * .7 + .3 * vnoise(p * 97.)) * smoothstep(.014, .006, abs(x)) * step(abs(t), 1.); }      /* grit beside it, small pieces out of its rim */ alb *= 1. - (walk ? .80 : .62) * k; rough = mix(rough, .68, k * C.y) /* old tar is dull: at .5 the cracks glared white against a low sun */; H -= k * .003; continue;
            } else if (kind == 7) { many = max(many, C.x * (1. - smoothstep(.15, 1., length(q / B.xy)))); continue;      // gum: how much of it, thinning out towards the rim
            } else if (kind == 8) { float l = length(q); vec2 o = q.x * r + q.y * d; float k = C.x * (1. - smoothstep(.45, 1., l / B.x)) * clamp(2. - px * 10., 0., 1.); if (k > lift.z) lift = vec3(o / max(l, .2), k); continue;      // roots under the flags
            } else if (kind == 9) {                         // stain: C.x tone, C.y 0 soaked in, 1 dried with a dark rim and drops beside it, 2 rust, 3 has run along the mark and lost itself; it asks nothing of the joints
                float R = min(B.x, B.y), k = length(q / B.xy); if (C.y < 2.5 && k > 1.5) continue; float n = vnoise(p * (1.3 / R) + B.w) * .6 + (px < .15 * R ? vnoise(p * (3.9 / R)) * .27 : .135) + (px < .05 * R ? vnoise(p * (13. / R)) * .13 : .065); if (C.y > 2.5) { float t = q.y / B.y * .5 + .5, x = (q.x + B.x * .9 * (vnoise(vec2(q.y * 1.7, B.w)) - .5)) / B.x; k = smoothstep(.62, .12, abs(x) + .5 * (n - .5)) * smoothstep(0., .05, t) * smoothstep(1., .35, t + .4 * (n - .5)); }
                else { float l = length(q / B.xy) + 1.1 * (n - .5); k = C.y > .5 && C.y < 1.5 ? smoothstep(.80, .72, l) * (.50 + .50 * smoothstep(.52, .76, l)) + (px < .02 && l > .80 ? .8 * smoothstep(1.25, .95, length(q / B.xy)) * spots(p + B.w, .07, .003, .011, .30, px) : 0.) : smoothstep(.95, .35, l); }
                if (k < .004) continue; if (px < .0375) k *= .72 + .56 * vnoise(p * 17.) * clamp(1.5 - px * 40., 0., 1.) + .28 * clamp(px * 40. - .5, 0., 1.); alb *= mix(vec3(1.), C.y > 1.5 && C.y < 2.5 ? vec3(.86, .60, .40) : vec3(C.x, C.x * .985, C.x * .96), min(k, 1.)); continue;
            } else if (kind == 10) {                        // corner of a flag broken off: grit and dirt lie in the hollow
                if (px > .12 || min(q.x, q.y) < 0. || q.x / B.x + q.y / B.y > 1.4) continue;
                float o = q.x / B.x + q.y / B.y + .34 * (vnoise(p * 23. + B.w) - .5) + .16 * (vnoise(p * 71.) - .5) - 1., w1 = px / min(B.x, B.y), k = clamp(.5 - o / (w1 + .04), 0., 1.) * step(0., min(q.x, q.y)); alb = mix(alb, bare * mix(vec3(.30, .28, .25), vec3(.80, .78, .74), smoothstep(.42, .70, vnoise(p * 37.) * .5 + vnoise(p * 120.) * .5)), k); alb *= 1. - .55 * line(o * min(B.x, B.y), .008, px) * step(0., min(q.x, q.y)); ao *= 1. - .3 * k; H -= .009 * k; continue;
            } else {                                        // cut and filled again: C.x tone, C.y width of the tar along its edges, C.z how uneven they are; C.w newer than the paint
                float n = C.z > 0. ? C.z * (vnoise(p * 2.3 + B.w) - .5) * 2. + C.z * .5 * (vnoise(p * 9.1) - .5) : 0.; vec2 e = abs(q) - B.xy + n; float o = max(e.x, e.y), in_ = clamp(.5 - o / (max(f.x, f.y) + .004), 0., 1.), tar = C.y < .001 ? 0. : line(o, C.y * (.5 + vnoise(p * 6.1 + 9.)), max(f.x, f.y)); if (in_ + tar == 0.) continue;
                vec3 fill = base * C.x * (walk && px > .03 ? 1. : 1. + .14 * (vnoise(p * 31.) - .5)); base = mix(base, fill, in_); if (walk) { fill = C.x < .6 ? vec3(dot(fill, vec3(.34))) * vec3(1., .985, .96) * (px > .01 ? 1.03 : .72 + .62 * vnoise(p * 150.) * clamp(1.5 - px * 150., 0., 1.) + .31 * clamp(px * 150. - .5, 0., 1.)) : fill * (C.x < .9 ? .80 + .26 * vnoise(p * 1.7 + B.w) + (px < .08 ? .14 * vnoise(p * 6.3) : .07) + (px < .0075 ? (.22 * vnoise(p * 210.) - .11) * clamp(1.5 - px * 200., 0., 1.) : 0.) : .95 + .10 * vnoise(p * 1.9 + B.w)); /* worn down to its stones, or smooth from the trowel */ H = mix(H, D.x, in_); } alb = mix(alb, C.w > .5 || walk ? fill : base, in_); alb = mix(alb, vec3(.022), tar * .85); rough = mix(rough, .50, tar); H += tar * .002; continue;
            }
            float left = 0.;
#ifdef ONCE
            for (int n = under > 0. ? 0 : 1; n < (cov < .002 ? 1 : 2); n++) { left = paintLeft(n < 1 ? p + 3.3 : p + B.w * .37, n < 1 ? .80 : clamp(w, 0., 1.), g, n < 1 ? 0. : rim, px); if (n < 1) alb = mix(alb, vec3(.30, .295, .28), under * left * .8); }      // paintLeft() at one place: Microsoft's compiler writes it out for each
#else
            if (under > 0.) alb = mix(alb, vec3(.30, .295, .28), under * paintLeft(p + 3.3, .80, g, 0., px) * .8); if (cov >= .002) left = paintLeft(p + B.w * .37, clamp(w, 0., 1.), g, rim, px);
#endif
            if (cov < .002) continue;
            // paint: white from a dull warm grey (0) over a clean white (.6) to the greenish grey of the plastic laid last (1), yellow, green of the bicycle lanes; dulled by rubber, broken by the cracks of the asphalt under it
            left *= 1. - iron; if (tone > 2.5) left *= mix(.45, smoothstep(.42, .60, vnoise(p * 83.) * .6 + vnoise(p * 37. + 5.) * .4), clamp(1.6 - px * 60., 0., 1.)); vec3 col = tone < .6 ? mix(vec3(.320, .310, .288), vec3(.475, .465, .455), tone / .6) : tone < 1. ? mix(vec3(.475, .465, .455), vec3(.392, .412, .362), tone * 2.5 - 1.5) : tone < 2. ? mix(vec3(.345, .188, .040), vec3(.465, .243, .028), tone - 1.) : tone < 3. ? vec3(.11, .24, .13) : vec3(.078, .100, .085);      // and last the bleached green line of a park walk
           
            float s = vnoise(vec2(q.x * 7., q.y * .7) + B.w) * .5 + dirt * .5; col *= mix(1.04, .74, smoothstep(.35, .80, s) * (.35 + .65 * clamp(w * 1.6, 0., 1.))); col *= .96 + .08 * vnoise(p * 57.); col *= 1. - .80 * crack;
            float l = cov * left; alb = mix(alb, col, l); rough = mix(rough, mix(.70, .47, clamp(1.1 - w * 2., 0., 1.) * step(tone, 1.99)), l); N = normalize(mix(N, gN, l * .45)); H = mix(H, .0022, l);
        }
    }
    // the edge of the paint stands two millimetres over the road
    raise(H, ex, ey, N); if (gFlag.x >= 0.) flagWear(p, max(length(ex), length(ey)) * .7 + 1e-4, many, lift, alb, rough, N);
}
#endif
