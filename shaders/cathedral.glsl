// The limestone of the Cathedral of St John the Divine: a hundred years of soot on everything the rain does not wash, rust under the ledges, lime runs, and
// blocks from many beds side by side. Works on static and on instanced parts; everything lies in the world, so that neighbouring parts carry on the same stains.
// ex: x = metres below the ledge that sheds the water (127 = 8 m, more = none), y = soot, z = occlusion,
//     w = the cut: 0 carved, 1 ashlar in courses, 2 long blocks end to end, 3 voussoirs (uv.x counts them), 4 stone scales (uv counts them), 5 rough granite, 6 pale smooth ashlar
struct Cath { int m; vec2 id, d; float seen; };      // cut, number of the block, metres to its nearest upright and bed joint (signed), how far blocks can still be told apart
void cathBlock(vec3 P, vec3 T, vec2 uv, float px, out Cath c) {
    c.m = int(vE.w * 255. + .5); c.id = vec2(floor(P.xy * .9 + P.z * .37)); c.d = vec2(1.); c.seen = clamp(1.3 - px * 2.6, 0., 1.); float u = dot(P.xy, T.xy);
    if (c.m == 1 || c.m == 5 || c.m == 6) {
        float per = c.m == 5 ? 3.36 : 2.72, q = P.z / per, k = floor(q), z = (q - k) * per, a = 0., b = 0., i = 0.; const float H[8] = float[8](.34, .29, .38, .31, .36, .28, .41, .35);
        for (int j = 0; j < 8; j++) { b = a + H[j] * per / 2.72; if (z < b) { i = float(j); break; } a = b; }
        float row = k * 8. + i; vec2 s = slabAt(u, row, c.m == 5 ? 1.05 : .84); c.id = vec2(s.x, row); c.d = vec2(s.y, z - a < b - z ? z - a : z - b);
    } else if (c.m == 2) { vec2 s = slabAt(u, floor(P.z * .7), 1.25); c.id = vec2(s.x, floor(P.z * .7)); c.d.x = s.y; }
    else if (c.m == 3) { float f = fract(uv.x), e = fwidth(uv.x) + 1e-5; c.id = vec2(floor(uv.x), floor(P.z * .2)); c.d.x = (f < .5 ? f : f - 1.) * px / e * 1.4; }
    else if (c.m == 4) { float r = floor(uv.y); vec2 q = vec2(uv.x + .5 * mod(r, 2.), uv.y - r); float f = fract(q.x), e = fwidth(uv.x) + 1e-5, g = fwidth(uv.y) + 1e-5; c.id = vec2(floor(q.x), r); c.d = vec2((f < .5 ? f : f - 1.) * px / e * 1.4, q.y * px / g * 1.4); }
}
void cathStone(Cath c, vec3 P, vec3 gN, vec3 T, vec3 B, vec3 grain, float px, vec3 tint, inout vec3 alb, inout vec3 N, inout float rough, inout float ao) {
    vec2 q = abs(gN.z) > .72 ? P.xy : vec2(dot(P.xy, T.xy), P.z); float up = gN.z, h = hash12(c.id + 3.7), h2 = hash12(c.id * 1.31 + 41.), dl = vE.x > .5 ? 9. : vE.x * 255. / 127. * 8.;
    float n0 = vnoise(q * vec2(.13, .19) + 5.), n1 = vnoise(q * vec2(.55, .42) + 11.), n2 = vnoise(q * vec2(2.9, 2.3)), n3 = mix(.5, vnoise(q * vec2(13., 11.)), clamp(1.4 - px * 14., 0., 1.));
    float r1 = vnoise(vec2(q.x * 1.3, q.y * .11)), r2 = vnoise(vec2(q.x * 4.7, q.y * .17 + 7.)), r3 = mix(.5, vnoise(vec2(q.x * 14., q.y * .33 + 3.)), clamp(1.4 - px * 14., 0., 1.)), runs = r1 * .35 + r2 * .38 + r3 * .27;
    if (c.m == 5) {                                         // Mohegan and field granite, split faces, brown with iron
        vec3 a = mix(vec3(.34, .285, .215), vec3(.25, .225, .195), h); a = mix(a, vec3(.40, .315, .20), step(.82, h2)); a = mix(a, vec3(.20, .17, .14), smoothstep(.45, .85, runs) * .5); alb = a * (.62 + .38 * grain) * (.78 + .44 * n3) * tint; rough = .9;
        N = normalize(N + (T * (vnoise(q * 7.1 + h * 9.) - .5) + B * (vnoise(q * 6.3 + 9. + h * 7.) - .5)) * .55 * clamp(1.5 - px * 9., 0., 1.) + (T * (h - .5) + B * (h2 - .5)) * .12);
    } else {
        float s = vE.y, foot = smoothstep(44.5, 40.5, P.z + n1 * 1.5) * (c.m == 6 ? .1 : .30), under = exp(-dl * 1.7), sheet = smoothstep(.42, .72, runs + .22 * exp(-dl * .6)) * exp(-dl * .30);
        float S = s + foot + .45 * under + .42 * sheet * step(dl, 8.) + .30 * smoothstep(.35, .8, up) - .10 * smoothstep(-.3, -.8, up);
        float t = clamp((c.m == 0 || c.m == 4 ? mix(.45, h, .25) : mix(.42, h, c.seen)) * .95 + S * 1.05 - .42 + (n0 - .5) * .55 + (n1 - .5) * .35, 0., 1.25);
        vec3 cream = mix(vec3(.515, .440, .335), vec3(.480, .430, .355), h2), a = mix(cream, vec3(.345, .318, .272), smoothstep(.10, .55, t)); a = mix(a, vec3(.185, .174, .154), smoothstep(.55, 1.1, t));
        a *= .72 + .28 * grain; a *= .90 + .20 * n2; a *= 1. + (n3 - .5) * .16;
        float cav = 1. - ao, f = smoothstep(.50, 1.02, S * .92 + cav * (.30 + .55 * s) + (n2 - .5) * .42 + (n3 - .5) * .26 + (runs - .5) * .35); a = mix(a, vec3(.043, .040, .036) * (.7 + .6 * n3), f * .93);      // soot, thickest where no rain comes
        float ledge = max(smoothstep(.25, .7, up), exp(-dl * 2.2)), south = .55 - .35 * gN.y, ru = smoothstep(.62 - .16 * south, .80 - .10 * south, n0 * .55 + r2 * .30 + n2 * .15) * ledge * (1. - .6 * f); a = mix(a, vec3(.40, .215, .095) * (.55 + .8 * n3), ru * .75);      // iron from the cramps
        float lime = smoothstep(.70, .83, r2 * .62 + r3 * .38) * smoothstep(.15, .9, dl) * exp(-max(dl - 1., 0.) * .33) * smoothstep(.45, .7, n1) * step(abs(up), .5); a = mix(a, vec3(.60, .57, .52), lime * .55);
        alb = a * tint; rough = mix(.86, .95, f); if (c.m > 0) N = normalize(N + (T * (h - .5) + B * (h2 - .5)) * .030 * c.seen);
    }
    if (c.m > 0) {                                          // joints: 6 mm of mortar, weathered back; darker where the wall is dark
        vec2 w = c.m == 5 ? vec2(.010) : c.m == 4 ? vec2(.004, .022) : vec2(.0032), e = vec2(px), cov = clamp((w - abs(c.d)) / e + .5, 0., 1.) * min(w * 2. / e, 1.); float j = max(cov.x, cov.y); alb *= 1. - (c.m == 5 ? -.10 : c.m == 4 ? .75 : c.m == 3 ? .62 : .48) * j; ao *= 1. - .3 * j;
        vec2 nd = sign(c.d) * smoothstep(w + .011, w, abs(c.d)) * clamp(.011 / e, 0., 1.); N = normalize(N + (T * nd.x + (c.m == 4 ? vec3(0.) : B * nd.y)) * .42 * (1. - j));
        if (c.m == 4) { float g = clamp(1.4 - px * 7., 0., 1.); alb *= 1. - .35 * g * smoothstep(.10, .0, c.d.y); alb *= 1. + .5 * g * (h - .5); N = normalize(N + (B * -.25 + T * (h2 - .5) * .10) * g); }
    }
}
