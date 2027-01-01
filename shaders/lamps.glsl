// Light of the lamps at any hour: how a lamp throws it, and what stands in its way (src/lampshade.cpp lays the pictures of its surroundings into the maps of the sun, which are idle by then).
// l2: first of its six pictures + 1024 x map, how far they have faded in, kind (1 lantern or globe, 2 street lamp that shines downward only), how far it reaches
float hgMoon(float mu, float g) { float d = 1. + g * g - 2. * g * mu; return (1. - g * g) / (12.566 * d * sqrt(d)); }      // haze and thin cloud round the moon
vec3 moonSky(vec3 D, float clear) {      // a grey ball lit by the sun from wherever that stands; thin cloud before it glows. clear: what the clouds let through
    float m = dot(D, uMoon.xyz), l = 0.; vec3 e = D - uMoon.xyz * m; float r2 = dot(e, e) / (.00452 * .00452); if (m > 0. && r2 < 1.) { vec3 n = e / .00452 - uMoon.xyz * sqrt(1. - r2); l = clear * sqrt(sat(dot(n, uSunDir.xyz) * 1.2)) * smoothstep(1., .85, r2) * (.72 + .28 * smoothstep(-.3, .3, sin(n.x * 5. + 1.) * sin(n.z * 4. + n.y * 3.))); }
    if (m > .7) l += (.5 - .5 * dot(uMoon.xyz, uSunDir.xyz)) * 6.4e-5 * (hgMoon(m, .90) * .5 + hgMoon(m, .6)) * mix(.10, 1., sat((1. - clear) * 3.) * smoothstep(0., .25, clear)); return vec3(1., .93, .80) * (uMoon.w * l);
}
float lampThrow(float kind, float down) {      // against a lamp that shines alike to all sides; down: 1 straight below
    if (kind > 6.5) kind = 2.; if (kind > 5.5) return .654 * mix(.55, 1.12, smoothstep(-.9, .1, down)); if (kind > 4.5) kind = 1.; if (kind > 3.5) return 0.; if (kind > 2.5) return 2.6 * smoothstep(.05, .5, -down) * (uYear.x > .952 || uYear.x < .235 ? 0. : 1.);      /* the basins are dry and dark from the middle of December to the end of March (the days are a guess) */
    return kind > 1.5 ? smoothstep(-.06, .48, down) * mix(1.95, 1.5, smoothstep(.35, 1., down)) /* it goes out slowly over the last thirty degrees below the level of the lamp: cut off within thirteen, it drew a straight line across every house */ : mix(.55, 1.12, smoothstep(-.9, .1, down));      // under a cap a little less goes up
}
float lampDepth(vec2 u, vec2 tile, float R, float map) { vec2 p = (tile + clamp(u, .5 / R, 1. - .5 / R)) * R / SMN; return textureLod(uSM, vec3(p, map), 0.).r; }
// share of the lamp seen from P; x for anything solid, y what still comes through leaves
vec2 lampSeen(vec3 P, vec3 N, vec3 C, float reach, vec4 l2, float rnd, bool crown) {
    if (l2.y <= 0.) return vec2(1., 0.);
    float map = floor(l2.x / 1024.), first = l2.x - map * 1024., R = map < .5 ? SMN / 8. : SMN / 16.; vec3 D = P - C; float m = max(abs(D.x), max(abs(D.y), abs(D.z))); D += N * (crown ? 0. : .015 + m * 2.4 / R * (1.3 - abs(dot(N, D)) / max(length(D), .01))); vec3 A = abs(D);
    float w, c; vec2 u; if (A.z >= A.x && A.z >= A.y) { w = A.z; c = D.z > 0. ? 4. : 5.; u = vec2(D.z > 0. ? -D.x : D.x, D.y); } else if (A.x >= A.y) { w = A.x; c = D.x > 0. ? 0. : 1.; u = vec2(D.x > 0. ? -D.y : D.y, D.z); } else { w = A.y; c = D.y > 0. ? 2. : 3.; u = vec2(D.y > 0. ? D.x : -D.x, D.z); }
    const float n = .36; if (w < n + .02) return vec2(1., 0.); float f = reach + 1.; u = u / (w * 1.06) * .5 + .5; float t = first + c, row = SMN / R; vec2 tile = vec2(mod(t, row), floor(t / row)); float s = 0., thr = 0.;
    float rad = (map < .5 ? 2.2 : 1.1) / R, K = f * n / (f - n), z0 = f / (f - n);      // depth = z0 - K / w
    int n2 = TIER < 1 ? 1 : map < .5 && dot(P - C, P - C) < 81. ? 4 : 2; float one = 1. / float(n2);      /* with two looks the edges of shadows broke up into black grains while one walked; a lamp more than nine metres away is too weak for its grain to be seen, and gets two */
    for (int i = 0; i < 4; i++) { if (i >= n2) break; float d = lampDepth(u + vogel(i, n2, rnd) * rad, tile, R, map), b = K / max(z0 - d, 1e-5); if (crown) { float in_ = w - .12 - b; if (in_ <= 0.) s += one; else thr += one * exp(-in_ * .9); } else s += b > w - .03 - w * w * .0012 ? one : 0.; }
    return mix(vec2(1., 0.), vec2(s, thr), l2.y);
}
// Green leaves and grass under warm lamps are a dull olive in the photographs of 4 and 5 December (turf under the strung trees 117 115 63), red as strong as green: what the colour of a green leaf is multiplied by
vec3 lampLeaf(vec3 alb) { float k = smoothstep(1., 1.25, alb.g / max(alb.r, .001)), l = dot(alb, vec3(.3, .6, .1)); return mix(vec3(1.), mix(alb, l * vec3(1.02, 1., .55), .72) / max(alb, vec3(1e-4)) * 1.12, k); }
vec3 lampLight(vec3 P, vec3 N, vec3 V, vec3 alb, vec3 T, vec3 f0, float a, float metal, int cls, bool crown, float ao, float rnd) {
    ivec2 G = ivec2(textureSize(uLG, 0).x / 7, textureSize(uLG, 0).y), cell = ivec2((P.xy - uGrid.xy) * uGrid.z); if (any(lessThan(cell, ivec2(0))) || any(greaterThanEqual(cell, G))) return vec3(0); bool old = uHour.w < .5; if (old) cell.x += G.x * 3; uvec4 A = texelFetch(uLG, cell, 0); if (A.x == 0u) return vec3(0); vec3 col = vec3(0);
    if (cls == 2 && !old) { float k = smoothstep(1., 1.25, alb.g / max(alb.r, .001)); alb *= mix(vec3(1), crown || N.z < .3 ? vec3(1.06, .88, 1.20) : vec3(1.30, 1.10, 1.75), k); T *= mix(vec3(1), vec3(1.05, .72, 1.), k); }      // green leaves under a lamp are a dull olive in the photographs (red about as strong as green), not lime; grass between the lamps of College Walk is a quarter lighter than that on 5 December, and less yellow
    if (!old) gSun = 1.;      // dry brick and stone gleam no more under a lamp than in the sun
    for (int i = 0; i < (old || TIER < 1 ? 8 : 16); i++) {      // four at a time: few patches have more than eight
        int q = i & 3; if (i > 0 && q == 0) A = texelFetch(uLG, cell + ivec2(G.x * (i < 8 ? 1 : i / 4 + 3), 0), 0); uint id = A[q]; if (id == 0u) break; int k = int(id) - 1; vec4 l0 = texelFetch(uLights, ivec2(0, k), 0); vec4 l2 = texelFetch(uLights, ivec2(2, k), 0); if (!old) l0.w = l2.w; vec3 L = l0.xyz - P; float d2 = dot(L, L);
        if (!old && l2.z > 3.5 && l2.z < 4.5) { if (N.z > .5 && d2 < 9.) { float y = L.y / .24, x2 = L.x * L.x; y *= y; col += alb / PI * texelFetch(uLights, ivec2(1, k), 0).rgb * (LAMPS * exp(-y * y) * (exp(-x2 * 4.) + .13 * exp(-x2 * .45))); } continue; }      // the bright strip along the edge of the plaza: a course of stone half a metre wide, with brighter lengths on it
        float w = d2 / (l0.w * l0.w); w = sat(1. - w * w); w *= w; if (w <= 0.) continue; float dl = sqrt(d2); L /= dl; float nl = dot(N, L); if (!old && nl <= 0. && cls != 2) continue;
        vec4 l1 = texelFetch(uLights, ivec2(1, k), 0); if (l1.w > SWITCH) continue; if (!old) { w *= lampThrow(l2.z, L.z); if (l2.z > 6.5) l1.rgb *= vec3(1., 1.0625, 1.179); } if (!old && fract(l2.z) > .004) l1.rgb *= mix(vec3(1., .946, .89), vec3(1., 1.162, 1.478), fract(l2.z) * 2.5);      /* a campus post, orange-white to neutral: src/lamptone.h; a street lamp, 3500 K */ if (!old && l2.z < 1.5 && fract(l2.z) > .004) w *= mix(.10, 1., smoothstep(.055, .12, dot(l0.xy - P.xy, l0.xy - P.xy)));      /* the iron seat of the glass shades its own post (4 Dec 2026) */
        if (w <= 0.) continue; vec2 s = uHour.w > .5 && uSunCol.w <= 0. ? lampSeen(P, N, l0.xyz, l0.w, l2, rnd + float(i) * .37, crown) : vec2(1., 0.); if (s.x + s.y <= 0.) continue;
        float aa = min(1., a + .16 / (2. * dl)); vec3 c = brdf(N, V, L, alb, f0, aa, metal, cls == 2, T * .5) * s.x; if (s.y > 0.) c += T / PI * .5 * s.y;      /* T: what the leaf lets through (leaf.glsl) */ if (!old && l2.z > 2.5 && l2.z < 3.5) { d2 += .45; if (SEASON > .5) w *= .55 + .9 * vnoise(P.xy * 5. + vec2(P.z * 4. - TIME * .7, TIME * .5)); }      /* no point but a pane under water, and that moves */      /* no nearer than the skin of its glass: a neck of iron right under it is no brighter than what stands at half a metre */ col += c * l1.rgb * (LAMPS * w / max(d2, old ? .06 : .32) * mix(1., ao, .6));
    }
    gSun = 0.; return col;
}
// Buildings lit from below by rows of floodlights at their feet: Butler's front amber; Dodge and Hamilton Halls towards College Walk from the small lamps on the lawns, while the strings burn in its trees (photograph of 4 December: at the foot the stone is no brighter than the paving; on 5 December, from the terrace, the whole front above the trees glows evenly in a greenish yellow, half as bright as the fountain's lit pedestal; on 9 September that side is dark); Low's columns pale.
float hallGlow(vec3 P, vec3 N, float y, float x0, float x1) { float q = y - P.y; return q < 0. || q > 22. || P.x < x0 - 1.5 || P.x > x1 + 1.5 ? 0. : smoothstep(44., 52., P.z) * smoothstep(90., 60., P.z) * smoothstep(22., 14., q) * smoothstep(0., 2., q) * sat(dot(N, vec3(0., .95, -.30)) * 1.1); }      // even from the arches to the cornice
vec3 floods(vec3 P, vec3 N) {
    return vec3(1., .69, .38) * 150. * flood(P, N, 1., -203., 41.9, -41., 40.) + vec3(1., .96, .46) * (uGrid.w > 0. ? 44. * (hallGlow(P, N, -113.6, 54.5, 117.6) + 2.4 * hallGlow(P, N, -112.8, -118.5, -54.6)) : 0.) + vec3(1., .80, .50) * 90. * flood(P, N, -1., -38.5, 49., -17., 17.)
        + vec3(1., .86, .64) * (P.z > 77.3 && dot(P.xy, P.xy) < 270. ? 26. * smoothstep(92., 78., P.z) * .7 * sat(.45 + .75 * dot(N.xy, P.xy) / max(length(P.xy), 1.)) : 0.);      // the drum and foot of its dome from lamps on the roof (a guess: no night picture of ours shows it)
}
// All the lamps farther off, from a table with one entry to 8 m (lampGrid in lampshade.cpp): on open ground together a lux or two.
vec3 lampsFar(vec3 P, vec3 N) {
    ivec2 G = ivec2(textureSize(uLG, 0).x / 7, textureSize(uLG, 0).y); vec2 q = (P.xy - uGrid.xy) * uGrid.z - .5, f = fract(q); ivec2 c = ivec2(floor(q)); if (any(lessThan(c, ivec2(0))) || any(greaterThanEqual(c + 1, G))) return vec3(0); float E = 0.;
    for (int i = 0; i < 4; i++) { ivec2 o = ivec2(i & 1, i >> 1); vec4 t = vec4(texelFetch(uLG, c + o + ivec2(G.x * 2, 0), 0)); float S = t.x / 256., H = t.y / 1024., h = P.z - (t.w / 128. - 100.); vec2 V = (vec2(mod(t.z, 256.), floor(t.z / 256.)) - 127.5) / 127.; vec2 g = mix(1. - f, f, vec2(o)); float up = 1. / (1. + max(0., h - 3.) * max(0., h - 3.) * .004); E += g.x * g.y * (H * (1. + 3.2 * exp(-H / 12.)) * max(0., N.z) * smoothstep(4.5, 2., h) + S * up * max(0., .20 * length(N.xy) + .55 * dot(V, N.xy))); }
    return vec3(1., .92, .76) * E * 2.4;      // twice what the lamps alone give: walls and paving throw it on, and the photograph of 5 December wants it; where few lamps stand near, on the plaza, still more
}
// The lamps of vehicles under way (Renderer::sendCarLamps). Head lamps: a low beam, about 15 degrees to either side, 7 downward, cut off at the horizon; behind: a red glow; a bus: its lit panes, which leave the road close beside it dark.
uniform vec4 uBeam[48]; uniform int uBeams;
vec3 carLight(vec3 P, vec3 N, vec3 V, vec3 alb, vec3 T, vec3 f0, float a, float metal, int cls, float ao) {
    vec3 col = vec3(0.); gSun = 1.;
    for (int i = 0; i < (TIER < 1 ? 5 : 16); i++) {
        if (i >= uBeams) break; vec4 b0 = uBeam[i * 3]; vec3 D = P - b0.xyz; vec4 b2 = uBeam[i * 3 + 2]; float d2 = dot(D, D); if (d2 > b2.w * b2.w) continue; vec4 b1 = uBeam[i * 3 + 1]; float w = 1. - d2 / (b2.w * b2.w); w *= w;
        bool bus = b0.w > 1.5; vec3 L = vec3(0.); float g = 0., a1 = 0.; if (bus) { L = b1.xyz * clamp(dot(D, b1.xyz), -5., 5.) - D; float d = length(L), h = length(L.xy); if (h < b1.w) continue; L /= d; float up = smoothstep(-1.5, -.9, D.z * b1.w / h); if (up <= 0.) continue; g = w * up * .5 / (d * (d + 5.)); a1 = min(1., a + .3); }
        else if (dot(D, b1.xyz) < -.3) continue; vec3 side = normalize(vec3(-b1.y, b1.x, 0.));
        bool one = bus || (d2 > 64. && a > .2);      // far off on dry ground the two are one
        for (float s = one ? 0. : -1.; s < (one ? .5 : 2.); s += 2.) {
            if (!bus) {      // brdf() stands here once for all: Microsoft's compiler writes it out for each place
            vec3 q = D - side * (s * b1.w); float f = dot(q, b1.xyz); if (f < .03) continue; float r2 = dot(q, q), r = sqrt(r2);
            if (b0.w > .5) g = 4. * f / r; else { float x = dot(q, side) / f, y = (q.z - b1.z * f) / f; g = 119. * exp(-x * x * 6.4 - y * y * 34.7) * smoothstep(.022, -.006, y) + .10 * f / r; }
            g *= (one ? 1. : .5) * w / max(r2, .04); if (g * b2.r < .5 || (cls != 2 && dot(N, q) >= 0.)) continue;      // less than a twentieth of a lux
            L = -q / r; a1 = min(1., max(a, .10) + .10 / r); }
            col += brdf(N, V, L, alb, f0, a1, metal, cls == 2, T * .5) * b2.rgb * (g * mix(1., ao, .6));
        }
    }
    gSun = 0.; return col * LAMPS;
}
