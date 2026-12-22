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
// Steps of Low Library and the other flights. uv: metres along the step, and across it (0 at the nosing, tread above, riser below); vE: step number, run in metres.
void stepStone(vec2 uv, vec2 sl, float row, float run, vec2 e, vec3 T, inout vec3 alb, inout float rough, inout vec3 N, inout float ao, bool riser) {
    vec2 id = vec2(sl.x, row), h = hash22(id + 71.), g = hash22(id * 1.3 + 9.); float v = uv.y, m = max(e.x, e.y), fine = clamp(1.6 - m * 45., 0., 1.);
    float n1 = vnoise(vec2(uv.x * 1.7 + row * 3.1, v * 2.6 + row)), n2 = mix(.5, vnoise(vec2(uv.x * 7. + row, v * 9.)), fine), n3 = mix(.5, vnoise(vec2(uv.x * 23., v * 17. + row)), clamp(1.6 - m * 120., 0., 1.));
    float soil = vnoise(vec2(uv.x * .42 + 3., row * .37)) * .6 + vnoise(vec2(uv.x * 1.3 + 9., row * .8)) * .4;       // stains run on over neighbouring steps
    alb *= mix(vec3(.90, .895, .885), vec3(1.08, 1.085, 1.095), h.x) * mix(vec3(1), g.x < .3 ? vec3(1.05, .99, .92) : vec3(.98, 1., 1.02), g.y);        // no two slabs alike
    if (riser) {                                            // soiled in long smears, ochre where the water stands behind the stone, black at the foot
        float s = mix(.5, vnoise(vec2(uv.x * 1.3 + row * 5., v * 24.)), fine), r = mix(.5, vnoise(vec2(uv.x * 13., v * 1.6 + row)), fine), o = smoothstep(.40, .70, soil * .55 + vnoise(vec2(uv.x * .83 + row * 2.3, v * 5. + 3.)) * .25 + s * .20);
        alb *= mix(vec3(.90, .90, .90), vec3(.76, .725, .645), o); alb *= .87 + .26 * (s * .45 + r * .30 + n1 * .25); alb *= 1. + .13 * exp(v * 70.) - .18 * smoothstep(.5, .85, r * .6 + n2 * .4); rough = min(1., rough + .04);
    } else {                                                // the front of the tread worn pale and smooth by feet, dirt kept at the back
        float s = v / max(run, .1), w = exp(-max(v, 0.) * 9.) * (.7 + .6 * n1); alb *= vec3(1.10, 1.12, 1.15) + .12 * w + .05 * exp(-v * 60.); alb *= mix(vec3(1.05), vec3(.87, .855, .82), smoothstep(.32, .70, soil * .4 + n1 * .30 + n2 * .20 + n3 * .10)); alb *= mix(vec3(1), vec3(.86, .85, .82), smoothstep(.52, 1.05, s + .5 * (n1 - .5) + .2 * (n2 - .5))); rough *= 1. - .10 * w;
        float b = max(run - v, 0.); alb *= 1. - (.20 + .30 * n2) * exp(-b * 48.); ao *= 1. - .22 * exp(-b * 28.);
        alb *= 1. - .34 * spots(uv + row * 3.7, .47, .007, .017, .5, m) - .20 * spots(uv + row * 5.1 + 7.7, .9, .012, .05, .45, m);
    }
    float bite = smoothstep(.77, .90, vnoise(vec2(uv.x * 26., row * 7.3)) * .8 + n3 * .2) * smoothstep(.45, .8, n1); alb *= 1. - fine * (.30 * bite * smoothstep(.013, .004, abs(v + .004)) + .10 * exp(-abs(v) * 90.) * n3);       // chipped arris
    float j = slabJoint(sl.y, .007, e.x, mix(.35, 1., hash12(vec2(sl.y > 0. ? sl.x : sl.x + 1., row + 40.))), T, alb, N); rough = min(1., rough + .1 * j); ao *= 1. - .3 * j; N = normalize(N + T * (g.x - .5) * .012);
}
#ifdef INST
// The 1885 sundial (tools/cook_sundial.py). p: metres from its axis, z from the top of its block. Weather follows the shape: the tops washed pale and grey, the sides brown and soiled, dark round the worn rim,
// green runs under the bronzes, dust on the ledges of the panels. vE.w: stone, green bronze, dark plate, mortar in steps of a third; vC: colour of the metal.
void sundial(vec4 m0, float inv, vec3 tint, vec3 gN, float dist, inout vec3 alb, inout vec3 N, inout float rough, inout float ao) {
    vec3 p = vL, n = normalize(vLN); float r = length(p.xy), px = dist / (uProj[1][1] * uRes.y * .5), fine = clamp(1.4 - px * 260., 0., 1.); int kind = int(vE.w * 3. + .5); vec2 er = p.xy / max(r, 1e-3), et = vec2(-er.y, er.x); bool up = n.z > .72, block = !up && (p.z < -.001 || max(abs(p.x), abs(p.y + .05)) > 1.835);
    float cut = r > 1.3 ? 2.74889357 : 3.01069296, th = atan(p.y, p.x); th += th > cut ? -6.28318531 : 0.; vec2 w = up ? p.xy : vec2(block ? dot(p.xy, vec2(-n.y, n.x)) + n.x * 3.3 : th * (r > 1.3 ? 1.83 : 1.22), p.z);      // the surface unrolled; the cut lies in a joint of the ring, at the edge of a panel of the drum
    float n1 = vnoise(w * 1.9 + 7.), n2 = vnoise(w * 6.7 + 19.), n3 = vnoise(w * 23. + 3.), n4 = mix(.5, vnoise(w * 71.), fine);
    if (kind == 1) { float m1 = vnoise(p.xy * 150. + p.z * vec2(131., 170.)), m2 = vnoise(p.xy * 55. + p.z * vec2(61., -47.)); alb = tint * (.78 + .30 * m2 + .26 * mix(.5, m1, fine)); alb = mix(alb, alb * vec3(.50, .55, .52), smoothstep(.50, .74, m2 * .6 + m1 * .4) * .62); rough = .74 + .18 * m2; N = normalize(gN + (m1 - .5) * .16 * fine * vec3(et * vYaw.x, .6)); return; }
    if (kind == 2) {                                       // the noon plates: brown-grey, dull, greener to the edges, their curves all but worn away
        float e = min(r - .772, 1.063 - r), ln = 0., w = max(.0012, px); for (int k = 0; k < 5; k++) { float a = .800 + .052 * float(k), d = abs(length(p.xy - vec2(.0, .035 * float(k - 2))) - a); ln = max(ln, clamp((.0011 - d) / w + .5, 0., 1.) * min(1., .0022 / w)); }
        alb = tint * mix(vec3(.62, .60, .58), vec3(.86, .83, .78), n1 * .4 + n2 * .35 + n3 * .25); alb = mix(alb, vec3(.075, .125, .10), smoothstep(.030, .0, e + .035 * (n2 - .5)) * .30 * step(.09, tint.r)); alb *= (1. - .35 * ln) * (.88 + .24 * n4); alb *= 1. - .3 * smoothstep(.62, .8, n2) * step(.09, tint.r); rough = .70 + .18 * n3; return; }
    if (kind == 3) { alb = tint * (.30 + .30 * n3 + .22 * n4) * vec3(.98, 1., 1.02); rough = .95; N = normalize(gN + vec3(n3 - .5, n4 - .5, 0.) * .4); return; }
    // the grain, laid out flat on the tops and unrolled on the sides
    vec3 dx = dFdx(p), dy = dFdy(p); vec2 q, qx, qy, t2 = block ? vec2(-n.y, n.x) : et; if (up) { q = p.xy; qx = dx.xy; qy = dy.xy; } else { q = w; qx = vec2(dot(dx.xy, t2), dx.z); qy = vec2(dot(dy.xy, t2), dy.z); }
    float az = atan(p.y, p.x) * 1.27323954 - .5, id = 0., jd = 9., J = .0030; vec2 jn = er; bool drum = r < 1.235 && p.z > .2; vec2 h = vec2(.5);
    if (drum && up) {                                      // the middle: a disc in a ring of eight stones
        float seg = floor(az), a = (fract(az) - .5), da = (.5 - abs(a)) * .78539816 * r; if (r < .518) { bool in1 = r < .255; id = in1 ? 30. : 10. + seg; float d1 = in1 ? .255 - r : min(r - .255, .518 - r); jd = in1 ? d1 : min(d1, da); jn = !in1 && da < d1 ? et * sign(a) : er * (in1 || .518 - r < r - .255 ? 1. : -1.); h = hash22(vec2(id, 3.)); } else jd = r - .518, jn = -er;
    } else if (!drum && !block && r < 1.84) h = hash22(vec2(floor(az), 9.)); else if (up) h = vec2(.4, .3);
    q += h * 7.; q *= inv; qx *= inv; qy *= inv; mat2 rm = mat2(.62, .785, -.785, .62) * 1.43; vec3 mean = textureLod(uAlb, vec3(q, m0.w), 10.).rgb, g = textureGrad(uAlb, vec3(q, m0.w), qx, qy).rgb / mean * textureGrad(uAlb, vec3(rm * q + .37, m0.w), rm * qx, rm * qy).rgb / mean; vec4 nt = nrmG(vec3(q, m0.w), qx, qy);      // two sheets of crystals over each other: close grain, no lone flecks
    float lum = dot(g, vec3(.3, .59, .11)); vec3 side = mix(vec3(.130, .083, .070), vec3(.136, .079, .070), smoothstep(.35, .65, n3 * .45 + n2 * .55)) * pow(max(g, vec3(.26)), vec3(.78)), pale = mix(vec3(.268, .216, .190), vec3(.285, .204, .184), smoothstep(.35, .65, n2 * .5 + n1 * .5)) * mix(vec3(1.), g, .36);
    float n5 = vnoise(w * 230. + 5.) * .55 + vnoise(w * 97. + 9.) * .45; side = mix(side, vec3(.268, .180, .156), fine * .55 * smoothstep(.56, .74, n5)) * (1. - .13 * fine); side *= block ? .74 + .28 * n2 + .22 * n3 : .60 + .44 * n2 + .36 * n3; side *= 1. - .22 * smoothstep(.55, .80, n1 * .6 + n2 * .4);       // rosy and tan clouds, darker ones over them
    float run = vnoise(vec2(w.x * 31., w.y * 2.)) * .5 + vnoise(vec2(w.x * 11. + 3., w.y * .7)) * .5, bump = .75;
    if (up) {
        float rim = r - .010 * (n2 - .5) - .012 * (n3 - .5); vec3 a = pale * mix(vec3(.92, .91, .90), vec3(1.07, 1.07, 1.06), h.x); a *= mix(vec3(1.02), vec3(.83, .81, .785), smoothstep(.36, .72, n1 * .35 + n2 * .35 + n3 * .30));
        if (drum) {
            if (r < .518) a = vec3(.375, .232, .194) * mix(vec3(1.), g, .55) * mix(vec3(.90, .91, .92), vec3(1.10, 1.09, 1.07), h.x) * mix(1.04, .90, n2);
            a *= 1. - .20 * smoothstep(.58, .76, n2 * .7 + n3 * .3) * smoothstep(.95, 1.12, r); a = mix(a, side * 1.12, .80 * smoothstep(1.196, 1.214, rim)); rough *= 1. - .16 * smoothstep(1.0, 1.15, r); bump = .5;
        } else if (r < 1.84) { a *= vec3(.69, .69, .72); a *= 1. - .34 * smoothstep(1.36, 1.22, r + .10 * (n2 - .5)); a = mix(a, side * 1.05, .70 * smoothstep(1.805, 1.824, rim)); a *= 1. - .22 * smoothstep(.60, .75, n2); }
        else { a *= vec3(.80, .785, .77); a *= 1. - .35 * smoothstep(1.98, 1.84, r + .06 * (n2 - .5)); }
        a *= 1. - .30 * spots(p.xy, .23, .005, .014, .5, px); a = mix(a, vec3(.36, .37, .31), .26 * spots(p.xy + 3.3, .13, .002, .008, .25, px)); alb = a;
        if (jd < 1.) { float j = clamp((J - jd) / px + .5, 0., 1.) * min(1., 2. * J / px); alb *= 1. - .22 * exp(-jd * 60.); alb = mix(alb, vec3(.085, .070, .066) * (.7 + .8 * n3), .85 * j); N = normalize(N + vec3(jn * -.4 * smoothstep(.012, .004, jd) * step(px, .006), 0.)); ao *= 1. - .35 * j; }
    } else {
        alb = side * (.96 + .22 * run) * vec3(1., .975, 1.02); float z = p.z;
        if (drum) {
            alb = mix(alb, alb * vec3(1.34, 1.40, 1.26), smoothstep(.70, .97, dot(er, vec2(.54, .84))) * smoothstep(.25, .60, n1 * .5 + n2 * .5));      // olive to the north-east
            alb *= 1. - .34 * smoothstep(.550, .592, z + .02 * (n2 - .5)); float k = fract((atan(p.y, p.x) - 1.57079633) * 1.90985932 + .5) - .5, u = abs(k) * .52359878 * 1.22, wash = smoothstep(.075, .02, u + .03 * (run - .5)) * smoothstep(.22, .33, z) * smoothstep(.40, .33, z); alb = mix(alb, alb * vec3(.66, .92, .78), wash * (.4 + .6 * run));       // what the reliefs shed
            alb *= 1. - .18 * smoothstep(.29, .23, z + .03 * (n3 - .5)); alb = mix(alb, vec3(.34, .285, .245), .70 * smoothstep(.35, .62, n.z) * smoothstep(.30, .52, n3 * .6 + n4 * .4) * step(z, .34)); alb = mix(alb, pale * .66, .75 * smoothstep(.12, .4, abs(dot(normalize(n.xy + 1e-5), et))) * smoothstep(.25, .5, n2 * .4 + n3 * .6) * step(.317, z) * step(z, .565)); alb *= 1. - .45 * step(.545, z) * smoothstep(-.35, -.62, n.z);
            alb = mix(alb, mix(side, pale * .8, .22) * 1.12, smoothstep(.25, .6, n.z) * step(.58, z));
        } else if (!block) { alb *= vec3(1.36, 1.33, 1.38) * mix(.88, 1.12, h.y); alb *= 1. - .28 * smoothstep(.07, .0, z + .05 * (n2 - .5)); alb = mix(alb, side * 1.15, smoothstep(.3, .7, n.z)); }
        else { alb *= vec3(1.18, 1.16, 1.14); alb *= 1. - .16 * smoothstep(.45, .75, run * .55 + n1 * .45) * smoothstep(-.02, -.10, z); alb = mix(alb, alb * vec3(.84, .97, .90), .6 * smoothstep(.45, .70, run) * smoothstep(-.08, -.16, z) * step(n.y, -.5) * step(abs(p.x), 1.0) * step(-.5, z)); alb *= 1. - .35 * smoothstep(-.42, -.62, z + .06 * (n2 - .5)); alb = mix(alb, pale * .8, .5 * smoothstep(.3, .7, n.z)); }
    }
    alb *= 1. - .10 * (1. - min(1., lum)); vec2 b = (nt.xy * 2. - 1.) * bump; vec3 T = up ? vec3(vYaw.x, vYaw.y, 0.) : vec3(t2.x * vYaw.x - t2.y * vYaw.y, t2.x * vYaw.y + t2.y * vYaw.x, 0.), B = cross(gN, T); N = normalize(N * 1. + (T * b.x + B * b.y) - (N - gN) * step(9., jd)); rough = sat(nt.b * (up ? 1. : 1.05));
}
#endif
