// Aged metal and its coats: patina, worn bronze, chipped paint, rust, rain runs, dust, standing-seam copper. The masks (tools/cook_metal.py) are in layer 11,
// 1.6 m of upright surface to the tile: r mottling, g rain runs, a where a coat flakes first, normal and roughness of fine pits.
const float LAY_PAT=11.;
struct Pat { float mot, run, flk, rgh; vec3 dn; };                       // dn: tilt of the normal, in the space of p
void patFace(inout Pat o, vec2 q, vec2 dx, vec2 dy, float w, vec3 a, vec3 b, float side) {
    vec4 c = textureGrad(uAlb, vec3(q, LAY_PAT), dx, dy), n = nrmG(vec3(q, LAY_PAT), dx, dy); o.mot += w * sqrt(c.r); o.run += w * side * sqrt(c.g); o.flk += w * c.a; o.rgh += w * n.b; o.dn += w * ((n.x * 2. - 1.) * a + (n.y * 2. - 1.) * b);
}
Pat patina(vec3 p, vec3 off, vec3 n, float s) {                                    // seen from the sides of a box, blended; z stays upright so that the runs fall
    vec3 w = abs(n); w *= w; w *= w * w; w = max(w / (w.x + w.y + w.z) - .06, 0.); w /= w.x + w.y + w.z; p *= s; vec3 dx = dFdx(p), dy = dFdy(p); p += off; Pat o = Pat(0., 0., 0., 0., vec3(0));
    if (w.x > 0.) patFace(o, p.yz + .37, dx.yz, dy.yz, w.x, vec3(0, 1, 0), vec3(0, 0, 1), 1.); if (w.y > 0.) patFace(o, p.xz, dx.xz, dy.xz, w.y, vec3(1, 0, 0), vec3(0, 0, 1), 1.); if (w.z > 0.) patFace(o, p.xy + .71, dx.xy, dy.xy, w.z, vec3(1, 0, 0), vec3(0, 1, 0), 0.);
    return o;
}
float ramp(float a, float b, float x) { return clamp((x - a) / (b - a), 0., 1.); }
// flat slopes of slate and sheet copper are laid along the eave and up the slope, whichever way they face; round ones (domes, cones) keep the mapping of the mesh
bool slopeFrame(int m, vec3 n, inout vec3 T, inout vec3 B) {
    if ((!ISM(SLATEM) && !ISM(COPPERM) && !ISM(COPPERD)) || n.z < .10 || n.z > .9875) return false; vec3 t = normalize(vec3(-n.y, n.x, 0.)); float x = dot(vP.xy, t.xy); vec2 dx = dFdx(vP.xy), dy = dFdy(vP.xy), e = abs(vec2(dFdx(x), dFdy(x)) - vec2(dot(dx, t.xy), dot(dy, t.xy)));
    if (max(e.x, e.y) > .2 * (length(dx) + length(dy))) return false; T = t; B = cross(n, t); return true;
}
void roadDust(vec3 n, float dist, inout vec3 alb, inout float rough) {   // cars: a grey film, thicker low down and on the flats, washed in runs
    vec2 q = vec2(vP.x + vP.y, vP.z); float a = vnoise(q * vec2(1.3, 2.1)) * .5 + vnoise(q * vec2(9., 1.7)) * .3 + vnoise(vP.xy * 23. + vP.z * 31.) * .2, d = sat(.10 + .28 * a + .16 * sat(n.z)); alb = mix(alb, vec3(.135, .128, .118), d * .55) * .93; rough = mix(rough, .42, d * .8);
}
#ifdef INST
// Hair combed into the bronze of the Scholar's Lion (tools/blender/lion_hair.py). uv: 10 x kind + metres along, metres across; 1 locks of the mane, 2 short strokes of the face,
// 3 marks of the comb on the body. h: 0 in a groove .. 1 on a strand, slope: tilt of the surface in the space of vP.
void furrows(vec2 uv, float px, out float h, out vec3 slope) {
    float kind = floor(uv.x * .1), u = uv.x - 10. * kind; vec2 K = kind < 1.5 ? vec2(.0054, .0021) : kind < 2.5 ? vec2(.0052, .0011) : vec2(.0100, .0005);      // distance of the grooves, their depth
    float bend = kind < 1.5 ? .0080 * (vnoise(vec2(u * 17., uv.y * 31.)) - .5) + .0030 * (vnoise(vec2(u * 52., uv.y * 57.)) - .5) : .0075 * (vnoise(vec2(u * 31., uv.y * 34.)) - .5), v = (uv.y + bend) / K.x, id = floor(v), f = v - id;
    float own = hash11(id * 1.37 + 3.), brk = kind < 1.5 ? smoothstep(.24, .62, vnoise(vec2(u * 34. + own * 40., id * 1.7))) * smoothstep(.18, .50, vnoise(vec2(u * 7.5 + 4., uv.y * 6.))) : smoothstep(.42, .64, vnoise(vec2(u * (kind < 2.5 ? 62. : 24.) + own * 90., id * 1.7))), amp = (.55 + .75 * own) * brk * clamp(1.6 - 2.6 * px / K.x, 0., 1.);
    float x = 2. * f - 1., r = 1. - x * x; h = mix(.72, mix(1. - brk * .5, 1., r) * (.72 + .5 * own) * mix(1., r, .75), clamp(1.6 - 2.6 * px / K.x, 0., 1.));      // round wires with sharp grooves between them
    vec3 dx = dFdx(vP), dy = dFdy(vP), n = normalize(cross(dx, dy)), r1 = cross(dy, n), r2 = cross(n, dx); float det = dot(dx, r1), w = uv.y + bend; vec3 g = (dFdx(w) * r1 + dFdy(w) * r2) / (abs(det) < 1e-12 ? 1e-12 : det); slope = g * (-2. * x * 2. / K.x * K.y * .7) * amp * step(length(g), 4.);
    if (kind < 2.5) { float W = kind < 1.5 ? .0165 : .0130, far = clamp(1.6 - 2.6 * px / W, 0., 1.), y = (uv.y + bend * 1.5 + .004 * vnoise(vec2(u * 11., uv.y * 9.))) / W, i = floor(y), q = 2. * (y - i) - 1., o = hash11(i * 2.17 + 11.), b = smoothstep(.10, .55, vnoise(vec2(u * 15. + o * 60., i * 2.3))) * far;      // strands of a finger's width, each with its own height
        h = clamp(h * mix(1., .60 + .50 * (1. - q * q * q * q) * (.45 + .90 * o), b), 0., 1.2); slope += g * (-4. * q * q * q / W * 2. * (kind < 1.5 ? .0018 : .0012)) * b * step(length(g), 4.); }
}
// Cloth modelled in clay and cast (Alma Mater): the marks of the tool run down it as broken fibres 1 to 3 cm wide, with a crumple of a hand's breadth between them (feb21 248, tour 256).
// k: how much of it (vUV.y); h: 0 in a groove .. 1 on a ridge, slope as in furrows()
float markAt(vec2 q, vec3 f, out float rise) {      // f: near enough for the broad and for the fine ones, and how many there are here
    float a = 1. - abs(2. * vnoise(vec2(q.x * 52., q.y * 11.)) - 1.), b = 1. - abs(2. * vnoise(vec2(q.x * 118. + 9., q.y * 30.)) - 1.), c = 1. - abs(2. * vnoise(q * vec2(18., 6.5) + 31.) - 1.), e = 1. - abs(2. * vnoise(q * vec2(33., 19.) + 57.) - 1.); c *= c;
    rise = (.0020 * a + .0052 * c + .0022 * e * e) * f.x * f.z + .0009 * b * f.y; return mix(.5, clamp(mix(.5, a * .40 + c * .34 + e * .26, f.x) + (b - .5) * .26 * f.y, 0., 1.), f.z);
}
// The Thinker's rock: clay torn and pressed on in strokes, sharp lips between them (February film, 1048 and 1052 s). Height in metres
float tornClay(vec3 p, float px) {
    vec2 a = vec2(dot(p, vec3(.86, .47, .20)), dot(p, vec3(-.31, .38, .87))), b = vec2(dot(p, vec3(.44, -.80, .41)), dot(p, vec3(.52, .30, -.80))); a += .05 * vec2(vnoise(b * 9.), vnoise(b * 9. + 40.));
    float r1 = 1. - abs(2. * vnoise(a * vec2(11., 19.)) - 1.), r2 = 1. - abs(2. * vnoise(b * vec2(17., 29.) + 7.) - 1.), r3 = 1. - abs(2. * vnoise((a + b) * vec2(47., 31.) + 23.) - 1.); return .011 * r1 * r1 * r1 + .007 * r2 * r2 + .0032 * r3 * r3 * smoothstep(.009, .003, px) + .0014 * vnoise(a * 130.) * smoothstep(.004, .0015, px);
}
void toolMarks(vec3 p, vec3 n, float k, float px, out float h, out vec3 slope) {
    bool side = abs(n.x) > max(abs(n.y), abs(n.z)) * 1.15; vec2 q = side ? vec2(p.y * 1.02 + 7., p.z) : vec2(p.x, p.z - .62 * p.y); q += .034 * (vec2(vnoise(q * vec2(7., 5.)), vnoise(q * vec2(6., 8.) + 17.)) - .5) + .013 * (vec2(vnoise(q * 23. + 5.), vnoise(q * 21. + 41.)) - .5);
    vec3 f = vec3(clamp(1.5 - px * 80., 0., 1.), clamp(1.5 - px * 190., 0., 1.), .45 + .55 * smoothstep(.25, .62, vnoise(q * vec2(7., 5.) + 3.))); float z, zx, zy, d = max(.0016, px); h = markAt(q, f, z); markAt(q + vec2(d, 0.), f, zx); markAt(q + vec2(0., d), f, zy);
    vec2 g = vec2(zx - z, zy - z) / d; slope = side ? vec3(0., g) : vec3(g.x, -.62 * g.y, g.y); slope -= n * dot(slope, n); slope = vec3(slope.x * vYaw.x - slope.y * vYaw.y, slope.x * vYaw.y + slope.y * vYaw.x, slope.z) * k; slope *= min(1., .8 / max(length(slope), 1e-4));
}
#endif
bool isMetal(int m) { return ISM(BRONZE) || ISM(VERDI) || ISM(IRONM) || ISM(SASHM) || ISM(PAINTM) || ISM(ALUM) || ISM(COPPERM) || ISM(COPPERD) || ISM(CHROME) || ISM(RUBBER); }
// Painted iron within reach (rails, posts, lamp posts; autumn film 164, 1462): dust that rain has drawn into fine threads, mud at the foot, chips down to the pale primer, some of them rusting, scratches of bicycles and chains, and the sags of many thick coats. p, n: place and normal on the thing itself, foot: height above its foot
void ironUsed(vec3 p, vec3 n, float foot, float kept, float dist, inout vec3 alb, inout float rough, inout vec3 dn) {
    float k = ramp(5., 2.6, dist); if (k <= 0.) return; float px = length(fwidth(vP)) * .6 + 1e-5; bool flat_ = abs(n.z) > .7, side = abs(n.x) > abs(n.y); vec2 q = flat_ ? p.xy : side ? p.yz : p.xz; k *= 1. - .45 * kept;
    if (!flat_) {
        float thread = vnoise(vec2(q.x * 170., q.y * 2.6)) * sat(1.5 - px * 170.) + .5 * sat(px * 170. - .5), broad = vnoise(vec2(q.x * 38. + 9., q.y * 1.1)); alb = mix(alb, vec3(.066, .061, .054), k * .17 * smoothstep(.30, .85, .5 * thread + .6 * broad)); rough += .10 * k * broad;
        float mud = smoothstep(.42, .02, foot + .22 * (vnoise(q * 21.) - .5)) * step(-.05, foot); alb = mix(alb, vec3(.086, .071, .055), k * mud * (.25 + .5 * vnoise(q * 90.))); rough += .22 * k * mud;
        vec3 t = vec3(-n.y, n.x, 0.); float a = q.x * 60., b = q.y * 7. + 3.; dn += t * (vnoise(vec2(a + .3, b)) - vnoise(vec2(a - .3, b))) * .30 * k * sat(1.4 - px * 90.);      // sags run down
    }
    vec2 c = floor(q / .034), h = hash22(c + 71.3), g = hash22(c * 1.31 + 419.7); float thick = smoothstep(.35, .75, vnoise(q * 4.3 + 11.));
    if (g.x < .015 + .17 * thick) {
        float r = mix(.0008, .0060, g.y * g.y * g.y * g.y), e = max(px, .0004); vec2 f = q - c * .034 - mix(vec2(.008), vec2(.026), h); f.y *= .75; float d = length(f) + ((vnoise(q * 310. + 5.) - .5) * 1.9 + (vnoise(q * 900.) - .5) * .9) * r, chip = sat((r - d) / e + .5) * min(1., r / px), rim = sat((r + .0012 - d) / e + .5) * min(1., r / px);
        alb *= 1. - .35 * k * (rim - chip); alb = mix(alb, h.x < .62 ? vec3(.088, .084, .077) : vec3(.066, .036, .022), k * chip * .85); rough = mix(rough, .72, k * chip);
    }
    c = floor(q / vec2(.12, .07)); h = hash22(c + 907.1); if (h.x < .16 && foot > .15 && foot < 1.25) { vec2 f = q - (c + .5) * vec2(.12, .07); float an = (h.y - .5) * .9, v = f.y - f.x * an - .012 * (h.y - .5), w = .00035; alb += k * .055 * sat((w + px * .5 - abs(v)) / px) * min(1., 2. * w / px) * smoothstep(.055, .03, abs(f.x)) * step(.3, vnoise(vec2(q.x * 60., h.y * 50.))); }
}
// gN: normal of the mesh, vE.z: its baked occlusion (hollows). Leaves albedo, roughness, metalness and the tilted normal.
void metalwork(int mat, vec3 gN, vec3 T, vec3 B, float dist, vec3 tint, vec3 base, vec2 mr, inout vec3 N, inout float ao, out vec3 alb, out float rough, out float metal) {
    vec3 p = vP, n = gN, off = vec3(0); metal = 0.; float up = gN.z, hol = ramp(.62, .16, vE.z), seen = 1. / (1. + dist * .02); float tl = dot(tint, vec3(.3, .59, .11));
#ifdef INST
    p = vL; off = vec3(hash22(vec2(vI.z * 91., vI.z * 37. + 5.)), 0.); n = vLN; float kept = hash11(vI.z * 53. + 1.);
#else
    float kept = vnoise(vP.xy * .11 + 3.); if ((IS(COPPERM) || IS(COPPERD)) && abs(up) < .10) { float x = dot(vP.xy, T.xy) / 2.4, c = floor(x); vec2 h = hash22(vec2(c, floor(gN.x * 3.) + 9.)); off = h.xyy; }      // gutters and crestings come in lengths of 2.4 m, lapped
#endif
    Pat q = patina(p, off, n, .625); vec3 dn = q.dn; float big = vnoise(vP.xy * .9 + vP.z * .7) * .6 + vnoise(vec2(vP.x + vP.y, vP.z) * 2.3) * .4;        // half a metre to a metre
    vec3 dx = dFdx(vP), dy = dFdy(vP); float cur = (dot(dFdx(gN), dx) + dot(dFdy(gN), dy)) / (dot(dx, dx) + dot(dy, dy) + 1e-8), edge = ramp(12., 60., cur) * ramp(16., 6., dist);      // convex: worn by hands and rain
    float steep = ramp(.80, .45, abs(up)); float nk = .8; vec3 fur = vec3(0.);
    if (IS(BRONZE)) {
        float pol = ramp(.52, .68, 1. - tint.b / max(tint.r, 1e-3));                                // warm tints are kept polished: rails, kick plates, pulls
        float verd = ramp(1.12, 1.45, tint.g / max(max(tint.r, tint.b), 1e-3));                     // green tints: letters gone to verdigris
        vec3 dark = vec3(.056, .049, .045) * mix(.70, 1.35, sqrt(tl)); alb = dark * (.55 + .85 * q.mot) * (.8 + .4 * big);      // brown-black coat under old wax
        alb = mix(alb, vec3(.112, .120, .110), sat(up * 1.5 - .40) * (.15 + .75 * q.mot));           // rained on: a thin grey-green bloom
        float run = q.run * steep * (1. - hol) * smoothstep(.42, .72, big + .25 * up); alb = mix(alb, vec3(.105, .150, .128), run * .42);
        alb = mix(alb, vec3(.017, .016, .0145), hol * .75); alb = mix(alb, vec3(.12, .185, .15) * (.5 + q.mot), verd * .8);
        rough = .40 + .26 * (q.rgh - .5) + .20 * hol + .12 * run + .10 * (q.mot - .5) + .10 * sat(up); float worn = edge * smoothstep(.50, .80, q.mot + .3 * big) * (1. - verd);
        float wax = .60 * q.mot + .35 * big + .30 * edge + .22 * up - .9 * hol - .20 * run; if (verd < .5) { metal = 1.; alb = mix(vec3(.050, .042, .036), vec3(.285, .260, .232), smoothstep(-.10, 1.05, wax)) * mix(.45, 1.25, sqrt(tl)) * mix(vec3(1), vec3(.63, .80, .74), ramp(1.03, 1.12, tint.g / max(max(tint.r, tint.b), 1e-3)));      // slightly green tints: black-green patina, as on the Thinker
            alb = mix(alb, vec3(.105, .150, .128), run * .30); rough = .53 - .17 * ramp(.2, .9, wax) + .34 * (q.rgh - .5) + .12 * hol + .16 * (1. - sqrt(tl)); }       // where the wax is thick the metal shows through it and mirrors the sky
        if (tint.b > 1.32 * max(tint.r, tint.g)) { alb = tint * vec3(1., 1., .2857) * (.62 + 1.25 * smoothstep(-.10, 1.05, wax)); alb = mix(alb, vec3(.062, .080, .078), run * .30); metal = .45; worn *= .15;
#ifdef INST
            // the wax on her is thin and hard: next to no colour of its own, the sky shines in it and the sun glints (feb21 248 against tour 256)
            if (vUV.x > 44.) { float h; vec3 sl; toolMarks(vL, vLN, vUV.y, length(fwidth(vP)) * .7, h, sl); fur = sl; float k = vUV.y, g = smoothstep(.30, .85, h); alb *= mix(1., .66 + .74 * g, k); rough += (.04 - .16 * g) * k - .07; metal = .66; alb = mix(alb, vec3(dot(alb, vec3(.3, .59, .11))), .50) * 1.62; ao *= mix(1., .72 + .28 * smoothstep(.1, .5, h), k); }
            else if (vUV.x > 6. && vUV.x < 8.) {      // The Thinker: slate black, with scuffed pale crusts in patches on what the rain strikes (February film, 1050 to 1060 s); vUV.y: how much of them
                float s = vnoise(vec2(p.x + p.y, p.z) * 78.) * .55 + vnoise(vec2(p.x - p.y, p.z + p.x) * 150. + 7.) * .45, b = vnoise(vec2(p.x - p.y, p.z) * 17. + 3.); alb = tint * vec3(1., 1., .2857) * (.70 + .85 * smoothstep(-.10, 1.05, wax)); metal = .30; rough = .50 + .26 * (q.rgh - .5) + .10 * hol;
                float k = vUV.y * smoothstep(.62 - .24 * vUV.y, .80 - .24 * vUV.y, s + .30 * (b - .5)) * smoothstep(40., 12., dist) + vUV.y * .22 * smoothstep(12., 40., dist); alb = mix(alb, vec3(.088, .112, .110), k * .8); metal *= 1. - k; rough += .22 * k;
                if (vUV.x > 7.25 && dist < 28.) { float px = length(fwidth(vP)) * .7, e = max(.0025, px), h = tornClay(vP, px); fur = vec3(tornClay(vP + vec3(e, 0., 0.), px) - h, tornClay(vP + vec3(0., e, 0.), px) - h, tornClay(vP + vec3(0., 0., e), px) - h) / e * ramp(28., 14., dist); fur -= gN * dot(fur, gN); alb *= .70 + 22. * h; ao *= .66 + .34 * smoothstep(.002, .010, h); } }
            else if (vUV.x > 9.) { float h; vec3 sl; furrows(vUV, length(fwidth(vP)) * .7, h, sl); fur = sl; float k = vUV.x < 20. ? .74 : vUV.x < 30. ? .62 : .14; alb = mix(alb, dot(alb, vec3(.3, .59, .11)) * vec3(.82, 1.08, .96), .50); alb *= mix(1., .30 + 1.50 * h * h, k); rough += .10 * (1. - h) * k; ao *= mix(1., .55 + .5 * h, k); worn *= h; }
            else if (vUV.x > 4.) {      // Jefferson and Hamilton: near black under an even coat of wax: broad soft lights on what faces the sky, only a breath of the clay's ridges (February film, 1300 to 1350 and 1660 to 1688 s)
                float px = length(fwidth(vP)) * .7, e = max(.0025, px), h = tornClay(vP, px), near = ramp(34., 14., dist); fur = vec3(tornClay(vP + vec3(e, 0., 0.), px) - h, tornClay(vP + vec3(0., e, 0.), px) - h, tornClay(vP + vec3(0., 0., e), px) - h) / e * near * .13 * vUV.y; fur -= gN * dot(fur, gN);
                alb = tint * vec3(.96, .84, .2143) * (.80 + .45 * smoothstep(-.10, 1.05, wax)) * mix(1., .86 + 10. * h, near); metal = .50; rough = .455 + .16 * (q.rgh - .5) + .18 * hol + .07 * q.mot; ao *= mix(1., .85 + .15 * smoothstep(.002, .010, h), near); }
#endif
        }      // strong blue marks a patina painted on the model (Alma Mater, the Scholar's Lion), its own blue is kept there 3.5 times as strong
        if (metal > .5) alb = mix(alb, vec3(.34, .235, .140), worn * .6); nk = .40;                   // brass coming through on the ridges
        if (pol > 0.) { vec3 br = vec3(.282, .181, .091) * tint; float tar = ramp(.62, .30, q.mot + .15 * q.rgh) * .55 + .5 * q.run * steep; bool sheet = tint.g > .90; if (sheet) tar = .30 * smoothstep(.30, .75, big) + .12 * (vnoise(vec2(dot(p, T) * 3.1, p.z * 1.3) + 7.) - .5), br = vec3(.47, .372, .325) * tint * (.80 + .36 * smoothstep(.25, .75, big));      /* a door polished now and then: brass with a light brown film (sept 1640: half as bright as new brass) */ if (pol > .5) { alb = br * (1.12 - .55 * tar); metal = 1.; rough = .27 + .22 * tar + (sheet ? .10 * (vnoise(vec2(dot(p, T) * 60., p.z * 2.)) - .5) : .14 * (q.rgh - .5)); } else alb = mix(alb, br * .5, pol); nk = sheet ? .012 : .10; /* rubbed along its length, never speckled (sept 1640) */ }
        if (tint.g > .985 * tint.r && tint.b < .6 * tint.r) {      // door furniture (src/doorware.h): blue alone says how much hands and shoes have rubbed it, from its brown coat to bright brass
            float x = tint.b / tint.r, w = sat(1. - sqrt(x / (.7 + .3 * sqrt(x * 1.25))) * 2.125), b = smoothstep(.12, .95, w + .10 * (q.mot - .5) + .26 * (big - .5) + .16 * (vnoise(vec2(dot(p, T), dot(p, B)) * 9. + 4.) - .5) - .15 * hol);
            alb = mix(vec3(.058, .042, .029) * (.85 + .3 * q.mot), vec3(.42, .340, .208) * (.93 + .14 * q.mot), b); metal = 1.; rough = mix(.52, .33, b) + .05 * (q.rgh - .5); nk = mix(.07, .03, b);
            // rolled sheet, wiped to and fro for years: fine lines along it, and the short bright scratches of shoes and trolleys
            float near = 1. - smoothstep(1.5, 6., dist), hair = near > 0. ? vnoise(vec2(dot(p, T) * 14., dot(p, B) * 900.)) - .5 : 0., scr = near > 0. ? smoothstep(.80, .90, vnoise(vec2(dot(p, T) * 22. + dot(p, B) * 9., dot(p, B) * 310. - dot(p, T) * 40.))) : 0.;
            alb *= 1. + near * (.10 * hair + .35 * scr * b); rough += near * (.07 * hair - .05 * scr); }
    } else if (IS(VERDI) || IS(COPPERM) || IS(COPPERD)) {
        bool sheet = !IS(VERDI); float g = q.mot, wash = 1.; float brown = 0., tone = 0.; vec2 st = vec2(0);
#ifndef INST
        if (sheet && up > .10 && up < .9875 && abs(T.z) < .001 && B.z > 0.) {                                                       // a slope laid in sheets: 56 cm between the standing seams (or ex[3] cm), cross-locked every 2.4 m
            float P = vE.w > .1 ? vE.w * 2.55 : .56; vec2 r = vec2(dot(vP.xy, T.xy), dot(vP, B)); float c = floor(r.x / P), y = r.y / 2.4 + hash11(c * 1.7 + 3.), k = floor(y); vec2 h = hash22(vec2(c, k) + 61.); tone = (h.x - .5) * seen; vec2 e = vec2(fract(r.x / P), fract(y)) * vec2(P, 2.4), d = min(e, vec2(P, 2.4) - e), fw = vec2(fwidth(r.x), fwidth(r.y)) + 1e-4;
            float lock = clamp((.006 - d.y) / fw.y + .5, 0., 1.) * min(1., .012 / fw.y), foot = exp(-d.x * 28.); vec2 a = vec2(r.x * .625 + h.x * 5., r.y * .33 + h.y * 3.), gx = dFdx(r) * vec2(.625, .33), gy = dFdy(r) * vec2(.625, .33); vec4 s = textureGrad(uAlb, vec3(a, LAY_PAT), gx, gy); float run = sqrt(s.g); g = .5 + (sqrt(s.r) - .5) * .22 + (run - .3) * .30 + tone * .34 + (big - .5) * .16; brown = foot * .16 + lock * .30 + ramp(.35, .0, sqrt(s.r) + .5 * run) * .12; dn += (B * sign(e.y - 1.2) * lock * .5 + T * (h.y - .5) * .05) * seen;
            { vec2 h3 = hash22(vec2(c, k) + 143.); float u = e.x / P - .5, w = (e.y / 2.4 - .5) * 6.283 * (1.2 + 1.6 * h3.x) + h3.y * 6.283, can = (.018 + .060 * h3.y * h3.y) * seen;      // the sheets buckle between the seams: pillows that change side along the slope, some flat, some badly dented
              dn += T * can * (-5. * u) * (.45 + .55 * sin(w)) * (1. - 4. * u * u) + B * can * .55 * cos(w) * (1. - 4. * u * u); if (h3.x > .990) { brown = max(brown, .20); tone -= .12; } }      // here and there a sheet laid later, not yet as green
        } else
#endif
        { float run = q.run * steep; g = q.mot * (sheet ? .55 : .85) + (sheet ? .16 : 0.) + run * .34 + (big - .5) * .45 + .16 * up; brown = ramp(.62, .95, 1. - q.mot + .25 * (1. - run) - .22 * big) * (sheet ? .30 : .55); }
        float shel = ramp(-.10, sheet ? -.75 : -.50, up); brown = max(brown, shel * .85);                          // rain never reaches the undersides: they stay brown
        if (sheet) { alb = up > .10 ? mix(vec3(.152, .250, .216), vec3(.202, .320, .283), smoothstep(.10, .90, g)) : mix(vec3(.150, .245, .202), vec3(.280, .430, .358), smoothstep(.12, 1., g)); alb = mix(alb, vec3(.070, .062, .046), sat(brown));      // slopes are washed even and pale (drone film, Dec 2022: 2 to 5 % from place to place); upright work stays greener
              if (IS(COPPERD)) alb = mix(vec3(.058, .050, .041), vec3(.092, .094, .086), smoothstep(.30, 1.25, g)) * 1.1; rough = .74 + .16 * (q.rgh - .5) - .10 * brown; alb *= tint * (IS(COPPERM) ? (up > .10 ? vec3(.98, .88, .90) : vec3(1.05, .82, .96)) : vec3(1));      // the roofs of 1896 to 1926 are greyer than fresh verdigris: 12 halls from two drones, the snow and two telephones agree
              if (abs(vE.y - .784) < .006) alb *= up > .10 ? vec3(1.62, 1.50, 1.40) : vec3(1.42, 1.24, 1.24); }      // ex[1] = 200, no other value (255 is every tinted instance): old sheet that has washed almost white (Dodge)
        else { hol = ramp(.36, .05, vE.z); float half_ = ramp(.80, .40, tl), m = g + .06 + .22 * up - .55 * hol + half_ * (.42 * ramp(.12, .50, vE.z) + .30 * edge - .16);                    // half_: a dark tint is a bronze only half gone green, olive on the high parts and brown below
               alb = mix(vec3(.082, .074, .060), mix(vec3(.104, .206, .178), vec3(.160, .163, .126), half_), smoothstep(.10, .48, m)); alb = mix(alb, mix(vec3(.205, .375, .325), mix(vec3(.335, .350, .250), vec3(.265, .385, .335), smoothstep(.42, .62, big + .25 * up)), half_), smoothstep(.48, 1.08, m)); alb = mix(alb, mix(vec3(.058, .066, .052), vec3(.032, .029, .023), half_), sat(hol * .48 + shel * mix(.85, .40, half_))); alb = mix(alb, vec3(.075, .066, .048), brown * mix(.24, .5, half_)); alb *= mix(sqrt(tint), vec3(1), .5 * sat(up * 1.5 - .3) * (1. - .6 * half_));       // a dark tint = patina that has grown less; flats are washed pale all the same
               rough = .76 + .22 * (q.rgh - .5) + .08 * hol; ao = max(pow(ao, .65), .36 - .08 * half_); }
        nk = sheet ? .8 : .5;
    } else if (IS(IRONM)) {                                                                       // many coats of black paint over cast iron
        bool post = tint.b < .985 * tint.r && tint.b > .90 * tint.r;       // the lamp posts (a little less blue): coats of cool black that flake only at the foot, grey dust
        alb = vec3(.0094, .0099, .0118) * tint * (.8 + .4 * q.mot); float dust = sat(up * 1.6 - .35) * (.30 + .7 * q.mot) + .10 * hol; alb = mix(alb, vec3(.094, .098, .098), dust * .13);
        float ch = q.flk - .22 * kept - (post ? .38 - .28 * ramp(.25, .02, p.z) : 0.) + .20 * (big - .5) + (post ? .10 : .20) * edge + .06 * hol, rust = smoothstep(.70, .73, ch), halo = smoothstep(.57, .72, ch);       // kept: some posts were painted lately
        alb = mix(alb, vec3(.045, .028, .020), halo * .30); alb = mix(alb, mix(vec3(.060, .029, .017), vec3(.112, .056, .029), q.mot), rust);
        alb = mix(alb, vec3(.044, .043, .040), q.run * steep * (post ? .12 : .07));
        if (!post) { float bleed = steep * smoothstep(.30, .85, q.run) * smoothstep(.46, .74, big + .30 * hol + .12 * kept); alb = mix(alb, vec3(.092, .048, .026), bleed * .24);      // rust that the rain has drawn down from the joints
            float bare = edge * smoothstep(.40, .66, q.flk + .25 * (q.mot - .5)) * (1. - rust); alb = mix(alb, mix(vec3(.105, .098, .092), vec3(.118, .066, .038), smoothstep(.45, .75, q.mot)), bare * .75); }      // arrises where bolts and bicycles have knocked the paint off, grey primer or fresh rust
        rough = (post ? .31 : .54 + .06 * q.run * steep) + (post ? .24 : .08) * (q.rgh - .5) + .26 * dust + .34 * rust + .08 * (big - .5); nk = (post ? .10 : .05) + .7 * halo; ao *= 1. - .25 * (halo - rust);      /* gates and fences: dull paint, evenly so, or a low sun draws pale scuffs on every flat pillar */
        float rub = ramp(.80, .30, tint.b / max(tint.r, 1e-3));      // a tint gone brown marks where iron rubs on iron, a link in its neighbour or a lock on its ring: no paint there, dark steel with rust round it
        if (rub > 0.) { float w = sat(rub * 1.2 + 1.1 * (q.mot - .60)), st = smoothstep(.55, .95, w); alb = mix(alb, vec3(.085, .047, .029), smoothstep(.10, .55, w) * (1. - st)); alb = mix(alb, vec3(.150, .146, .142), st); metal = st; rough = mix(rough, .42 + .2 * (q.rgh - .5), st); }
        float chalk = (1. - .5 * kept) * (1. - rust) * (post ? .25 + .75 * smoothstep(.5, 1.3, p.z) : 0.) * (.65 + .5 * big) * (1. - .5 * sat(up)); alb = mix(alb, vec3(.0185, .0164, .0150) * min(tint, vec3(1.2)), .6 * chalk); rough = mix(rough, .78, sat(1.1 * chalk));      // old paint goes dull and brown where nobody leans on it; foot and ledges are rubbed bright (autumn film 164, 1462)
        if (UPTO(5.)) { vec3 sag = vec3(0.); float r0 = rough, w = post ? 1. : .45; vec3 a0 = alb; ironUsed(p, n, p.z, kept, dist, alb, rough, sag); alb = mix(a0, alb, w); rough = mix(r0, rough, w); dn = (dn * nk + sag * w) / nk;      /* gates and fences carry their own chips and rust runs already */ }
    } else if (IS(SASHM) || IS(PAINTM)) {                                                      // window frames, doors, panels: aged paint, washed by rain, dirt where it settles
        alb = base * tint; float lightp = ramp(.02, .25, tl), dirt = q.run * steep * (.06 + .30 * big) + ramp(.55, .10, q.mot) * .16 + .30 * hol; if (IS(PAINTM)) { float k = ramp(.040, .018, tl); alb = mix(alb, tl * .72 * vec3(1.03, 1., .955), .6 * k); ao *= 1. - .48 * k; }      /* black paint is black, not slate: the blue in it came from tints picked off photographs of shaded doors */
#ifdef INST
        if (vI.y > .05) dirt += .30 * ramp(.10, .0, abs(vL.z) > vI.y - .12 && vL.z < 0. ? vL.z + vI.y : 1.) + .22 * ramp(.05, .0, vI.x - abs(vL.x));      // it gathers on the bottom rail and against the reveal
#endif
        alb = mix(alb, alb * vec3(.52, .49, .44), sat(dirt) * (.35 + .65 * lightp)); alb = mix(alb, vec3(.12, .113, .10), (1. - lightp) * sat(sat(up * 1.4 - .3) * .5 + .05 * q.mot) * (1. - step(.99, vE.w) * step(vE.z, .002)));      /* no street dust on a lobby's floor behind glass */ alb *= .95 + .10 * big;
        rough = (IS(SASHM) ? .50 : .46) + .26 * (q.rgh - .5) + .14 * sat(dirt); nk = .06;
    } else if (IS(ALUM)) { alb = base * tint; float d = q.run * steep * .35 + ramp(.45, .1, q.mot) * .25; alb *= 1. - .30 * d; rough = mr.x + .10 * (q.rgh - .5) + .16 * d + .05 * (q.mot - .5); metal = tint.r > tint.b * 2. ? .40 : 1.; /* satin brass gone dull: as a mirror it was black under a grey sky, in life it stays gold (10 December 2026) */ nk = .07;
        float br = ramp(.50, .36, tint.b / max(tint.r, 1e-3));      // brass out of doors: brown where nobody touches it, rubbed bright along the top of the rail where every hand slides
        if (br > 0.) { float hand = sat(up * 1.7 - .25), tar = br * (.45 + .55 * ramp(.72, .30, q.mot + .30 * (big - .5) - .12 * q.run * steep)) * (1. - .85 * hand); alb = mix(alb, alb * vec3(.42, .36, .29), tar); rough = mix(rough + .16 * tar, .20 + .16 * (q.rgh - .5) + .10 * ramp(.5, .2, q.mot), br * hand * .75); } }
    else if (IS(CHROME)) { alb = base * tint; rough = mr.x + .10 * ramp(.6, .2, q.mot) + .05 * q.run; metal = 1.; nk = .06; }
    else { alb = mix(vec3(.022), vec3(.085, .079, .070), .10 + .45 * q.mot * q.mot + .2 * sat(up)) * mix(1., tl, .5); rough = .82 + .2 * (q.rgh - .5); nk = .5; }      // tyres and cable: grey with road dust
#ifdef INST
    if ((IS(PAINTM) || IS(ALUM)) && dist < 24. && abs(n.z) < .5) {      // dents in sheet metal: boxes, cabinets, doors, bins, mostly low down where carts and feet reach
        bool sx = abs(n.x) > abs(n.y); vec2 q = sx ? p.yz : p.xz, c = floor(q / .42), h = hash22(c + floor(off.xy * 13.) + (sx ? 71. : 9.) + sign(sx ? n.x : n.y) * 5.); if (h.x < .16) { vec2 h2 = hash22(c * 1.9 + h * 30.), r = q - (c + .25 + .5 * h2) * .42; r = mat2(.8, .6, -.6, .8) * r * vec2(1., 1.7); float R = .030 + .070 * h.y * h.y, g = exp(-dot(r, r) / (R * R)); vec2 s = r / R * g * (.10 + .10 * h2.x); dn += sx ? vec3(0., s) : vec3(s.x, 0., s.y); }
    }
    dn = vec3(dn.x * vYaw.x - dn.y * vYaw.y, dn.x * vYaw.y + dn.y * vYaw.x, dn.z);
#endif
    dn -= gN * dot(dn, gN); N = normalize(gN + dn * nk * ramp(26., 6., dist) - fur); rough = clamp(rough, .05, 1.);
}
