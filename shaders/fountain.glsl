// The two granite fountains of Low Plaza (src/area_fountain.cpp): crystals, pits and hairlines, and what a century of water has left on the stone.
// L: metres from the axis and the foot; part: which member of the fountain; mean: the stone's colour without its crystals; px: size of a pixel in metres.
float n3(vec3 p) { float i = floor(p.z), f = p.z - i; f = f * f * (3. - 2. * f); return mix(vnoise(p.xy + 37.2 * i), vnoise(p.xy + 37.2 * i + 37.2), f); }
// distance in metres to the nearest of the four upright joints of the basin, sign: which side; j: which joint
float quarterJoint(float a, float r, out float j) { const vec4 J = vec4(-.785, .855, 2.391, -2.321); vec4 d = mod(vec4(a) - J + 3.14159265, vec4(6.2831853)) - 3.14159265, e = abs(d); float m = min(min(e.x, e.y), min(e.z, e.w)); j = m == e.x ? 0. : m == e.y ? 1. : m == e.z ? 2. : 3.; return m == e.x ? d.x * r : m == e.y ? d.y * r : m == e.z ? d.z * r : d.w * r; }
void fountainStone(vec3 L, int part, float px, vec3 mean, inout vec3 alb, inout vec3 N, inout float rough, inout float ao) {
    float r = length(L.xy), a = atan(L.y, L.x), z = L.z, near = clamp(1.6 - px * 260., 0., 1.), mid = clamp(1.6 - px * 60., 0., 1.); vec3 S = L + step(.5, vI.z) * vec3(17., 5., 3.);
    float m1 = n3(S * 1.9), m2 = n3(S * 6.3 + 9.), m3 = mix(.5, n3(S * 21. + 3.), mid), m4 = mix(.5, n3(S * 74.), near), h = 0.;
    alb = mix(mean, alb, part == 11 || part == 12 ? .75 : .36);                                        // fine grained: the crystals show only from close by
    alb *= .67 + .22 * m1 + .26 * m2 + .18 * m3; alb *= mix(vec3(1.05, .985, .93), vec3(.965, 1.005, 1.05), smoothstep(.25, .75, m1 * .5 + m2 * .5));
    float pit = smoothstep(.72, .90, mix(.4, n3(S * vec3(97., 97., 74.) + 5.), near) * .70 + m2 * .25 + m3 * .10) * near; h -= .0012 * pit; h += .0011 * m4 + .0022 * m3;
    if (part < 11) {                                        // blotches a hand wide, tan against red, scuffs and the lumps that the weather has left
        float b1 = n3(S * 11. + 2.), b2 = mix(.5, n3(S * 29. + 7.), mid), hue = smoothstep(.28, .72, n3(S * 4.6 + 20.) * .7 + b1 * .3), sc = mix(0., smoothstep(.60, .86, n3(vec3(S.xy * 44., S.z * 60.) + 60.) * .75 + .25 * b1), mid) * (part < 3 ? 1. : .4), k = part == 8 || part == 4 || part == 3 ? .5 : 1.;
        alb *= 1. - .22 * pit; alb *= mix(vec3(1.), mix(vec3(1.025, .985, .975), vec3(.975, 1.012, 1.01), hue), k); alb *= 1.02 - k * (.15 * smoothstep(.40, .85, b1 * .5 + b2 * .5) + .20 * sc); h += .0034 * b1 + .0022 * b2 - .0010 * sc;
    }
    // hairline cracks, short and few: stretches of the contour lines of a coarse noise
    if (part < 4 || part == 5) { float v = n3(S * vec3(3.1, 3.1, 4.3) + 41.) + .16 * m2 + .05 * m3 - .60, g = length(vec2(dFdx(v), dFdy(v))) / px, d = abs(v) / max(g, .4), w = max(.0008, px * .5), cm = smoothstep(.70, .80, n3(S * 1.45 + 71.) * .8 + .2 * m2); float c = (1. - smoothstep(w * .7, w * 1.6, d)) * cm * min(1., .0016 / w); alb *= 1. - .55 * c; h -= .0015 * c * near; }
    float up = N.z;
    if (part == 1) {                                        // outside of the basin: ochre and olive, runs from the lip, a tide line, dirt at the foot
        float s1 = n3(vec3(S.xy * 5.5, z * .8)), s2 = n3(vec3(S.xy * 19., z * 1.7)), run = smoothstep(.42, .80, s1 * .55 + s2 * .45), hi = smoothstep(.02, .36, z);
        alb *= mix(vec3(1.), vec3(.95, .975, .88), smoothstep(.35, .70, m1)); alb *= 1. - .13 * run * hi - .08 * smoothstep(.55, .8, s2); alb = mix(alb, mean * vec3(1.20, 1.17, 1.12), .28 * smoothstep(.62, .88, n3(vec3(S.xy * 15. + 7., z * .9))) * hi);
        float t = z - .252 - .010 * (m1 - .5); alb *= 1. + .20 * exp(-t * t * 5.5e4) * mid; alb *= mix(vec3(.90, .87, .86), vec3(1.), smoothstep(-.004, .004, t)); alb *= mix(vec3(.80, .76, .72), vec3(1.), smoothstep(-.03, .0 + .05 * m2, z));
        alb *= mix(vec3(1.), vec3(.84, .79, .76), smoothstep(.31, .345, z) * (.55 + .6 * m2));
    } else if (part == 2) {                                 // the lip: sat on and pale on top, stained purple brown where the drops hang below
        float un = smoothstep(.545, .43, z + .05 * (m2 - .5) + .03 * (m1 - .5)), sit = smoothstep(.55, .95, up); alb *= mix(vec3(1.), vec3(.80, .72, .69), un * step(.0, r - 2.36)); alb *= mix(vec3(1.), vec3(1.05, 1.06, 1.08), sit); alb *= 1. - .16 * smoothstep(.55, .8, m2) * (1. - sit); rough *= 1. - .10 * sit;
    } else if (part == 3) {                                 // the dish: a pink blush where the water stood, scale at the old water line
        float b = smoothstep(2.32, 2.08, r) * (.78 + .5 * (m1 - .5)); alb = mix(alb, alb * vec3(1.09, .90, .82), sat(b)); float d = r - 1.99 - .05 * (m1 - .5); alb *= 1. + .07 * exp(-d * d * 900.); alb *= 1. - .16 * smoothstep(.5, .8, n3(vec3(S.xy * 7., 3.))) * smoothstep(2.2, 1.7, r);
    } else if (part == 4) {                                 // the floor: rust and rotten leaves round the pedestal
        vec2 q = S.xy; float st = n3(vec3(q * 3.1, 1.)), t = smoothstep(1.32, .62, r + .55 * (st - .5) + .25 * (m2 - .5)); alb *= mix(vec3(1.), vec3(.60, .40, .33), t * .85); float w = q.x * 11. + 5. * vnoise(q * 2.3), f = abs(vnoise(vec2(w * 3.4, q.y * 9.)) - .5) * 2.; alb *= 1. - .30 * smoothstep(.16, .02, f) * smoothstep(.42, .62, n3(vec3(q * 13., 5.))) * smoothstep(1.30, .75, r + .5 * (vnoise(q * 1.7 + 5.) - .3)) * mid; alb *= mix(vec3(1.), vec3(1.05, .90, .82), smoothstep(.35, .7, m1)); alb *= 1. - .35 * smoothstep(.62, .52, r);
    } else if (part == 5) {                                 // pedestal: dark where the drops fell, browner towards its foot
        float s1 = n3(vec3(S.xy * 13., z * .9)), s2 = n3(vec3(S.xy * 34. + 5., z * 1.6)); alb *= 1. - .11 * smoothstep(.45, .85, s1 * .6 + s2 * .4); alb *= mix(vec3(1.), vec3(.80, .76, .68), smoothstep(.62, .56, z) * (.5 + .6 * m2)); alb *= 1. - .16 * smoothstep(.55, .80, m2 * .5 + m3 * .5) * smoothstep(1.0, .3, z); alb *= mix(vec3(.62, .56, .54), vec3(1.), smoothstep(.095, .16, z)); 
    } else if (part == 13) {                                // the block under the Tightrope Walker: veins in feathered strands on a slant, dark grains gathered along them (tour 976)
        float c = .78 * S.y + .62 * S.z + .35 * S.x, l = .62 * S.y - .78 * S.z, w1 = n3(S * 2.7 + 3.), w2 = n3(S * 9. + 8.), on = smoothstep(.40, .74, n3(vec3(l * 1.7, c * 5.2, S.x * 5.) + 30.)), v = c * 8.5 + 1.9 * w1 + .55 * w2, d = abs(fract(v) - .5) * 2., line = smoothstep(.45 + .4 * m3, 1.05, d), v2 = c * 27. + 2.6 * w1 + 1.3 * w2, fine = smoothstep(.55, 1., abs(fract(v2) - .5) * 2.) * smoothstep(.45, .7, n3(vec3(l * 3.1, c * 9., 4.) + 11.)) * mid;
        alb *= mix(vec3(1.), vec3(.42, .42, .47), on * line * (.25 + .55 * m3) * (.4 + .9 * w2)); alb *= 1. - .14 * fine; alb *= 1. - .20 * on * smoothstep(.2, .8, d); alb *= mix(vec3(1.06, .97, .95), vec3(.95, 1.01, 1.03), smoothstep(.3, .7, w1)); alb *= 1. - .16 * smoothstep(.62, .80, n3(S * 118.)) * near; h *= .3;
    } else if (part == 6) {                                 // underside of the bowl: lime where a drop has run in from under every egg
        float c = cos(a * 68. + 1.2 * (m1 - .5)), k = .5 + .5 * c, e = smoothstep(1.05 + .20 * n3(vec3(S.xy * 6., 7.)), 1.325, r), w = n3(vec3(S.xy * 5.1, 2.)); alb = mix(alb, mean * vec3(1.55, 1.62, 1.62), e * e * .55 * k * (.45 + w)); alb *= 1. - .12 * smoothstep(.55, .85, n3(vec3(S.xy * 21., 4.))) * e; alb *= 1. - .10 * smoothstep(.5, .8, m2);
    } else if (part == 8) {                                 // inside of the bowl: grey white lime thickest about the middle, dark scratches in it
        vec2 q = S.xy; float t = smoothstep(1.28, .42, r + .5 * (m1 - .5) + .2 * (m2 - .5)); alb = mix(alb, vec3(.47, .40, .30) * (.86 + .3 * m3), t * .72); float f = abs(vnoise(vec2(q.x * 26. + 9. * vnoise(q * 3.), q.y * 7. + 6. * vnoise(q * 2. + 9.))) - .5) * 2.; alb *= 1. - .24 * smoothstep(.09, .015, f) * smoothstep(.55, .70, n3(vec3(S.xy * 11., 6.))) * mid; alb *= 1. - .22 * smoothstep(.36, .24, r);
    } else if (part == 9) {                                 // shaft of the finial: lime on the block at its foot, long stains down the shaft
        float s1 = n3(vec3(S.xy * 16., z * .8)); alb *= 1. - .20 * smoothstep(.45, .8, s1); alb = mix(alb, vec3(.42, .31, .18), .75 * smoothstep(2.10 + .05 * m2, 2.03, z)); 
    } else if (part == 10) { alb *= 1. - .30 * smoothstep(.55, .85, m2 * .5 + n3(S * 15.) * .5); alb = mix(alb, vec3(.44, .35, .24), .8 * smoothstep(.112, .100, r) * step(2.84, z)); }
    else if (part == 11 || part == 12) {                    // the ring of concrete round it: joints, an open edge along the stone and along the bricks
        const float J[8] = float[8](.698, .166, -1.222, -2.827, -1.70, 1.75, 2.36, -.62); float d = 9.; for (int i = 0; i < 8; i++) { float e = mod(a - J[i] + 3.14159265, 6.2831853) - 3.14159265; d = min(d, abs(e) * r + .006 * (m2 - .5)); }
        float w = max(.0035, px * .5), j = (part == 11 ? 1. - smoothstep(w, w * 1.8, d) : 0.) * min(1., .0035 / w); alb *= 1. - .62 * j; float e = min(abs(r - 2.503), abs(r - 3.73)) - .006 * m2; alb *= 1. - .70 * (1. - smoothstep(w, w * 2., e)); alb *= mix(vec3(.80, .79, .76), vec3(1.), smoothstep(.0, .20 + .2 * m1, r - 2.5)); alb *= .90 + .20 * n3(S * .9 + 3.);
        alb *= 1. - .22 * smoothstep(.62, .85, m2 * .5 + m1 * .5);
    }
    if (part < 4) {                                         // the four stones of the basin: open joints, mortar smeared over them
        float k, d = quarterJoint(a, r, k), e = abs(d), w = .0042, ragged = .030 + .030 * m2 + .016 * (m3 - .5), out1 = part == 3 ? .15 : part == 2 ? smoothstep(2.30, 2.50, r) : 1.; float sm = smoothstep(ragged + .004, ragged - .022, e) * out1 * (.45 + .9 * m3); alb = mix(alb, vec3(.100, .078, .080) * (.7 + .7 * m3), .66 * sat(sm));
        float p = max(w, px * .5), c = (1. - smoothstep(p * .8, p * 1.5, e)) * min(1., w / p); alb = mix(alb, vec3(.070, .054, .054), .72 * c); ao *= 1. - .25 * c; float id = hash11(dot(vec2(k, d > 0. ? 1. : 0.), vec2(1., 1.)) * 1.7 + S.x * 0.); alb *= .97 + .06 * id;
    }
    if (part == 3 || part == 4) { float e = abs(r - 1.570 - .004 * (m2 - .5)), w = max(.0045, px * .5), c = (1. - smoothstep(w * .8, w * 1.5, e)) * min(1., .0045 / w); alb = mix(alb, vec3(.060, .042, .034), .85 * c); }
    // the fountain runs in the warm months: everything under the jet and the lip stays wet
    if (SEASON > .5 && part < 11) { float w = part == 10 || part == 9 || part == 5 ? 1. : part == 8 || part == 6 ? .9 : part == 3 ? smoothstep(2.12, 2.0, r + .1 * (m1 - .5)) : part == 4 ? 1. : part == 7 ? .55 : part == 1 ? .55 + .35 * smoothstep(.40, .62, n3(vec3(S.xy * 11., z * .5))) : .25 * m2; w *= SEASON; if (part == 1) alb = mix(alb, mean * vec3(2.0, 2.1, 2.2), .42 * SEASON * smoothstep(.62, .76, n3(vec3(S.xy * 37. + 31., z * 1.6)) * .85 + .15 * m2) * smoothstep(.36, .27, z + .12 * m1)); alb *= mix(vec3(1.), vec3(.43, .36, .32), w); rough = mix(rough, .46, w); h *= 1. - .6 * w; }
    vec3 dx = dFdx(vP), dy = dFdy(vP), R1 = cross(dy, N), R2 = cross(N, dx); float det = dot(dx, R1); vec3 g = sign(det) * (dFdx(h) * R1 + dFdy(h) * R2); float gl = length(g), dl = max(abs(det), 1e-12); g *= min(1., .45 * dl / max(gl, 1e-12)); N = normalize(dl * N - g); rough = sat(rough + .05 * pit);
}
// the water of the warm months. part 0: basin, 1: the bowl's film, 2: jets and drips (q.y: seconds since the drop left, so that the pattern falls with the drops)
vec2 rings(vec2 p, float cell, float rate, float px) {     // slopes of the rings that single drops leave
    vec2 g = vec2(0.), c0 = floor(p / cell); for (int k = 0; k < 9; k++) { vec2 c = c0 + vec2(k % 3 - 1, k / 3 - 1); float t = TIME * rate + hash12(c * 1.7) * 7.; vec2 o = (c + .2 + .6 * hash22(c + 13. * floor(t))) * cell, d = p - o; t = fract(t); float r = length(d), w = r - t * cell * 1.2, k1 = 6.2831853 / .034; g += d / max(r, 1e-3) * cos(w * k1) * exp(-w * w * 2600.) * (1. - t) * smoothstep(.035, .010, px); }
    return g;
}
#if KIND == 3
#define LEAVEOUT discard
#else
#define LEAVEOUT return
#endif
void fountainWater(vec3 L, int part, vec2 q, float px, inout vec3 alb, inout vec3 N, inout float rough) {
    if (part == 4) { float s = q.y - TIME, n = vnoise(vec2(q.x * 9.3, s * 3.1)) * .45 + vnoise(vec2(q.x * 31. + 3., s * 6.7)) * .55, e = vE.y; if (n < mix(.50, .56, smoothstep(.0, .7, e)) - .10 * smoothstep(.05, .25, e) * smoothstep(.7, .3, e) + .45 * vE.z * vE.z) LEAVEOUT; alb = mix(vec3(.055, .065, .062), vec3(.20, .22, .22), smoothstep(.03, .40, e)) * (.45 + 1.1 * n); rough = mix(.14, .32, e); return; }      // the waterfall of a park: long threads of white water
    if (part == 2) { float s = q.y - TIME, n = vnoise(vec2(s * 34., q.x * 7.3)) * .7 + vnoise(vec2(s * 90., q.x * 3.1 + 9.)) * .3; if (n < (q.x > 50. ? .70 : mix(.10, .60, smoothstep(.08, .55, q.y)))) LEAVEOUT; alb = vec3(.50, .53, .55); rough = .16; return; }
    float r = length(L.xy), depth = part == 0 ? .155 * smoothstep(1.90, 1.50, r) : .045 * smoothstep(1.05, .75, r); vec2 p = L.xy + vI.xy * 0., f = p * 7. + TIME * .35, h = p * 19. - TIME * .6; const vec2 e = vec2(.12, 0.);
    vec2 g = .55 * vec2(vnoise(f + e) - vnoise(f - e), vnoise(f + e.yx) - vnoise(f - e.yx)) + .35 * vec2(vnoise(h + e) - vnoise(h - e), vnoise(h + e.yx) - vnoise(h - e.yx)) + (part == 0 ? .12 : .14) * (rings(p, .34, 1.1, px) + rings(p + 5.3, .23, 1.5, px)); g *= 1. / (1. + px * 60.);
    vec3 V = normalize(vP - uCam.xyz); vec2 b = p + depth * (V.xy / max(.45, -V.z) * .55 - g * .9); float m = vnoise(b * 6.) * .5 + vnoise(b * 21.) * .5;                    // where the eye meets the floor, bent at the surface
    vec3 fl = part == 0 ? vec3(.205, .150, .100) * (.70 + .55 * m) : vec3(.33, .27, .19) * (.75 + .45 * m); float br = length(b); fl = mix(fl, part == 0 ? vec3(.150, .096, .060) : vec3(.30, .20, .125), part == 0 ? smoothstep(1.55, 1.86, br) : smoothstep(.55, 1.05, br + .3 * m)); if (part == 0) { fl *= 1. - .5 * (1. - smoothstep(.006, .014, abs(br - 1.57))); fl *= mix(vec3(.62, .48, .42), vec3(1.), smoothstep(.6, 1.25, br + .3 * m)); }
    vec2 c = floor(b / .13), o = b / .13 - c - .25 - .5 * hash22(c + 3.); float coin = part == 0 && hash12(c + 8.) < .16 && r < 1.8 ? smoothstep(.085, .070, length(o)) : 0.; fl = mix(fl, hash12(c + 21.) < .6 ? vec3(.30, .13, .06) : vec3(.38, .37, .35), coin * smoothstep(.02, .004, px));      // cents and dimes
    vec2 k = b * 9. + g * 2.; float ca = abs(vnoise(k + TIME * .5) - .5) + abs(vnoise(k * 1.7 - TIME * .4) - .5); fl *= 1. + .55 * smoothstep(.16, .02, ca) * smoothstep(0., .05, depth) * smoothstep(.05, .01, px);                    // caustics
    alb = fl * exp(-depth * vec3(1.8, .5, .8)); float fo = part == 0 ? smoothstep(.62, .80, vnoise(p * 31. + g * 6.) * .5 + vnoise(p * 9. + TIME * .2) * .5) * smoothstep(.45, 0., abs(r - 1.36)) : smoothstep(.60, .74, vnoise(p * 37. + g * 6. + TIME) * .6 + vnoise(p * 11. - TIME * .7) * .4) * smoothstep(.80, .25, r);
    alb = mix(alb, vec3(.52, .54, .54), .55 * fo); rough = .105; N = normalize(vec3(-g, 1.));
}
