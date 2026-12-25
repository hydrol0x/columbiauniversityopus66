// Two things the glass passes draw besides panes in frames.
// The debris net over the sunken yard west of Uris Hall (area_netting.cpp), drawn in the glass passes: vE.w = 5, vUV in metres along the net. Knotted diamond mesh, 45 mm from knot to knot, of 2.6 mm twine.
// What a cord covers is worked out exactly over the pixel, so that from afar an even thin tone is left and nothing shimmers; near by the twine is round and laid, and has its knots.
const float NMESH = .045, NCORD = .0026;
float cords(float x, float w, float f) { vec2 q = (vec2(x) + vec2(.5, -.5) * f) / NMESH + .5 * w / NMESH, i = floor(q) * w + min(fract(q) * NMESH, vec2(w)); return (i.x - i.y) / f; }
void netCloth(vec3 V, vec3 N) {
    float nv = max(abs(dot(N, V)), .03), dist = length(uCam.xyz - vP); vec2 g = vec2(vUV.x + vUV.y, vUV.x - vUV.y) * .70711; g += (vec2(vnoise(vUV * 1.9), vnoise(vUV * 1.9 + 31.)) - .5) * .030 + (vec2(vnoise(vUV * 9.), vnoise(vUV * 9. + 7.)) - .5) * .006;      // a net never hangs square
    vec2 a = dFdx(g), b = dFdy(g), f = max(abs(a) + abs(b), vec2(1e-4)); vec3 P = dFdx(vP), Q = dFdy(vP); float D = a.x * b.y - a.y * b.x; D = abs(D) < 1e-12 ? 1e-12 : D; vec3 A = normalize((P * b.y - Q * a.y) / D), B = normalize((Q * a.x - P * b.x) / D);
    vec2 w = min(NCORD * vec2(length(V - B * dot(V, B)), length(V - A * dot(V, A))) / nv, vec2(NMESH)), c = vec2(cords(g.x, w.x, f.x), cords(g.y, w.y, f.y)); float px = max(f.x, f.y), k = 1. - (1. - sat(c.x)) * (1. - sat(c.y));
    vec2 h = (fract(g / NMESH + .5) - .5) * NMESH; float kn = NCORD * 1.15, r = length(h - (hash22(floor(g / NMESH + .5)) - .5) * .001), d = sat((kn - r) / px + .5) * sat(2. * kn / px) * smoothstep(9., 5., dist); k = max(k, max(d, .02)); if (uPass == 0) { o = vec4(vec3(1. - k), 1.); return; }
    vec3 M = N; float lay = 1.; float near = smoothstep(.0030, .0008, px); if (near > 0.) { bool u = abs(h.x) / w.x < abs(h.y) / w.y; float t = clamp((u ? h.x / w.x : h.y / w.y) * 2., -1., 1.); vec3 C = u ? A : B; if (d > .5) { t = 0.; M = normalize(N * .6 + (A * h.x + B * h.y) / kn); } else M = normalize(N * sqrt(1. - t * t * .9) + C * t); lay = mix(1., .72 + .5 * abs(fract((u ? g.y : g.x) * 260. + t * .35) - .5) * 2., near * smoothstep(.0009, .0004, px)); M = normalize(mix(N, M, near)); }
    vec3 E = giE(giFetch(vP + N * .5), M); float nl = dot(M, uSunDir.xyz); if (uSunCol.w > 0. && sunny(vP + N * .1, N)) E += uSunCol.rgb * (mix(.32, max(nl, 0.), near) + .05) / PI; vec3 dye = vC.rgb * vC.rgb * (.85 + .35 * vnoise(vUV * .7)); dye = mix(dye, vec3(.16, .15, .13), .03 + .07 * vnoise(vUV * 3.3)); o = vec4(dye * lay * E * k, 1.);
}
// Clear glass of a revolving door (revolver.cpp): vE.w = 6, vUV in metres on the sheet, vE.xy its size, vE.z a number of its own. The curved sheets carry round normals, so that what they mirror is drawn together as on a real drum;
// unlike the plain panes it has no bloom of its own, for one looks through four or five sheets of it at a time.
void doorGlass(vec3 V, vec3 N0) {
    vec3 T = normalize(vec3(-N0.y, N0.x, 0.)); float nv = sat(dot(N0, V)), dist = length(uCam.xyz - vP), px = dist * 1.1 / PIXH / max(nv, .15), id = vE.z * 37.; vec2 S = vE.xy * 10.2;
    float dirt = dist > 25. ? 0. : .35 * (1. - pow(1. - grime(vUV, S, .010, .1, id, .35, uPass == 0 ? max(px, .0199) : px), 1. / max(nv, .4))); float hand = dist > 9. ? 0. : .05 * smoothstep(.55, .85, vnoise(vUV * vec2(9., 7.) + id)) * smoothstep(.5, .9, vUV.y) * smoothstep(1.7, 1.2, vUV.y); dirt = sat(dirt + hand);
    float F = .058 + .942 * pow(1. - nv, 5.); F *= 1. - dirt; if (uPass == 0) { o = vec4(mix(vC.rgb * vC.rgb, vec3(.70, .86, .80) * vC.rgb * vC.rgb, pow(1. - nv, 3.)) * (1. - F) * (1. - dirt), 1.); return; }
    vec2 w = (vec2(vnoise(vUV * 1.9 + id), vnoise(vUV * 1.9 + id + 23.)) - .5) * .006; vec3 N = normalize(N0 + T * w.x + vec3(0., 0., w.y)), R = reflect(-V, N), sky; bool hit; float far; vec3 col = mirrorTrace(vP, N0, R, dist, hit, sky, far); col = lampsIn(col, vP, R, hit ? far : 1e4, dist);
    o = vec4(min(col * F + dirtLit(dirt, N0, dist), vec3(4000.)), 1.);
}
