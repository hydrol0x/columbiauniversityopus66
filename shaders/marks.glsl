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
// p: place on the ground, ex and ey: how it changes from pixel to pixel, g: height of the asphalt's grain
void streetMarks(vec2 p, vec2 ex, vec2 ey, float g, vec3 gN, inout vec3 alb, inout float rough, inout vec3 N, inout float ao) {
    vec2 c = (p - uMarksR.xy) * .5; float H = 0.;
    if (all(greaterThan(c, vec2(0.))) && all(lessThan(c, uMarksR.zw))) {
        uvec4 ids = texelFetch(uMarks, ivec2(c), 0); vec3 base = alb; float px = max(length(ex), length(ey)) * .7 + 1e-4, dirt = vnoise(p * .9 + 60.) * .6 + vnoise(p * 3.7) * .4, iron = 0., crack = gCrack;
        for (int i = 0; i < 8; i++) {
            uint two = i < 2 ? ids.x : i < 4 ? ids.y : i < 6 ? ids.z : ids.w; int id = int((i & 1) == 0 ? two & 65535u : two >> 16u); if (id == 0) break; int at = (id - 1) * 4;
            vec4 A = markTexel(at), B = markTexel(at + 1), C = markTexel(at + 2), D = markTexel(at + 3); vec2 q = p - A.xy, d = A.zw, r = vec2(d.y, -d.x); q = vec2(dot(q, r), dot(q, d));
            if (max(abs(q.x) - B.x, abs(q.y) - B.y - (B.z < .5 && C.x == 0. ? abs(C.w) * B.x : 0.)) > px + .6) continue;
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
                float l = length(q), R = C.x, near = clamp(1.6 - px * 60., 0., 1.), col = C.z < 0. ? min(seg(q.x, -C.z, f.x), seg(q.y, -C.z, f.y)) : seg(l, C.z, px); vec3 mend = base * C.w * mix(.93, 1.07, vnoise(p * 23.)); if (C.z != 0.) { alb = mix(alb, mend, col); float e = C.z < 0. ? max(abs(q.x), abs(q.y)) + C.z : l - C.z; alb *= 1. - .45 * line(e, .014, px); }
                float disc = seg(l, R, px), gap = line(l - R * .925, .0035, px), h = 0.; if (C.y < .5) { vec2 u = abs(fract(q * 17.) - .5); h = smoothstep(.20, .30, max(u.x, u.y)); } else if (C.y < 1.5) { float a = atan(q.y, q.x), rr = l / R; h = smoothstep(.55, .75, abs(fract(rr * 5.) - .5) * 2.) * step(.12, abs(fract(a * (floor(rr * 5. + .5) * 6. + 6.) / 6.28318) - .5)); } else { vec2 u = q * 21.; u.x += .5 * mod(floor(u.y), 2.); u = fract(u) - .5; h = smoothstep(.36, .26, length(u)); }
                float pick = seg(length(vec2(abs(q.x) - R * .66, q.y)), .013, px); h = max(h * step(l, R * .86), smoothstep(R * .935, R * .95, l) * .8) * (1. - pick); near *= disc;
                castIron(p, mix(.45, h, near), near, dirt, disc, alb, rough, ao); alb = mix(alb, vec3(.020, .017, .013) * (.6 + .8 * vnoise(p * 61.)), max(gap, pick) * disc); alb *= 1. - .30 * line(l - R - .008, .010, px) * near; rough = mix(rough, .92, gap * disc); N = normalize(mix(N, gN, disc)); H = mix(H, h * .0048 * near - .006 * max(gap, pick), disc); ao *= 1. - .45 * max(gap, pick) * disc; iron = max(iron, disc); continue;
            } else if (kind == 4) {                         // drain at the kerb: a frame let into the road, in it a grate of two rows of slots over a shaft. The eye looks down past the bars: how deep it gets before it meets one follows from its slant
                float in_ = seg(q.x, B.x, f.x) * seg(q.y, B.y, f.y), P = C.x, hs = P * .29, hy = B.y * .5 - .045, row = q.y < 0. ? -1. : 1., x0 = q.x + P * .5, k = floor(x0 / P + .5), near = clamp(1.6 - px * 110., 0., 1.); vec2 u = vec2(x0 - k * P, abs(q.y) - B.y * .5 + .008), e = abs(u) - vec2(hs, hy) + .012; float d = min(max(e.x, e.y), 0.) + length(max(e, 0.)) - .012, inner = step(abs(x0) - P * .5, B.x - .075);
                float slot = mix(bars(x0, P, hs, f.x) * seg(q.x, B.x - .045, f.x) * seg(u.y, hy, f.y), clamp(.5 - d / px, 0., 1.) * inner, near), fd = max(abs(q.x) - B.x, abs(q.y) - B.y), gap = line(fd + .034, .0035, px) * near;
                vec3 v = vP - uCam.xyz; vec2 s2 = v.xy / max(-v.z, .15), sl = vec2(dot(s2, r), dot(s2, A.zw) * row); sl += vec2(sl.x < 0. ? -1e-4 : 1e-4, sl.y < 0. ? -1e-4 : 1e-4); vec2 t2 = (sign(sl) * vec2(hs, hy) - u) / sl; float t = min(t2.x, t2.y), full = step(.80, hash12(vec2(k + row * 7., B.w))) * smoothstep(-.02, .05, u.y * (hash12(vec2(k, B.w + 5.)) < .5 ? -1. : 1.) + .02 * vnoise(p * 60.));
                castIron(p, mix(.6, smoothstep(.0005, .0060, d) * (1. - .5 * step(-.034, fd)), near), near, dirt, in_, alb, rough, ao); vec2 deep = p + s2 * .5; vec3 pit = t < .045 ? vec3(.034, .027, .021) * (1. - .75 * t / .045) : vec3(.0055, .0050, .0042) * (.4 + 1.2 * vnoise(deep * 9.)) + vec3(.020, .014, .008) * step(.80, vnoise(deep * 27.)) * step(.5, vnoise(deep * 4.)); pit = mix(pit, vec3(.060, .046, .030) * (.45 + 1.1 * vnoise(p * 83.)), full); alb = mix(alb, mix(vec3(.006), pit, near), slot * in_); alb = mix(alb, vec3(.030, .025, .019) * (.6 + .8 * vnoise(p * 70.)), gap * in_);
                ao *= 1. - slot * in_ * mix(.80, mix(mix(.35, .80, clamp(t / .045, 0., 1.)), .30, full), near); rough = mix(rough, .95, slot * in_); N = normalize(mix(N, gN, in_)); H = mix(H, near * (.0030 * smoothstep(-.0005, .0060, d) + .0022 * step(-.034, fd) - .004 * gap) - slot * .006, in_); alb *= 1. - .45 * near * smoothstep(.030, .0, fd) * step(0., fd) * (.4 + .9 * vnoise(p * 33.)); iron = max(iron, in_); continue;
            } else if (kind == 6) {                         // crack: wanders within B.x of its line, C.x wide, run full of tar when C.y is 1
                float t = q.y / B.y, x = q.x - B.x * (1. - t * t) * (1.5 * vnoise(vec2(q.y * .9, B.w)) + .7 * vnoise(vec2(q.y * 3.7, B.w + 9.)) + .3 * vnoise(vec2(q.y * 13., B.w + 5.)) - 1.25), k = line(x, C.x * (.35 + 1.3 * vnoise(vec2(q.y * 5.3, B.w + 2.))) * (1. - t * t * t * t), f.x) * step(abs(t), 1.);
                crack = max(crack, k); alb *= 1. - .62 * k; rough = mix(rough, .68, k * C.y) /* old tar is dull: at .5 the cracks glared white against a low sun */; H -= k * .003; continue;
            } else {                                        // cut and filled again: C.x tone, C.y width of the tar along its edges, C.z how uneven they are; C.w newer than the paint
                float n = C.z * (vnoise(p * 2.3 + B.w) - .5) * 2. + C.z * .5 * (vnoise(p * 9.1) - .5); vec2 e = abs(q) - B.xy + n; float o = max(e.x, e.y), in_ = clamp(.5 - o / (max(f.x, f.y) + .004), 0., 1.), tar = line(o, C.y * (.5 + vnoise(p * 6.1 + 9.)), max(f.x, f.y)) * step(.001, C.y);
                vec3 fill = base * C.x * (1. + .14 * (vnoise(p * 31.) - .5)); base = mix(base, fill, in_); alb = mix(alb, C.w > .5 ? fill : base, in_); alb = mix(alb, vec3(.022), tar * .85); rough = mix(rough, .50, tar); H += tar * .002; continue;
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
    vec2 dh = vec2(dFdx(H), dFdy(H)); float det = ex.x * ey.y - ex.y * ey.x, k = max(length(ex), length(ey)); if (k < .006 && abs(det) > 1e-12) { vec2 s = vec2(dh.x * ey.y - dh.y * ex.y, dh.y * ex.x - dh.x * ey.x) / det; s *= min(1., .7 / (length(s) + 1e-5)) * smoothstep(.006, .002, k); N = normalize(N - vec3(s, 0.)); }
}
#endif
