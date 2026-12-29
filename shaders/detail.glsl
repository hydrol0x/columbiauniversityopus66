// Seen from less than some 4 m the scans run out of texels: a second sheet, a hand wide and fine enough for single grains of sand (src/detail.cpp), adds tone, relief and
// gloss. Its mean is 1, so no material changes its colour. q: metres on the sheet of the material, already moved and turned stone by stone, gx, gy: its change from pixel to
// pixel, PM: how the unit is turned, joint: share of mortar.
void closeUp(int mat, vec2 q, vec2 gx, vec2 gy, mat2 PM, vec3 T, vec3 B, float joint, inout vec3 alb, inout vec3 N, inout float rough) {
#ifdef NO_GRAIN
    return;
#endif
    float px = sqrt(length(gx) * length(gy)); if (px > .0075) return; vec4 d = texelFetch(uMat, ivec2(3, joint > .5 ? CONCR : mat), 0); float lim = d.y < 2.9 ? .0075 : .0044; if (d.x < .5 || px > lim) return;      // the sheets with stones in them are seen from farther
    float k = 1. - smoothstep(lim * .45, lim, px); vec3 at = vec3(q * d.y, floor(d.x)); vec4 n = nrmG(at, gx * d.y, gy * d.y); alb *= max(mix(vec3(1.), textureGrad(uAlb, at, gx * d.y, gy * d.y).rgb / .30, d.w * k), vec3(.15));
    n.xy = (n.xy * 2. - 1.) * PM * (d.z * k); N = normalize(N + T * n.x + B * n.y); rough = clamp(rough * mix(1., n.b * 2., k), .04, 1.);
}
// the same for metal and its coats, whose shapes are round: laid on along the axis the surface faces most
void closeMetal(int mat, inout vec3 alb, inout vec3 N, inout float rough) {
    vec3 n = abs(vLN), p = vL; vec2 q; vec3 T, B; if (n.z > max(n.x, n.y)) { q = p.xy; T = vec3(1., 0., 0.); B = vec3(0., 1., 0.); } else if (n.x > n.y) { q = p.yz; T = vec3(0., 1., 0.); B = vec3(0., 0., 1.); } else { q = p.xz; T = vec3(1., 0., 0.); B = vec3(0., 0., 1.); }
    T.xy = vec2(T.x * vYaw.x - T.y * vYaw.y, T.x * vYaw.y + T.y * vYaw.x); B.xy = vec2(B.x * vYaw.x - B.y * vYaw.y, B.x * vYaw.y + B.y * vYaw.x);
#ifdef INST
    q += vI.z * vec2(7.3, 3.1);
#endif
    vec2 gx = dFdx(q), gy = dFdy(q); closeUp(mat, q, gx, gy, mat2(1.), T, B, 0., alb, N, rough);
}
// what is left of the relief of the coarse sheet close by, where the fine one has taken over: its lumps are too even to be looked at from a foot away
float calm(int mat, vec2 gx, vec2 gy) { float px = sqrt(length(gx) * length(gy)); return px > .0038 ? 1. : 1. - fract(texelFetch(uMat, ivec2(3, mat), 0).x) * (1. - smoothstep(.0016, .0038, px)); }
// varnished oak in its own honey brown (Journalism, Philosophy: sept 132, kid 1750); the sheet is oak stained red. A light tint greener than red asks for it; no other wood has one
void oak(vec3 c, vec3 tint, inout vec3 alb) { alb *= mix(vec3(1.), vec3(1.05, 1.5, 1.45) * mix(1., clamp(c.g / .039, .3, 1.8), .6), smoothstep(1.015, 1.05, tint.g / max(tint.r, 1e-3)) * step(.3, tint.r)); alb.gb = max(alb.gb, alb.r * vec2(.27, .13)); alb = mix(alb, dot(alb, vec3(.30, .45, .25)) * vec3(1.12, 1.02, .90), .85 * smoothstep(1.08, 1.13, tint.g / max(tint.r, 1e-3)) * step(.3, tint.r)); }      // stained wood is never pure red (sept 1366: green .40, blue .22 of the red); the greener tints: boards that have gone silver grey
void oldDeck(vec3 c, vec3 tint, inout vec3 alb) { alb = mix(alb, vec3(.435, .485, .475) * tint.r * (.62 + .38 * clamp(c.g / .039, .2, 1.9)), smoothstep(1.23, 1.28, tint.g / max(tint.r, 1e-3)) * step(.3, tint.r)); }      // the greenest: treads bleached almost white by sun and salt (feb21 852, 856)
// joints of paving: open, and deeper than they are wide, so that little of the sun and half of the sky reach the sand in them (kid 140, 1274, 2170; tour 1236). jt: share of joint in this pixel
void openJoint(float jt, vec3 gN, inout vec3 N, inout float ao, inout float sunVis) {
    N = normalize(mix(N, gN, .55 * min(1., jt * 2.5)));      // the worn arris is dusty too: no bright line along it
    if (uSunCol.w > 0.) { float z = max(uSunDir.z, .05); sunVis *= 1. - .85 * jt * min(1., 1.5 * sqrt(max(0., 1. - z * z)) / z); } ao *= 1. - .35 * jt;
}
// distance to the edge of the hexagon at q (m, on the sheet of tools/cook_ground.py) and the way outward
vec3 hexEdge(vec2 q) {
    const float A = .2035, C = .1780625; vec2 a = mod(q - vec2(.5 * C, .25 * A) + vec2(C, .5 * A), vec2(2. * C, A)) - vec2(C, .5 * A), b = mod(q - vec2(1.5 * C, .75 * A) + vec2(C, .5 * A), vec2(2. * C, A)) - vec2(C, .5 * A); vec2 s = vec2(.8660254, .5);
    float da = .5 * A - max(abs(a.y), dot(abs(a), s)), db = .5 * A - max(abs(b.y), dot(abs(b), s)); if (db > da) { a = b; da = db; } return vec3(da, sign(a) * (abs(a.y) > dot(abs(a), s) ? vec2(0., 1.) : s));
}
// blocks worn round: the joint between them a finger wide and dark, the rim sloping into it, dirt on it over patches of some metres
void hexRim(vec2 q, vec2 p, vec3 gN, float px, inout vec3 alb, inout vec3 N, inout float ao, inout float sunVis) {
    vec3 e = hexEdge(q); float n = px < .02 ? vnoise(q * 90.) - .5 : 0., b = vnoise(p * 9.) * .6 + vnoise(p * 2.7 + 40.) * .4, shut = smoothstep(.40, .62, vnoise(p * .23 + 61.) * .7 + vnoise(p * 1.3 + 8.) * .3), w = (.0008 + .0013 * b * b) * (1. - .75 * shut), d = e.x + n * .003, jt = clamp((w - d) / px + .5, 0., 1.) * min(1., 2. * w / px), near = 1. - smoothstep(.012, .05, px), dirty = smoothstep(.36, .68, vnoise(p * .37 + 5.) * .7 + vnoise(p * 1.9) * .3);
    float rim = (1. - smoothstep(.0015, .0055 + .009 * b * dirty + .008 * n, d)) * near; alb *= 1. - rim * (.03 + .20 * dirty) * (1. - .7 * shut); alb = mix(alb, vec3(.020, .019, .019), mix(.84, .36, shut) * jt); N = normalize(N + vec3(e.yz, 0.) * .26 * (1. - smoothstep(.003, .014, d)) * near); openJoint(jt * .35, gN, N, ao, sunVis);
}
// washed concrete: single dark stones among the pale gravel (kid 182)
void pebbles(vec2 p, float px, inout vec3 alb) { if (px < .02) alb *= 1. - .55 * spots(p + 6.1, .055, .003, .008, .55, px) - .45 * spots(p + 2.7, .31, .007, .017, .6, px); }
// clinker of the plazas over Amsterdam Avenue: scorched bars across each brick, of any width, brown to nearly black. q: the place turned to the brick, x along it
void clinker(vec2 q, vec2 r, float px, float near, inout vec3 alb) {
    float f = clamp(1.6 - px * 90., 0., 1.) * near; if (f <= 0.) return; float u = q.x * 31. + r.x * 97. + .5 * vnoise(q * vec2(9., 23.) + r * 40.), k = vnoise(vec2(u, r.y * 71.)) * .7 + vnoise(vec2(u * 2.7, r.x * 53.)) * .3;
    float d = smoothstep(.50, .74, k + .16 * (r.y - .5)); alb *= mix(vec3(1.055, 1.059, 1.055), vec3(.76, .74, .76), f * d * (.45 + .55 * fract(r.x * 13.7)) + (1. - f) * .186);      // the mean stays where it is
}
