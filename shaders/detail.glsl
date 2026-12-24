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
// joints of paving: open, and deeper than they are wide, so that little of the sun and half of the sky reach the sand in them (kid 140, 1274, 2170; tour 1236). jt: share of joint in this pixel; h: height of a hexagon,
// whose worn rim holds the dirt over patches of some metres
void openJoint(float jt, float h, vec2 p, float px, vec3 gN, inout vec3 alb, inout vec3 N, inout float ao, inout float sunVis) {
    N = normalize(mix(N, gN, .55 * min(1., jt * 2.5)));      // the worn arris is dusty too: no bright line along it
    if (uSunCol.w > 0.) { float z = max(uSunDir.z, .05); sunVis *= 1. - .85 * jt * min(1., 1.5 * sqrt(max(0., 1. - z * z)) / z); }
    ao *= 1. - .35 * jt; if (h < .97 && px < .03) alb *= 1. - .45 * (1. - smoothstep(.72, .97, h)) * smoothstep(.36, .68, vnoise(p * .37 + 5.) * .7 + vnoise(p * 1.9) * .3);
}
// washed concrete: single dark stones among the pale gravel (kid 182)
void pebbles(vec2 p, float px, inout vec3 alb) { if (px < .02) alb *= 1. - .55 * spots(p + 6.1, .055, .003, .008, .55, px) - .45 * spots(p + 2.7, .31, .007, .017, .6, px); }
