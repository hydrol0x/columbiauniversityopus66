// Two things the glass passes draw besides panes in frames.
// The debris net over the sunken yard west of Uris Hall (area_netting.cpp), drawn in the glass passes: vE.w = 5, vUV in metres along the net. Knotted diamond mesh, 45 mm from knot to knot, of 2.6 mm twine.
// What a cord covers is worked out exactly over the pixel, so that from afar an even thin tone is left and nothing shimmers; near by the twine is round and laid, and has its knots.
const float NMESH = .045, NCORD = .0026;
float cords(float x, float w, float f) { vec2 q = (vec2(x) + vec2(.5, -.5) * f) / NMESH + .5 * w / NMESH, i = floor(q) * w + min(fract(q) * NMESH, vec2(w)); return (i.x - i.y) / f; }
// How much sun reaches a place of the net. The map of heights that panes ask (sunny) has cells of half a metre and more, whose corners stood in the net like the teeth of a saw. So the two walls beside it are worked out exactly:
// the ramp's (its top as in area_northplaza.cpp, TE) and the terrace's parapet with its openings and piers (b_uris_terrace.cpp); the map is asked only for what stands beyond them, its cells spread by noise.
float netSun(vec3 p) {
    vec3 d = uSunDir.xyz; if (uSunCol.w <= 0. || d.z <= 0.) return 0.; float k = 1.;
    if (d.x < -.02) { float t = max(p.x + 43.42, 0.) / -d.x, y = p.y + d.y * t, top = y < 100. ? mix(47.38, 47.44, sat((y - 97.9) / 2.1)) : y < 110. ? mix(47.44, 47.73, (y - 100.) * .1) : mix(47.73, 48.01, sat((y - 110.) / 7.)); k = smoothstep(-1., 1., (p.z + d.z * t - top) / (.012 + .005 * t)); p += d * min((p.x + 45.) / -d.x, 14.); }
    else if (d.x > .02) { float t = max(-40.56 - p.x, 0.) / d.x, z = p.z + d.z * t, s = 123.63 - p.y - d.y * t, w = .012 + .005 * t; float pier = smoothstep(-w, w, .275 - abs(s - 1.7406 * floor(s / 1.7406 + .5))); k = max(smoothstep(48.65 - w, 48.65 + w, z), smoothstep(47.89 - w, 47.89 + w, z) * smoothstep(48.45 + w, 48.45 - w, z) * (1. - pier)); p += d * min((-39.4 - p.x) / d.x, 14.); }
    if (k <= 0.) return 0.; vec2 j = gl_FragCoord.xy + 5.588 * mod(FRAME, 64.); float c = 0.; for (int i = 0; i < 2; i++) { gJ = vec3(ign(j + 19.7 * float(i)), ign(j + 31.7 + 19.7 * float(i)), 0.) - .5; c += sunny(p, vec3(0., 0., 1.)) ? .5 : 0.; } return k * c;
}
void netCloth(vec3 V, vec3 N) {
    float nv = max(abs(dot(N, V)), .03), dist = length(uCam.xyz - vP); vec2 g = vec2(vUV.x + vUV.y, vUV.x - vUV.y) * .70711; g += (vec2(vnoise(vUV * 1.9), vnoise(vUV * 1.9 + 31.)) - .5) * .030 + (vec2(vnoise(vUV * 9.), vnoise(vUV * 9. + 7.)) - .5) * .006;      // a net never hangs square
    vec2 a = dFdx(g), b = dFdy(g), f = max(abs(a) + abs(b), vec2(1e-4)); vec3 P = dFdx(vP), Q = dFdy(vP); float D = a.x * b.y - a.y * b.x; D = abs(D) < 1e-12 ? 1e-12 : D; vec3 A = normalize((P * b.y - Q * a.y) / D), B = normalize((Q * a.x - P * b.x) / D);
    vec2 w = min(NCORD * vec2(length(V - B * dot(V, B)), length(V - A * dot(V, A))) / nv, vec2(NMESH)), c = vec2(cords(g.x, w.x, f.x), cords(g.y, w.y, f.y)); float px = max(f.x, f.y), k = 1. - (1. - sat(c.x)) * (1. - sat(c.y));
    vec2 h = (fract(g / NMESH + .5) - .5) * NMESH; float kn = NCORD * 1.15, r = length(h - (hash22(floor(g / NMESH + .5)) - .5) * .001), d = sat((kn - r) / px + .5) * sat(2. * kn / px) * smoothstep(9., 5., dist); k = max(k, max(d, .02)); if (uPass == 0) { o = vec4(vec3(1. - k), 1.); return; }
    vec3 M = N; float lay = 1.; float near = smoothstep(.0030, .0008, px); if (near > 0.) { bool u = abs(h.x) / w.x < abs(h.y) / w.y; float t = clamp((u ? h.x / w.x : h.y / w.y) * 2., -1., 1.); vec3 C = u ? A : B; if (d > .5) { t = 0.; M = normalize(N * .6 + (A * h.x + B * h.y) / kn); } else M = normalize(N * sqrt(1. - t * t * .9) + C * t); lay = mix(1., .72 + .5 * abs(fract((u ? g.y : g.x) * 260. + t * .35) - .5) * 2., near * smoothstep(.0009, .0004, px)); M = normalize(mix(N, M, near)); }
    vec3 E = giE(giFetch(vP + N * .5), M); float nl = dot(M, uSunDir.xyz); E += uSunCol.rgb * netSun(vP) * (mix(.32, max(nl, 0.), near) + .05) / PI; vec3 dye = vC.rgb * vC.rgb * (.85 + .35 * vnoise(vUV * .7)); dye = mix(dye, vec3(.16, .15, .13), .03 + .07 * vnoise(vUV * 3.3)); o = vec4(dye * lay * E * k, 1.);
}
// Clear glass of a revolving door (revolver.cpp): vE.w = 6, vUV in metres on the sheet, vE.xy its size, vE.z a number of its own. The curved sheets carry round normals, so that what they mirror is drawn together as on a real drum;
// unlike the plain panes it has no bloom of its own, for one looks through four or five sheets of it at a time.
void doorGlass(vec3 V, vec3 N0) {
    vec3 ddx = dFdx(vN), ddy = dFdy(vN), bend = dot(ddx, ddx) > dot(ddy, ddy) ? ddx : ddy; if (dot(N0, vN) < 0.) bend = -bend;
    vec3 T = normalize(vec3(-N0.y, N0.x, 0.)); float nv = sat(dot(N0, V)), dist = length(uCam.xyz - vP), px = dist * 1.1 / PIXH / max(nv, .15), id = vE.z * 37.; vec2 S = vE.xy * 10.2;
    float dirt = dist > 25. ? 0. : .35 * (1. - pow(1. - grime(vUV, S, .010, .1, id, .35, uPass == 0 ? max(px, .0199) : px), 1. / max(nv, .4))); float hand = dist > 9. ? 0. : .05 * smoothstep(.55, .85, vnoise(vUV * vec2(9., 7.) + id)) * smoothstep(.5, .9, vUV.y) * smoothstep(1.7, 1.2, vUV.y); dirt = sat(dirt + hand);
    float F = .058 + .942 * pow(1. - nv, 5.); F *= 1. - dirt; if (uPass == 0) { o = vec4(mix(vC.rgb * vC.rgb, vec3(.70, .86, .80) * vC.rgb * vC.rgb, pow(1. - nv, 3.)) * (1. - F) * (1. - dirt), 1.); return; }
    vec2 w = (vec2(vnoise(vUV * 1.9 + id), vnoise(vUV * 1.9 + id + 23.)) - .5) * .006; vec3 N = normalize(N0 + T * w.x + vec3(0., 0., w.y)), R = reflect(-V, N), sky; bool hit; float far; vec3 col = mirrorTrace(vP, N0, R, dist, hit, sky, far); col = lampsIn(col, vP, R, hit ? far : 1e4, dist);
    // the drum squeezes half the campus into a hand's breadth: single rays pick needles out of it, so the bent sheets gather a few over the width of three pixels, as the unevenness of bent glass does
    float cl = length(bend); if (cl > .0006) { vec3 B = bend * min(1., .16 / cl); float n = 1.; for (int k = 0; k < 4; k++) { float t = (float(k) - 1.5) * .8 + (k > 1 ? .4 : -.4); vec3 M = normalize(N + B * t), Q = reflect(-V, M), s2; bool h2; float f2; if (dot(M, V) < .02) continue; vec3 c = mirrorTrace(vP, N0, Q, dist, h2, s2, f2); col += min(lampsIn(c, vP, Q, h2 ? f2 : 1e4, dist), vec3(4000.)); n += 1.; } col /= n; }
    o = vec4(min(col * F + dirtLit(dirt, N0, dist), vec3(4000.)), 1.);
}
