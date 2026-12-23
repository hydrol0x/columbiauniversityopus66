// Light of the lamps at any hour: how a lamp throws it, and what stands in its way (src/lampshade.cpp lays the pictures of its surroundings into the maps of the sun, which are idle by then).
// l2: first of its six pictures + 1024 x map, how far they have faded in, kind (1 lantern or globe, 2 street lamp that shines downward only), half its width
float lampThrow(float kind, float down) {      // against a lamp that shines alike to all sides; down: 1 straight below
    return kind > 1.5 ? smoothstep(.02, .24, down) * mix(3.1, 1.2, smoothstep(.35, 1., down)) : mix(.55, 1.12, smoothstep(-.9, .1, down));      // under a cap a little less goes up
}
float lampDepth(vec2 u, vec2 tile, float R, float map) { vec2 p = (tile + clamp(u, .5 / R, 1. - .5 / R)) * R / 2048.; return textureLod(uSM, vec3(p, map), 0.).r; }
// share of the lamp seen from P; x for anything solid, y what still comes through leaves
vec2 lampSeen(vec3 P, vec3 N, vec3 C, float reach, vec4 l2, float rnd, bool crown) {
    if (l2.y <= 0.) return vec2(1., 0.);
    float map = floor(l2.x / 1024.), first = l2.x - map * 1024., R = map < .5 ? 256. : 128.; vec3 D = P - C; float m = max(abs(D.x), max(abs(D.y), abs(D.z))); D += N * (crown ? 0. : .015 + m * 2.4 / R * (1.3 - abs(dot(N, D)) / max(length(D), .01))); vec3 A = abs(D);
    float w, c; vec2 u; if (A.z >= A.x && A.z >= A.y) { w = A.z; c = D.z > 0. ? 4. : 5.; u = vec2(D.z > 0. ? -D.x : D.x, D.y); } else if (A.x >= A.y) { w = A.x; c = D.x > 0. ? 0. : 1.; u = vec2(D.x > 0. ? -D.y : D.y, D.z); } else { w = A.y; c = D.y > 0. ? 2. : 3.; u = vec2(D.y > 0. ? D.x : -D.x, D.z); }
    const float n = .36; if (w < n + .02) return vec2(1., 0.); float f = reach + 1.; u = u / (w * 1.06) * .5 + .5; float t = first + c, row = 2048. / R; vec2 tile = vec2(mod(t, row), floor(t / row)); float s = 0., thr = 0.;
    float rad = (map < .5 ? 2.2 : 1.1) / R, K = f * n / (f - n), z0 = f / (f - n);      // depth = z0 - K / w
    for (int i = 0; i < 2; i++) { float d = lampDepth(u + vogel(i, 2, rnd) * rad, tile, R, map), b = K / max(z0 - d, 1e-5); if (crown) { float in_ = w - .12 - b; if (in_ <= 0.) s += .5; else thr += .5 * exp(-in_ * .9); } else s += b > w - .03 - w * w * .0012 ? .5 : 0.; }
    return mix(vec2(1., 0.), vec2(s, thr), l2.y);
}
vec3 lampLight(vec3 P, vec3 N, vec3 V, vec3 alb, vec3 f0, float a, float metal, int cls, bool crown, float ao, float rnd) {
    ivec2 G = ivec2(textureSize(uLG, 0).x / 2, textureSize(uLG, 0).y), cell = ivec2((P.xy - uGrid.xy) * uGrid.z); if (any(lessThan(cell, ivec2(0))) || any(greaterThanEqual(cell, G))) return vec3(0); uvec4 A = texelFetch(uLG, cell, 0); if (A.x == 0u) return vec3(0); uvec4 B = A.w > 0u ? texelFetch(uLG, cell + ivec2(G.x, 0), 0) : uvec4(0u); vec3 col = vec3(0);
    for (int i = 0; i < 8; i++) {
        uint id = i < 4 ? A[i] : B[i - 4]; if (id == 0u) break; int k = int(id) - 1; vec4 l0 = texelFetch(uLights, ivec2(0, k), 0); vec3 L = l0.xyz - P; float d2 = dot(L, L), w = d2 / (l0.w * l0.w); w = sat(1. - w * w); w *= w; if (w <= 0.) continue; float dl = sqrt(d2); L /= dl; float nl = dot(N, L); if (nl <= 0. && cls != 2) continue;
        vec4 l1 = texelFetch(uLights, ivec2(1, k), 0), l2 = texelFetch(uLights, ivec2(2, k), 0); if (l1.w > SWITCH) continue; w *= lampThrow(l2.z, L.z); if (w <= 0.) continue; vec2 s = uHour.w > .5 && uSunCol.w <= 0. ? lampSeen(P, N, l0.xyz, l0.w, l2, rnd + float(i) * .37, crown) : vec2(1., 0.); if (s.x + s.y <= 0.) continue;
        float aa = min(1., a + l2.w / (2. * dl)); vec3 c = brdf(N, V, L, alb, f0, aa, metal, cls == 2) * s.x; if (s.y > 0.) c += alb / PI * vec3(.55, .62, .22) * s.y; col += c * l1.rgb * (LAMPS * w / max(d2, .06) * mix(1., ao, .6));
    }
    return col;
}
