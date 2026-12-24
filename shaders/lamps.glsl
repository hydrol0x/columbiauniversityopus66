// Light of the lamps at any hour: how a lamp throws it, and what stands in its way (src/lampshade.cpp lays the pictures of its surroundings into the maps of the sun, which are idle by then).
// l2: first of its six pictures + 1024 x map, how far they have faded in, kind (1 lantern or globe, 2 street lamp that shines downward only), how far it reaches
float hgMoon(float mu, float g) { float d = 1. + g * g - 2. * g * mu; return (1. - g * g) / (12.566 * d * sqrt(d)); }      // haze and thin cloud round the moon
vec3 moonSky(vec3 D, float clear) {      // a grey ball lit by the sun from wherever that stands; thin cloud before it glows. clear: what the clouds let through
    float m = dot(D, uMoon.xyz), l = 0.; vec3 e = D - uMoon.xyz * m; float r2 = dot(e, e) / (.00452 * .00452); if (m > 0. && r2 < 1.) { vec3 n = e / .00452 - uMoon.xyz * sqrt(1. - r2); l = clear * sqrt(sat(dot(n, uSunDir.xyz) * 1.2)) * smoothstep(1., .85, r2) * (.72 + .28 * smoothstep(-.3, .3, sin(n.x * 5. + 1.) * sin(n.z * 4. + n.y * 3.))); }
    if (m > .7) l += (.5 - .5 * dot(uMoon.xyz, uSunDir.xyz)) * 6.4e-5 * (hgMoon(m, .90) * .5 + hgMoon(m, .6)) * mix(.10, 1., sat((1. - clear) * 3.) * smoothstep(0., .25, clear)); return vec3(1., .93, .80) * (uMoon.w * l);
}
float lampThrow(float kind, float down) {      // against a lamp that shines alike to all sides; down: 1 straight below
    if (kind > 3.5) return 5. * smoothstep(.58, .86, down); if (kind > 2.5) return 2.6 * smoothstep(.05, .5, -down);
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
vec3 lampLight(vec3 P, vec3 N, vec3 V, vec3 alb, vec3 T, vec3 f0, float a, float metal, int cls, bool crown, float ao, float rnd) {
    ivec2 G = ivec2(textureSize(uLG, 0).x / 7, textureSize(uLG, 0).y), cell = ivec2((P.xy - uGrid.xy) * uGrid.z); if (any(lessThan(cell, ivec2(0))) || any(greaterThanEqual(cell, G))) return vec3(0); bool old = uHour.w < .5; if (old) cell.x += G.x * 3; uvec4 A = texelFetch(uLG, cell, 0); if (A.x == 0u) return vec3(0); vec3 col = vec3(0);
    if (cls == 2 && !old) { float k = smoothstep(1., 1.25, alb.g / max(alb.r, .001)); alb *= mix(vec3(1), vec3(1.10, .84, 1.05), k); T *= mix(vec3(1), vec3(1.05, .72, 1.), k); }      // green leaves under a lamp are a dull olive in the photographs (red about as strong as green), not lime
    for (int i = 0; i < (old ? 8 : 16); i++) {      // four at a time: few patches have more than eight
        int q = i & 3; if (i > 0 && q == 0) A = texelFetch(uLG, cell + ivec2(G.x * (i < 8 ? 1 : i / 4 + 3), 0), 0); uint id = A[q]; if (id == 0u) break; int k = int(id) - 1; vec4 l0 = texelFetch(uLights, ivec2(0, k), 0); vec4 l2 = texelFetch(uLights, ivec2(2, k), 0); if (!old) l0.w = l2.w; vec3 L = l0.xyz - P; float d2 = dot(L, L), w = d2 / (l0.w * l0.w); w = sat(1. - w * w); w *= w; if (w <= 0.) continue; float dl = sqrt(d2); L /= dl; float nl = dot(N, L); if (!old && nl <= 0. && cls != 2) continue;
        vec4 l1 = texelFetch(uLights, ivec2(1, k), 0); if (l1.w > SWITCH) continue; if (!old) w *= lampThrow(l2.z, L.z); if (w <= 0.) continue; vec2 s = uHour.w > .5 && uSunCol.w <= 0. ? lampSeen(P, N, l0.xyz, l0.w, l2, rnd + float(i) * .37, crown) : vec2(1., 0.); if (s.x + s.y <= 0.) continue;
        float aa = min(1., a + .16 / (2. * dl)); vec3 c = brdf(N, V, L, alb, f0, aa, metal, cls == 2, T * .5) * s.x; if (s.y > 0.) c += T / PI * .5 * s.y;      /* T: what the leaf lets through (leaf.glsl) */ col += c * l1.rgb * (LAMPS * w / max(d2, .06) * mix(1., ao, .6));
    }
    return col;
}
// Buildings lit from below by rows of floodlights at their feet (the owner's photographs of December): Butler's front amber, Dodge and Hamilton Halls towards College Walk yellow while the strings burn in its trees (on 9 September that side is dark), Low's columns pale.
vec3 floods(vec3 P, vec3 N) {
    return vec3(1., .67, .34) * 200. * flood(P, N, 1., -203., 41.9, -41., 40.) + vec3(1., .84, .24) * (uGrid.w > 0. ? 1050. : 0.) * (flood(P, N, 1., -113.6, 41.2, 54.5, 117.6) + flood(P, N, 1., -112.8, 41.2, -118.5, -54.6)) + vec3(1., .80, .50) * 90. * flood(P, N, -1., -38.5, 49., -17., 17.);
}
// All the lamps farther off, from a table with one entry to 8 m (lampGrid in lampshade.cpp): on open ground together a lux or two.
vec3 lampsFar(vec3 P, vec3 N) {
    ivec2 G = ivec2(textureSize(uLG, 0).x / 7, textureSize(uLG, 0).y); vec2 q = (P.xy - uGrid.xy) * uGrid.z - .5, f = fract(q); ivec2 c = ivec2(floor(q)); if (any(lessThan(c, ivec2(0))) || any(greaterThanEqual(c + 1, G))) return vec3(0); float E = 0.;
    for (int i = 0; i < 4; i++) { ivec2 o = ivec2(i & 1, i >> 1); vec4 t = vec4(texelFetch(uLG, c + o + ivec2(G.x * 2, 0), 0)); float S = t.x / 256., H = t.y / 1024., h = P.z - (t.w / 128. - 100.); vec2 V = (vec2(mod(t.z, 256.), floor(t.z / 256.)) - 127.5) / 127.; vec2 g = mix(1. - f, f, vec2(o)); float up = 1. / (1. + max(0., h - 3.) * max(0., h - 3.) * .004); E += g.x * g.y * (H * max(0., N.z) * smoothstep(4.5, 2., h) + S * up * max(0., .20 * length(N.xy) + .55 * dot(V, N.xy))); }
    return vec3(1., .82, .58) * E * 1.9;      // twice what the lamps alone give: walls and paving throw it on, and the photograph of 5 December wants it
}
