// The limestone of the Cathedral of St John the Divine: a hundred years of soot on everything the rain does not wash, rust under the ledges, lime runs, and
// blocks from many beds side by side. Works on static and on instanced parts; everything lies in the world, so that neighbouring parts carry on the same stains.
// ex: x = metres below the ledge that sheds the water (127 = 8 m, more = none), y = soot, z = occlusion,
//     w = the cut: 0 carved, 1 ashlar in courses, 2 long blocks end to end, 3 voussoirs (uv.x counts them), 4 stone scales (uv counts them), 5 rough granite, 6 pale smooth ashlar, 7 leaded glass (x = half width / 2.55 m, y = style of its irons; uv in metres from its middle and foot), 8 voussoirs of the rough granite, 9 small squared stones of the houses in the close
struct Cath { int m; vec2 id, d, uv; float seen; };      // cut, number of the block, metres to its nearest upright and bed joint (signed), how far blocks can still be told apart
void cathBlock(vec3 P, vec3 T, vec2 uv, float px, out Cath c) {
    c.m = int(vE.w * 255. + .5); c.uv = uv; c.id = vec2(floor(P.xy * .9 + P.z * .37)); c.d = vec2(1.); c.seen = clamp(1.3 - px * 2.6, 0., 1.); float u = dot(P.xy, T.xy);
    if (c.m == 1 || c.m == 5 || c.m == 6 || c.m == 9) {
        float per = c.m == 5 ? 3.36 : c.m == 9 ? 1.62 : 2.72, q = P.z / per, k = floor(q), z = (q - k) * per, a = 0., b = 0., i = 0.; const float H[8] = float[8](.34, .29, .38, .31, .36, .28, .41, .35);
        for (int j = 0; j < 8; j++) { b = a + H[j] * per / 2.72; if (z < b) { i = float(j); break; } a = b; }
        float row = k * 8. + i; vec2 s = slabAt(u, row, c.m == 5 ? 1.05 : c.m == 9 ? .46 : .84); c.id = vec2(s.x, row); c.d = vec2(s.y, z - a < b - z ? z - a : z - b);
    } else if (c.m == 2) { vec2 s = slabAt(u, floor(P.z * .7), 1.25); c.id = vec2(s.x, floor(P.z * .7)); c.d.x = s.y; }
    else if (c.m == 3 || c.m == 8) { float f = fract(uv.x), e = fwidth(uv.x) + 1e-5; c.id = vec2(floor(uv.x), floor(P.z * .2)); c.d.x = (f < .5 ? f : f - 1.) * px / e * 1.4; }
    else if (c.m == 4) { float r = floor(uv.y); vec2 q = vec2(uv.x + .5 * mod(r, 2.), uv.y - r); float f = fract(q.x), e = fwidth(uv.x) + 1e-5, g = fwidth(uv.y) + 1e-5; c.id = vec2(floor(q.x), r); c.d = vec2((f < .5 ? f : f - 1.) * px / e * 1.4, q.y * px / g * 1.4); }
}
void cathGlass(Cath c, vec3 P, float px, vec3 T, vec3 B, inout vec3 alb, inout vec3 N, inout float rough, inout float ao) {      // stained glass from outside: black by day, its pieces catching a little sky, held by leads and irons
    vec2 g = c.uv; float hw = vE.x * 2.55, near = clamp(1.5 - px * 22., 0., 1.); int st = int(vE.y * 255. + .5); vec2 q = g + .035 * vec2(vnoise(g * 5.3), vnoise(g * 5.9 + 7.)), k = q / vec2(.115, .085); k.x += .5 * mod(floor(k.y), 2.); vec2 id = floor(k), f = abs(fract(k) - .5); float h = hash12(id + 3.), h2 = hash12(id * 1.7 + 9.);
    float m = vnoise(g * vec2(1.7, 1.3) + 3.), t = mix(.36, mix(.36, h * h, .55), near); vec3 a = mix(vec3(.027, .028, .031), vec3(.092, .095, .101), t * (.5 + m)); a = mix(a, mix(vec3(.10, .055, .05), vec3(.05, .075, .12), h2), .35 * near * step(.8, h)); float lead = max(smoothstep(.40, .47, f.x), smoothstep(.40, .47, f.y)) * near; a *= 1. - .34 * lead;
    float d = 9., w = .024; if (st == 1) { float y = mod(g.y + .22, .82) - .41; d = min(abs(y) - .006, abs(abs(g.x) - hw + .17) + .008); } else if (st == 2) { float y = mod(g.y, 1.46) - .73, z = abs(y), x = abs(g.x), H = max(hw - .05, .3); d = min(abs(length(vec2(x / H * .62, y)) - .52) * 1.1, abs(x / H * .60 + z - .60) * .8); d = min(d, abs(x / H * .60 - z + .30) * .8 + step(x, H * .38)); d = min(d, abs(z - .73) + .01); } else if (st == 4) d = min(abs(mod(g.y + .36, .72) - .36), abs(length(g) - hw * .68));
    a *= P.x > -240. ? 1. : .5; float irn = clamp((w - d) / px + .5, 0., 1.) * min(2. * w / px, 1.); alb = mix(a, vec3(.030, .029, .028), irn); rough = mix(mix(.50, .34, near), .8, irn); N = normalize(N + (T * (h - .5) + B * (h2 - .5)) * .10 * near + (T * (m - .5) + B * (vnoise(g * 2.3 + 40.) - .5)) * .06); ao = min(ao, .35);
}
vec3 cathGlow(Cath c, vec3 P, float px) {               // the same glass after dark with the lamps on inside: deep blue and ruby, a little gold, brighter towards the foot
    if (c.m != 7) return vec3(0.); vec2 g = c.uv, q = g + .035 * vec2(vnoise(g * 5.3), vnoise(g * 5.9 + 7.)), k = q / vec2(.115, .085); k.x += .5 * mod(floor(k.y), 2.); vec2 id = floor(k), f = abs(fract(k) - .5); float near = clamp(1.5 - px * 22., 0., 1.), h = hash12(id + 3.), m = vnoise(g * vec2(1.7, 1.3) + 3.), b = vnoise(g * vec2(2.3, 1.9) + 31.);
    vec3 mean = mix(vec3(.16, .20, .52), vec3(.62, .20, .10), smoothstep(.45, .70, b)), a = h < .42 ? vec3(.07, .15, .62) : h < .66 ? vec3(.66, .06, .05) : h < .82 ? vec3(.80, .50, .13) : h < .92 ? vec3(.10, .34, .20) : vec3(.62, .56, .44); a = mix(mean, mix(a, mean, .35), near) * (.45 + 1.1 * m); a *= 1. - .85 * near * max(smoothstep(.40, .47, f.x), smoothstep(.40, .47, f.y));
    return a * (P.x > -200. ? .4 : P.z > 82. ? .3 : 1.);
}
// Soot where water has run: narrow tracks side by side, each with its own width, start and length, sharp at one flank and frayed by the grain of the stone; they jump a little at every bed joint
float cathRuns(vec2 q, float row, float dl, float w, float len, float px) {
    q.x += .10 * w * sin(q.y * 1.9 + q.x * .7) + (hash12(vec2(row, 3.1)) - .5) * .12 * w; float x = q.x / w, i = floor(x), f = x - i, h = hash12(vec2(i, 7. + w * 31.)), k = hash12(vec2(i, 19. + w * 17.)), L = len * (.12 + 1.5 * h * h), a = .5 * (.35 + .6 * k), e = max(.05, px / w), c = .5 + (h - .5) * (1. - 2. * a) * .8;
    float side = smoothstep(a, a - e - .16 * k, abs(f - c)); return side * smoothstep(L, L * .35, dl) * (.35 + .65 * k);
}
void cathStone(Cath c, vec3 P, vec3 gN, vec3 T, vec3 B, vec3 grain, float px, vec3 tint, inout vec3 alb, inout vec3 N, inout float rough, inout float ao) {
    if (c.m == 7) { cathGlass(c, P, px, T, B, alb, N, rough, ao); return; }
    vec2 q = abs(gN.z) > .72 ? P.xy : vec2(dot(P.xy, T.xy), P.z); if (c.m == 0 && abs(gN.z) <= .72) { vec2 d = vec2(.3827, .9239), t = vec2(-gN.y, gN.x); q.x = abs(dot(t, d)) > abs(dot(t, vec2(-d.y, d.x))) ? dot(P.xy, d) : dot(P.xy, vec2(-d.y, d.x)); }      // round and carved things: from one of two fixed directions; with the tangent, which turns, the stains crowded into fine upright lines
    float up = gN.z, h = hash12(c.id + 3.7), h2 = hash12(c.id * 1.31 + 41.), dl = vE.x > .5 ? 9. : vE.x * 255. / 127. * 8.;
    float n0 = vnoise(q * vec2(.13, .19) + 5.), n1 = vnoise(q * vec2(.55, .42) + 11.), n2 = vnoise(q * vec2(2.9, 2.3)), n3 = mix(.5, vnoise(q * vec2(13., 11.)), clamp(1.4 - px * 14., 0., 1.));
    float r1 = vnoise(vec2(q.x * 1.3, q.y * .11)), r2 = vnoise(vec2(q.x * 4.7, q.y * .17 + 7.)), r3 = mix(.5, vnoise(vec2(q.x * 14., q.y * .33 + 3.)), clamp(1.4 - px * 14., 0., 1.)), runs = r1 * .35 + r2 * .38 + r3 * .27;
    bool river = P.x < -240.; float w0 = vnoise(vec2(P.x * .21 + P.y * .17 + 3.1, P.z * .060 + P.y * .05)), w1 = vnoise(vec2(P.x * .37 - P.y * .43 + 9.7, P.z * .11)), wear = river ? .10 + 1.15 * smoothstep(.30, .78, w0 * .65 + w1 * .35) : .55 + .75 * smoothstep(.25, .80, w0 * .65 + w1 * .35), iron = river ? .55 * smoothstep(.56, .80, w1 * .6 + w0 * .4) : 1.;      // how dirty this stretch is: no two buttresses alike
    if (c.m == 5 || c.m == 8) {                              // Mohegan and field granite, split faces, brown with iron
        vec3 a = mix(vec3(.275, .245, .205), vec3(.195, .180, .162), h); a = mix(a, vec3(.31, .255, .18), step(.82, h2)); a = mix(a, vec3(.20, .17, .14), smoothstep(.45, .85, runs) * .5); alb = a * (.62 + .38 * grain) * (.78 + .44 * n3) * tint; rough = .9; alb = mix(vec3(dot(alb, vec3(.33))), alb, .55) * .47;      // black with a century of soot, the mortar pale between
        N = normalize(N + (T * (vnoise(q * 7.1 + h * 9.) - .5) + B * (vnoise(q * 6.3 + 9. + h * 7.) - .5)) * .55 * clamp(1.5 - px * 9., 0., 1.) + (T * (h - .5) + B * (h2 - .5)) * .12);
    } else {
        float s = vE.y, foot = smoothstep(44.5, 40.5, P.z + n1 * 1.5) * (c.m == 6 ? .1 : .30), under = exp(-dl * mix(2.6, 1.3, w1)) * mix(.55, 1., wear), sheet = smoothstep(.42, .72, runs + .22 * exp(-dl * .6)) * exp(-dl * mix(.62, .20, w0)) * min(wear, 1.1);
        float S = s + foot + .45 * under + .16 * sheet * step(dl, 8.) + .30 * smoothstep(.35, .8, up) - .10 * smoothstep(-.3, -.8, up); if (c.m == 9) S *= .55;
        float n4 = mix(.5, .55 * vnoise(mat2(.8, .6, -.6, .8) * q * 57. + 5.) + .45 * vnoise(mat2(.6, -.8, .8, .6) * q * 131. + 2.), clamp(1.5 - px * 50., 0., 1.)), n5 = mix(.5, vnoise(q * vec2(23., 9.) + 1.), clamp(1.5 - px * 20., 0., 1.)), row = c.m == 0 ? 0. : c.id.y, dq = max(dl - (h - .5) * .10, 0.);
        float dr = dl > 7.9 ? 0. : max(max(cathRuns(q, row, dq, .34, 3.0 * wear, px) * .8, cathRuns(q + 3.7, row, dq, .13, 2.2 * wear, px) * .8), cathRuns(q + 9.1, row, dq, .052, 1.5 * wear, px) * .6);
        float jn = c.m == 0 ? 0. : (exp(-abs(c.d.y) * 30.) + .6 * exp(-abs(c.d.x) * 30.)) * clamp(1.4 - px * 14., 0., 1.);
        S += (c.m == 9 ? .25 : .55) * (smoothstep(.30, .85, n0 * .60 + (runs - .5) * .25 + (h - .5) * .08 * c.seen + .5 * dr) - .30) * (c.m == 6 ? .35 : 1.) + .20 * dr * (c.m == 6 ? .35 : 1.);
        float t = clamp((c.m == 0 || c.m == 4 ? mix(.45, h, .25 * clamp(1.5 - px * 5., 0., 1.)) : mix(.42, h, c.seen)) * .64 + S * 1.05 - .26 + (n0 - .5) * .50 + (n1 - .5) * .30, 0., 1.25);
        vec3 cream = mix(vec3(.462, .396, .308), vec3(.424, .378, .316), h2); if (c.m == 1 || c.m == 2 || c.m == 6) { float ev = river ? .55 : 1.; cream = mix(cream, vec3(.350, .328, .292), .95 * ev * c.seen * step(.66, h2)); cream = mix(cream, vec3(.462, .358, .250), .70 * ev * c.seen * step(h2, .16)); }      // blocks from other beds: grey ones, honey-coloured ones
        vec3 a = mix(cream, vec3(.330, .292, .236), smoothstep(.08, .55, t)); a = mix(a, vec3(.178, .160, .134), smoothstep(.55, 1.1, t));
        if (c.m == 9) { vec3 r = mix(vec3(.395, .345, .270), vec3(.262, .243, .212), smoothstep(.15, .9, h)); r = mix(r, vec3(.40, .315, .205), step(.84, h2)); a = mix(a, mix(vec3(.335, .300, .243), r, .35 + .65 * c.seen), .78); }
        a *= .72 + .28 * grain; a *= .90 + .20 * n2; a *= 1. + (n3 - .5) * .16;
        float cav = 1. - ao; if (c.m == 0) { a = mix(a, vec3(.215, .190, .158), .55 * smoothstep(.30, .72, runs * .6 + n2 * .25 + cav * .5) * (.5 + .5 * s)); a *= 1. - .30 * smoothstep(.12, .55, cav); N = normalize(N + (T * (vnoise(q * 31. + 3.) - .5) + B * (vnoise(q * vec2(27., 19.) + 17.) - .5)) * .22 * clamp(1.3 - px * 26., 0., 1.)); }      // carving: grey runs, dirt in the folds, the stone gone sugary
        float f = smoothstep(.50, 1.02, S * .92 + cav * (c.m == 0 ? .72 + .5 * s : .30 + .55 * s) + (n2 - .5) * .14 + (n3 - .5) * .16 + (n4 - .5) * .30 + (n5 - .5) * .24 + (runs - .5) * .30 + jn * .14 + (c.m == 0 || c.m == 4 ? .18 * smoothstep(.50, .80, s) + .52 * smoothstep(.78, .90, s) : 0.)); a = mix(a, vec3(.043, .040, .036) * (.7 + .6 * n3), f * .93);      // soot, thickest where no rain comes
        float ledge = max(smoothstep(.25, .7, up), exp(-dl * 2.2)), south = .55 - .35 * gN.y, ru = smoothstep(.56 - .16 * south, .75 - .10 * south, n0 * .55 + r2 * .30 + n2 * .15) * ledge * (1. - .6 * f); a = mix(a, vec3(.40, .205, .085) * (.55 + .8 * n3), ru * .88 * iron);      // iron from the cramps
        float lime = smoothstep(.70, .83, r2 * .62 + r3 * .38) * smoothstep(.15, .9, dl) * exp(-max(dl - 1., 0.) * .33) * smoothstep(.45, .7, n1) * step(abs(up), .5); a = mix(a, vec3(.60, .57, .52), lime * .50 * smoothstep(.30, .62, n5 * .6 + n4 * .4));
        alb = a * tint * vec3(1.03, .995, .925); rough = mix(.86, .95, f); if (c.m > 0) N = normalize(N + (T * (h - .5) + B * (h2 - .5)) * (c.m == 9 ? .09 : .030) * c.seen + (c.m == 9 ? (T * (vnoise(q * 9.1 + h * 9.) - .5) + B * (vnoise(q * 8.3 + h * 7.) - .5)) * .30 * clamp(1.4 - px * 11., 0., 1.) : vec3(0.)));
    }
    if (c.m > 0) {                                          // joints: 6 mm of mortar, weathered back; darker where the wall is dark
        vec2 w = c.m == 5 || c.m == 8 ? vec2(.010) : c.m == 9 ? vec2(.006) : c.m == 4 ? vec2(.004, .022) : vec2(.0032), e = vec2(px), cov = clamp((w - abs(c.d)) / e + .5, 0., 1.) * min(w * 2. / e, 1.); float j = max(cov.x, cov.y); if (c.m == 1 || c.m == 2 || c.m == 6) { vec2 W = vec2(.014, .017), v = clamp((W - abs(c.d)) / e + .5, 0., 1.) * min(W * 2. / e, 1.); alb *= 1. - (c.m == 6 ? .14 : .34) * max(v.x * .7, v.y) * smoothstep(.15, .70, vnoise(q * vec2(.9, 3.1) + 23.)); }
        alb *= 1. - (c.m == 5 || c.m == 8 ? -.80 : c.m == 9 ? .20 : c.m == 4 ? .75 : c.m == 3 ? .62 : .48) * j; ao *= 1. - .3 * j;
        vec2 nd = sign(c.d) * smoothstep(w + .011, w, abs(c.d)) * clamp(.011 / e, 0., 1.); N = normalize(N + (T * nd.x + (c.m == 4 ? vec3(0.) : B * nd.y)) * .42 * (1. - j));
        if (c.m == 4) { float g = clamp(1.4 - px * 7., 0., 1.); alb *= 1. - .35 * g * smoothstep(.10, .0, c.d.y); alb *= 1. + .5 * g * (h - .5); N = normalize(N + (B * -.25 + T * (h2 - .5) * .10) * g); }
    }
}
