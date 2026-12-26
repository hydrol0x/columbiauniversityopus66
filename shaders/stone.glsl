// Cut stone laid in long slabs: steps, copings, kerbs.
// Slabs end to end along u (metres), about Lm long, their ends wandering: number of the slab, signed distance to its nearer end.
vec2 slabAt(float u, float row, float Lm) {
    float x = u / Lm + 7.3 * hash11(row * 1.7 + .5), i = floor(x), a = i + .44 * (hash12(vec2(i, row)) - .5), b = i + 1. + .44 * (hash12(vec2(i + 1., row)) - .5);
    if (x < a) { b = a; i -= 1.; a = i + .44 * (hash12(vec2(i, row)) - .5); } else if (x > b) { a = b; i += 1.; b = i + 1. + .44 * (hash12(vec2(i + 1., row)) - .5); }
    return vec2(i, (x - a < b - x ? x - a : x - b) * Lm);
}
// a joint w metres wide at the slab's end, k = how open and dirty it is: grime in it and a halo beside it, arrises rounded off; e = size of a pixel along u
float slabJoint(float d, float w, float e, float k, vec3 T, inout vec3 alb, inout vec3 N) {
    float a = abs(d), j = clamp((w * .5 - a) / e + .5, 0., 1.) * min(w / e, 1.); alb *= 1. - .15 * k * exp(-a * 34.); alb = mix(alb, vec3(.074, .068, .058), .85 * k * j); N = normalize(N + T * (sign(d) * -.5 * smoothstep(.012, .003, a) * step(e, .010))); return j;
}
// Steps, landings and borders built block by block (src/stonework.cpp). uv.x = 8 * number of the block + 1 + metres from its left end, uv.y = metres from the
// nosing (tread above zero, riser below); ex: length / 5.1, depth of the tread / 2.04, -, stains and height of the riser. Stains lie in the world, so that they
// run on over neighbouring blocks and up several steps. e = size of a pixel along u and v, P = the point.
void stepStone(vec2 uv, vec4 ex, vec2 e, vec3 T, vec3 P, inout vec3 alb, inout float rough, inout vec3 N, inout float ao, bool riser, bool pink) {
    float id = floor(uv.x / 8.), s = uv.x - id * 8. - 1., len = ex.x * 5.1, run = ex.y * 2.04, q = floor(ex.w * 255. + .5), hi = floor(q / 16.), lo = q - hi * 16., st = floor(hi * .5) / 7., rise = .10 + .005 * lo, v = uv.y, m = max(e.x, e.y); bool slab = lo > 14.5, cem = mod(hi, 2.) > .5, coarse = slab && hi > 13.5; if (coarse) st = .38;
    vec2 p = abs(T.x) > abs(T.y) ? P.xy : P.yx; float f1 = clamp(1.6 - m * 45., 0., 1.), f2 = clamp(1.6 - m * 130., 0., 1.), z = riser ? v : 0.; if (!riser) p += vec2(P.z, -P.z);      /* the rounded ends and arrises go down: without the height the grain would run into stripes there */
    float n1 = vnoise(p * vec2(1.7, 2.9) + (cem || slab ? id * .37 : riser ? id * .06 : 0.)), n2 = mix(.5, vnoise(vec2(p.x * 7., (p.y + z) * 9.) + id), f1), n3 = mix(.5, vnoise(vec2(p.x * 26., (p.y + z) * 21.)), f2);
    float big = vnoise(p * vec2(.43, .85) + 3.) * .50 + vnoise(p * vec2(1.15, 2.9) + 17.) * .32 + mix(.5, vnoise(vec2(p.x * 4.3, (p.y + z * 2.) * 5.) + 31.), f1) * .18, rust = mix(1.15 * smoothstep(.30, .85, vnoise(p * vec2(.23, .31) + 60.)) * mix(.55, st, .4), st, .15) * smoothstep(.49, .67, big);      // stains belong to the flight, not to single blocks
    alb *= vec3(1.01, .99, .975);
    // a flight worn by feet (all but the blocks set in cement): the tread polished grey in long clouds, darkest behind its nosing, pale dust at its back; the riser pale, rough, pitted
    bool low = !pink && !cem && st > .4 && st < .5; float worn = cem ? 0. : pink ? .55 : 1., f3 = clamp(1.6 - m * 260., 0., 1.);
    float cl = vnoise(vec2(p.x * .9 + id * 2.3, (p.y + z) * 3.7 + n1)) * .46 + vnoise(vec2(p.x * 2.7 + id, (p.y + z) * 9.)) * .32 + mix(.5, vnoise(vec2(p.x * 9., (p.y + z) * 31.) + 5.), f1) * .22, pit = 0.; { vec2 g = mat2(.83, .56, -.56, .83) * vec2(p.x, p.y + z); pit = mix(.5, vnoise(g * 210.), f3) * .45 + mix(.5, vnoise(g.yx * 97. + 3.), f3) * .35 + mix(.5, vnoise(g * 41. + 9.), f2) * .20; }
    // a tread is one stone with its neighbours: clouds run on over the joints; the plain difference from one tread to the next is its slope from grey behind the nosing to pale dust at the foot of the next riser (sept 1740, 1766)
    if (!riser && !slab && !cem) cl = vnoise(p * vec2(1.05, 1.5) + 9.) * .36 + vnoise(p * vec2(3.1, 3.9) + 2.) * .34 + mix(.5, vnoise(p * vec2(11., 13.) + 5.), f1) * .30;
    if (!riser && !slab && !cem && !low && !pink) { float c = vnoise(p * vec2(1.6, 2.3) + 41.) * .6 + vnoise(p * vec2(5.3, 6.1) + 13.) * .4; alb *= mix(vec3(1.05, .985, .94), vec3(.95, 1.0, 1.045), smoothstep(.28, .72, c)); }      // rosy tan and grey-white in clouds of half a metre (sept 50, 64)
    if (riser) {                                            // rust and soil in patches several steps high, pits and short runs from the nosing down, a paler arris, black dirt in the ragged bed joint at the foot
        float r = mix(.5, vnoise(vec2(p.x * 19., v * 3. + id)), f1), r2 = mix(.5, vnoise(vec2(p.x * 58., v * 24. + id)), f2), d = max(v + rise, 0.), k = hash12(vec2(id, 7.)), h = .002 + .013 * k * (1. - .6 * worn) * mix(.4, vnoise(vec2(p.x * 8. + 5., id)), f1);
        rust *= low ? .35 : 1.; alb *= (pink ? vec3(.93, .86, .93) : cem ? vec3(.98, .97, .955) : low ? vec3(1.16, 1.15, 1.20) : vec3(1.09, 1.01, .97)) * mix(vec3(1.03), vec3(.60, .50, .41), rust); alb *= 1. - worn * f2 * (.34 * smoothstep(.58, .74, pit) - .10 * smoothstep(.42, .28, pit)); alb *= 1.08 - .24 * (1. - .6 * worn) * smoothstep(.40, .76, r * .34 + r2 * .46 + n2 * .20) * (.6 + .4 * smoothstep(0., -.10, v)) - (pink ? .12 : .20) * smoothstep(.58, .86, n3); alb *= .86 + .28 * n1; alb *= 1. + .28 * (1. - worn) * exp(v * 60.) * (.3 + n1); alb *= mix(vec3(1.), vec3(.70, .69, .72), worn * .7 * smoothstep(-.030, .0, v + .016 * (n2 - .5)) * smoothstep(.30, .60, cl + .1));
        alb *= 1. - .24 * exp(-d * 42.) * (.4 + n2); alb = mix(alb, vec3(.030, .027, .023), (.20 + .65 * k * k) * smoothstep(h + e.y, h - e.y * .5, d) * min(1., h * 1.6 / e.y)); rough = min(1., rough + .05);
        if (cem) { float u = vnoise(vec2(p.x * 2.7, id)), t = .011 + .014 * r; alb = mix(alb, u > .78 ? vec3(.022, .018, .017) : vec3(.165, .160, .165) * (.7 + .5 * n3), smoothstep(t + e.y, t - e.y, d)); }      // cement under the blocks, fallen out here and there
    } else {
        float b = slab ? 9. : max(run - v, 0.), t = v / max(run, .1), w = slab ? 0. : exp(-max(v, 0.) * 11.) * (.55 + .9 * n1), a = slab ? .5 : .25 + .75 * smoothstep(.05, .75, t), y = smoothstep(.40, .78, vnoise(vec2(p.x * .9 + 5., p.y * 1.7)) * .5 + n1 * .25 + n2 * .25) * (slab ? .6 : smoothstep(.05, .5, t));
        alb *= .90 + .16 * n1 + .16 * (n2 - .5) + .12 * (n3 - .5); alb *= mix(vec3(1.05, 1.045, 1.04), vec3(.86, .82, .755), y * min(.45 + st, 1.2)); alb *= mix(vec3(1), vec3(.62, .52, .43), rust * a); alb *= mix(vec3(1.), pink ? vec3(1.20, 1.18, 1.04) : vec3(1.16, 1.14, 1.05), w * (1. - worn)); alb *= mix(low ? vec3(1.13, 1.13, 1.14) : vec3(1.10, 1.09, 1.07), low ? vec3(.65, .65, .675) : vec3(.70, .685, .70), slab ? 0. : worn * clamp((1. - smoothstep(.10, 1.02, t)) * .92 + (cl - .46) * 1.1 + .02, 0., 1.)) * (1. + (slab ? 0. : .10) * worn * exp(-b * 22.)) * (1. - worn * f2 * .16 * smoothstep(.62, .76, pit)); rough *= 1. - .12 * w; if (coarse) { float g = vnoise(mat2(.8, .6, -.6, .8) * p * 165.) * .6 + vnoise(p * 370. + 9.) * .4, f = clamp(1.6 - m * 190., 0., 1.); alb *= mix(1., .52 + .94 * smoothstep(.22, .72, g), f) * vec3(.94, .965, 1.02); }      // the front of the tread worn pale, rust and dirt kept at the back
        alb *= 1. - (1. - .8 * worn) * (.14 + .34 * n2) * exp(-b * 20.); alb = mix(alb, vec3(.035, .031, .026), .75 * smoothstep(.011 + e.y, .003 - e.y * .3, b) * min(1., .012 / e.y)); ao *= 1. - .25 * exp(-b * 26.);
        if (slab) { float c = length(vec2((s - len * .5) / (len * .36), (v - run * .52) / (run * .34))) + .9 * (n1 - .5) + .3 * (n2 - .5); alb *= mix(vec3(1), cem ? vec3(.62, .53, .44) : vec3(.80, .64, .47), (st > .4 ? 1. : st) * step(.5, run) * smoothstep(1., .15, c) * (.35 + .65 * hash12(vec2(id, 91.)))); }      // puddles dry in the hollow of each slab
        alb *= 1. - .42 * spots(p, .43, .006, .017, .42, m) - .22 * spots(p + 7.7, .9, .012, .05, .45, m) - .20 * f2 * spots(p + 3.1, .11, .002, .005, .55, m);
    }
    // ends of the block: each side paints its own half of the joint, a little crooked, dark or silted up, with a halo of grime; a chipped or worn arris
    float right = step(len * .5, s), h = hash12(vec2(id, right + 40.)), g = hash12(vec2(id, right + 60.)), d = min(s, len - s) + (mix(.5, vnoise(vec2(v * 21. + id * 3.7, right * 9.)), f1) - .5) * .007; if (slab) d = min(d, min(v, run - v) + (n2 - .5) * .005);
    float hw = cem ? .006 : mix(.0018, .0048, h * h) * (riser ? 1.3 : 1.) * (1. - .4 * worn), j = clamp((hw - d) / e.x + .5, 0., 1.) * min(hw * 2. / e.x, 1.); alb *= 1. - (.08 + .22 * g) * (1. - .6 * worn) * exp(-max(d, 0.) * 38.); alb = mix(alb, cem ? vec3(.165, .160, .165) : low ? vec3(.30, .30, .305) : h > .4 && g > mix(.15, .70, smoothstep(.30, .40, st)) ? vec3(.24, .20, .165) : pink ? vec3(.085, .062, .054) : vec3(.034, .031, .027), .92 * j); rough = min(1., rough + .1 * j); ao *= 1. - .3 * j;
    if (!slab) { float bite = smoothstep(.74, .90, mix(.5, vnoise(vec2(p.x * 24., id)), f1) * .8 + n3 * .2) * smoothstep(.40, .8, n1); alb *= 1. - .30 * bite * smoothstep(.016, .004, abs(v + .003)); }
}
// Granite that is not laid block by block (cheek walls, plinths, kerb walls, plain steps) has stood a hundred years as well: brown-grey clouds a hand to a metre wide, runs on upright faces, pits within three metres (autumn film 126, 128, 404, 414). Mean tone kept.
void agedGranite(vec3 P, vec3 gN, vec3 T, float dist, float k, inout vec3 alb, inout float rough, inout vec3 N) {
#if TIER < 1
    return;
#endif
   k *= smoothstep(26., 14., dist) * (abs(gN.z) < .6 ? 1. - smoothstep(.2, .6, length(fwidth(gN.xy)) / (length(fwidth(P)) + 1e-5)) /* round bases have their own */ : .35 /* floors are walked clean */); if (k <= 0.) return; bool wall = abs(gN.z) < .6; vec2 q = wall ? vec2(dot(P.xy, vec2(-gN.y, gN.x)), P.z) + floor(gN.xy * 3. + .5) * 7.3 : P.xy;
    float a = vnoise(q * vec2(.9, 1.5) + 11.) * .46 + vnoise(q * vec2(2.7, 3.9) + 3.) * .32 + vnoise(q * vec2(9.7, 11.)) * .22, r = wall ? smoothstep(.52, .86, vnoise(vec2(q.x * 7.3, q.y * .7)) * .6 + vnoise(vec2(q.x * 23., q.y * 1.3)) * .4) : 0.;
    vec3 m = mix(vec3(1.115, 1.12, 1.13), vec3(.86, .815, .745), smoothstep(.33, .67, a)) * (1. - r * vec3(.20, .205, .21)); alb *= mix(vec3(1.), m * 1.03, k);
    float f = k * smoothstep(3.2, 1.8, dist); if (f > 0.) { float p = vnoise(q * 190.) * .5 + vnoise(q.yx * 83. + 3.) * .5; alb *= 1. - f * (.26 * smoothstep(.60, .78, p) - .05); rough = min(1., rough + .04 * f); }
}
#ifdef INST
// The 1885 sundial (tools/cook_sundial.py). p: metres from its axis, z from the top of its block. Weather follows the shape: the tops washed pale and grey, the sides brown and soiled, dark round the worn rim,
// green runs under the bronzes, dust on the ledges of the panels. vE.w: stone, green bronze, dark plate, mortar in steps of a third; vC: colour of the metal.
void sundial(vec4 m0, float inv, vec3 tint, vec3 gN, float dist, inout vec3 alb, inout vec3 N, inout float rough, inout float ao) {
    vec3 p = vL, n = normalize(vLN); float r = length(p.xy), px = dist / (min(uProj[1][1], 1.664) * PIXH * .5), fine = clamp(1.4 - px * 260., 0., 1.); int kind = int(vE.w * 3. + .5); vec2 er = p.xy / max(r, 1e-3), et = vec2(-er.y, er.x); bool up = n.z > .72, block = !up && (p.z < -.001 || max(abs(p.x), abs(p.y + .05)) > 1.835);
    float cut = r > 1.3 ? 2.74889357 : 3.01069296, th = atan(p.y, p.x); th += th > cut ? -6.28318531 : 0.; vec2 w = up ? p.xy : vec2(block ? dot(p.xy, vec2(-n.y, n.x)) + n.x * 3.3 : th * (r > 1.3 ? 1.83 : 1.22), p.z);      // the surface unrolled; the cut lies in a joint of the ring, at the edge of a panel of the drum
    float n1 = vnoise(w * 1.9 + 7.), n2 = vnoise(w * 6.7 + 19.), n3 = vnoise(w * 23. + 3.), n4 = mix(.5, vnoise(w * 71.), fine);
    if (kind == 1) { float m1 = vnoise(p.xy * 150. + p.z * vec2(131., 170.)), m2 = vnoise(p.xy * 55. + p.z * vec2(61., -47.)); alb = tint * (.48 + .19 * m2 + .16 * mix(.5, m1, fine)); alb = mix(alb, alb * vec3(.50, .55, .52), smoothstep(.50, .74, m2 * .6 + m1 * .4) * .62); rough = .74 + .18 * m2; N = normalize(gN + (m1 - .5) * .16 * fine * vec3(et * vYaw.x, .6)); return; }
    if (kind == 2) {                                       // the noon plates: brown-grey, dull, greener to the edges, their curves all but worn away
        float e = min(r - .772, 1.063 - r), ln = 0., w = max(.0012, px); for (int k = 0; k < 5; k++) { float a = .800 + .052 * float(k), d = abs(length(p.xy - vec2(.0, .035 * float(k - 2))) - a); ln = max(ln, clamp((.0011 - d) / w + .5, 0., 1.) * min(1., .0022 / w)); }
        alb = tint * mix(vec3(.34, .35, .36), vec3(.52, .52, .51), n1 * .4 + n2 * .35 + n3 * .25); alb = mix(alb, vec3(.075, .125, .10), smoothstep(.030, .0, e + .035 * (n2 - .5)) * .30 * step(.09, tint.r)); alb = mix(alb, vec3(.170, .175, .160), .55 * ln * smoothstep(.35, .55, n2)) * (.88 + .24 * n4); alb *= 1. - .3 * smoothstep(.62, .8, n2) * step(.09, tint.r); rough = .70 + .18 * n3; return; }
    if (kind == 3) { alb = tint * (.30 + .30 * n3 + .22 * n4) * vec3(.98, 1., 1.02); rough = .95; N = normalize(gN + vec3(n3 - .5, n4 - .5, 0.) * .4); return; }
    // the grain, laid out flat on the tops and unrolled on the sides
    vec3 dx = dFdx(p), dy = dFdy(p); vec2 q, qx, qy, t2 = block ? vec2(-n.y, n.x) : et; if (up) { q = p.xy; qx = dx.xy; qy = dy.xy; } else { q = w; qx = vec2(dot(dx.xy, t2), dx.z); qy = vec2(dot(dy.xy, t2), dy.z); }
    float az = atan(p.y, p.x) * 1.27323954 - .5, id = 0., jd = 9., J = .0030; vec2 jn = er; bool drum = r < 1.235 && p.z > .2; vec2 h = vec2(.5);
    if (drum && up) {                                      // the middle: a disc in a ring of eight stones
        float seg = floor(az), a = (fract(az) - .5), da = (.5 - abs(a)) * .78539816 * r; if (r < .518) { bool in1 = r < .255; id = in1 ? 30. : 10. + seg; float d1 = in1 ? .255 - r : min(r - .255, .518 - r); jd = in1 ? d1 : min(d1, da); jn = !in1 && da < d1 ? et * sign(a) : er * (in1 || .518 - r < r - .255 ? 1. : -1.); h = hash22(vec2(id, 3.)); } else jd = r - .518, jn = -er;
    } else if (!drum && !block && r < 1.84) h = hash22(vec2(floor(az), 9.)); else if (up) h = vec2(.4, .3);
    q += h * 7.; q *= inv; qx *= inv; qy *= inv; mat2 rm = mat2(.62, .785, -.785, .62) * 1.43; vec3 mean = textureLod(uAlb, vec3(q, m0.w), 10.).rgb, g = textureGrad(uAlb, vec3(q, m0.w), qx, qy).rgb / mean * textureGrad(uAlb, vec3(rm * q + .37, m0.w), rm * qx, rm * qy).rgb / mean; vec4 nt = nrmG(vec3(q, m0.w), qx, qy);      // two sheets of crystals over each other: close grain, no lone flecks
    float lum = dot(g, vec3(.3, .59, .11)); vec3 side = mix(vec3(.130, .083, .070), vec3(.136, .079, .070), smoothstep(.35, .65, n3 * .45 + n2 * .55)) * pow(max(g, vec3(.26)), vec3(.78)), pale = mix(vec3(.134, .110, .098), vec3(.147, .108, .097), smoothstep(.35, .65, n2 * .5 + n1 * .5)) * mix(vec3(1.), g, .36);      // as dark as in the owner's film (22, 1858): half as light as the paving's sills
    float n5 = vnoise(w * 230. + 5.) * .55 + vnoise(w * 97. + 9.) * .45; side = mix(side, vec3(.268, .180, .156), fine * .55 * smoothstep(.56, .74, n5)) * (1. - .13 * fine); side *= block ? .74 + .28 * n2 + .22 * n3 : .60 + .44 * n2 + .36 * n3; side *= 1. - .22 * smoothstep(.55, .80, n1 * .6 + n2 * .4);       // rosy and tan clouds, darker ones over them
    float run = vnoise(vec2(w.x * 31., w.y * 2.)) * .5 + vnoise(vec2(w.x * 11. + 3., w.y * .7)) * .5, bump = .75;
    if (up) {
        float rim = r - .010 * (n2 - .5) - .012 * (n3 - .5); vec3 a = pale * mix(vec3(.92, .91, .90), vec3(1.07, 1.07, 1.06), h.x); a *= mix(vec3(1.02), vec3(.83, .81, .785), smoothstep(.36, .72, n1 * .35 + n2 * .35 + n3 * .30));
        if (drum) {
            if (r < .518) a = vec3(.182, .106, .088) * mix(vec3(1.), g, .95) * mix(vec3(.90, .91, .92), vec3(1.10, 1.09, 1.07), h.x) * mix(1.04, .90, n2);
            a *= 1. - .20 * smoothstep(.58, .76, n2 * .7 + n3 * .3) * smoothstep(.95, 1.12, r); a = mix(a, side * 1.12, .80 * smoothstep(1.196, 1.214, rim)); rough *= 1. - .16 * smoothstep(1.0, 1.15, r); bump = .5;
        } else if (r < 1.84) { a *= vec3(.76, .76, .79); a *= 1. - .34 * smoothstep(1.36, 1.22, r + .10 * (n2 - .5)); a = mix(a, side * 1.05, .70 * smoothstep(1.805, 1.824, rim)); a *= 1. - .22 * smoothstep(.60, .75, n2); }
        else { a *= vec3(.80, .785, .77); a *= 1. - .35 * smoothstep(1.98, 1.84, r + .06 * (n2 - .5)); }
        a *= 1. - .30 * spots(p.xy, .23, .005, .014, .5, px); a = mix(a, vec3(.20, .205, .18), .26 * spots(p.xy + 3.3, .13, .002, .008, .25, px)); alb = a;
        if (jd < 1.) { float j = clamp((J - jd) / px + .5, 0., 1.) * min(1., 2. * J / px); alb *= 1. - .22 * exp(-jd * 60.); alb = mix(alb, vec3(.085, .070, .066) * (.7 + .8 * n3), .85 * j); N = normalize(N + vec3(jn * -.4 * smoothstep(.012, .004, jd) * step(px, .006), 0.)); ao *= 1. - .35 * j; }
    } else {
        alb = side * (.96 + .22 * run) * vec3(1., .975, 1.02); float z = p.z;
        if (drum) {
            alb = mix(alb, alb * vec3(1.34, 1.40, 1.26), smoothstep(.70, .97, dot(er, vec2(.54, .84))) * smoothstep(.25, .60, n1 * .5 + n2 * .5));      // olive to the north-east
            alb *= 1. - .34 * smoothstep(.550, .592, z + .02 * (n2 - .5)); float k = fract((atan(p.y, p.x) - 1.57079633) * 1.90985932 + .5) - .5, u = abs(k) * .52359878 * 1.22, wash = smoothstep(.075, .02, u + .03 * (run - .5)) * smoothstep(.22, .33, z) * smoothstep(.40, .33, z); alb = mix(alb, alb * vec3(.66, .92, .78), wash * (.4 + .6 * run));       // what the reliefs shed
            alb *= 1. - .18 * smoothstep(.29, .23, z + .03 * (n3 - .5)); alb = mix(alb, vec3(.19, .162, .142), .70 * smoothstep(.35, .62, n.z) * smoothstep(.30, .52, n3 * .6 + n4 * .4) * step(z, .34)); alb = mix(alb, pale * .66, .75 * smoothstep(.12, .4, abs(dot(normalize(n.xy + 1e-5), et))) * smoothstep(.25, .5, n2 * .4 + n3 * .6) * step(.317, z) * step(z, .565)); alb *= 1. - .45 * step(.545, z) * smoothstep(-.35, -.62, n.z);
            alb = mix(alb, mix(side, pale * .8, .22) * 1.12, smoothstep(.25, .6, n.z) * step(.58, z));
        } else if (!block) { alb *= vec3(1.36, 1.33, 1.38) * mix(.88, 1.12, h.y); alb *= 1. - .28 * smoothstep(.07, .0, z + .05 * (n2 - .5)); alb = mix(alb, side * 1.15, smoothstep(.3, .7, n.z)); }
        else { alb *= vec3(1.18, 1.16, 1.14); alb *= 1. - .16 * smoothstep(.45, .75, run * .55 + n1 * .45) * smoothstep(-.02, -.10, z); alb = mix(alb, alb * vec3(.84, .97, .90), .6 * smoothstep(.45, .70, run) * smoothstep(-.08, -.16, z) * step(n.y, -.5) * step(abs(p.x), 1.0) * step(-.5, z)); alb *= 1. - .35 * smoothstep(-.42, -.62, z + .06 * (n2 - .5)); alb = mix(alb, pale * .8, .5 * smoothstep(.3, .7, n.z)); }
    }
    alb *= 1. - .10 * (1. - min(1., lum)); vec2 b = (nt.xy * 2. - 1.) * bump; vec3 T = up ? vec3(vYaw.x, vYaw.y, 0.) : vec3(t2.x * vYaw.x - t2.y * vYaw.y, t2.x * vYaw.y + t2.y * vYaw.x, 0.), B = cross(gN, T); N = normalize(N * 1. + (T * b.x + B * b.y) - (N - gN) * step(9., jd)); rough = sat(nt.b * (up ? 1. : 1.05));
}
#endif
