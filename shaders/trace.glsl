// What a pane at P mirrors of the campus: the ray R is followed through the 1 m map of mirror.cpp (roof heights, wall colours, bare crowns). hit: it meets a building; sky: what stands behind everything
uniform sampler2D uHgt, uWall, uRoof; uniform vec4 uMap;
float roofZ(vec2 p) { return textureLod(uHgt, (p - uMap.xy) * uMap.zw, 0.).r; }
vec3 mirrorTrace(vec3 P, vec3 N, vec3 R, float dist, out bool hit, out vec3 sky, out float far) {
    float rh = max(length(R.xy), 1e-3), s = R.z / rh; vec2 e = R.xy / rh; vec3 col; float st = 4. / max(4., abs(s)), t = .35 * st, tp = 0., tau = 0.; hit = false; bool lean = N.z > .3 && N.z < .95; vec2 q = P.xy + N.xy * (lean ? .1 : .7); bool out_ = lean || P.z >= roofZ(q); float z = P.z, tb = 0., cover = 0., pn = max(dot(e, N.xy), .02);      // cover: how far from the wall the ray is when it comes out from under a roof: a portico, an arcade
    for (int i = 0; i < 44; i++) {
        tp = t; t += max(.8, t * .115) * st; vec2 h = q + e * t; vec2 uv = (h - uMap.xy) * uMap.zw; z = P.z + s * t; if (min(uv.x, uv.y) < 0. || max(uv.x, uv.y) > 1. || (s > 0. && z > 190.)) break;
        vec4 m = textureLod(uHgt, uv, 0.); if (z >= m.x) out_ = true; else if (out_) { hit = true; break; } else { cover = pn * t; if (cover > 14. || (cover > 3.4 && z > m.x - 2.4)) { cover = 99.; break; } } if (m.w > 0. && z < m.y && z > m.z) { tau += m.w * (t - tp); if (tb == 0.) tb = t; }
    }
    sky = skyPane(skyL(vec3(R.xy, abs(R.z) + .01), 0.));
    if (cover > 50.) col = vec3(0); else if (hit) {
        for (int i = 0; i < 6; i++) { float m = .5 * (t + tp); if (P.z + s * m < roofZ(q + e * m)) t = m; else tp = m; }
        vec2 h = q + e * t, sg = sign(e) * 1.2; z = P.z + s * t; float zx = roofZ(h - vec2(sg.x, 0.)), zy = roofZ(h - vec2(0., sg.y)), zt = max(roofZ(h + e * .8), max(roofZ(h + vec2(sg.x, 0.)), roofZ(h + vec2(0., sg.y)))); bool wall = min(zx, zy) < zt - 1.5 && z < zt - .3; vec3 n = !wall ? vec3(0, 0, 1) : zx < zy ? vec3(-sign(e.x), 0, 0) : vec3(0, -sign(e.y), 0);
        vec2 uv = (h - n.xy - uMap.xy) * uMap.zw; vec3 al = wall ? textureLod(uWall, uv, 0.).rgb : textureLod(uRoof, uv, 0.).rgb; al *= al; GI g = giFetch(vec3(h, z) + n * 1.6); vec3 E = giE(g, n); float px = (dist + t / rh) * 1.4 / uRes.y;
        if (wall) { float u = abs(n.x) > .5 ? h.y : h.x; vec2 c = vec2(u / 3.1, (z - min(zx, zy)) / 3.95); vec2 f = abs(fract(c) - vec2(.5, .55)) * vec2(3.1, 3.95); vec2 w = vec2(max(px, .04)); vec2 k = smoothstep(vec2(.58, 1.02) + w, vec2(.58, 1.02) - w, f); al *= 1. - .72 * mix(k.x * k.y, .19, sat(px * 1.2)); }
        if (uSunCol.w > 0.) { float nl = dot(n, uSunDir.xyz); if (nl > 0.) { vec2 se = uSunDir.xy / max(length(uSunDir.xy), .05); float ss = uSunDir.z / max(length(uSunDir.xy), .05), r = 1.5; bool lit = true; for (int i = 0; i < 14 && lit; i++) { r *= 1.42; lit = z + ss * r > roofZ(h + n.xy * 1.5 + se * r); } if (lit) E += uSunCol.rgb * nl / PI; } }
        col = al * E; float od = uFog.x * t; col = mix(col, sky, 1. - exp(-od));
    } else col = sky * smoothstep(-.10, .02, R.z + .02);
    if (tau > 0.) {      // the haze of a bare crown breaks up into boughs and twigs
        float c = 1. - exp(-tau * mix(1., 5., SEASON)), az = atan(e.y, e.x) * tb, el = s * tb; vec2 b = vec2(az, el * .8); vec2 wv = vec2(vnoise(b * .55), vnoise(b * .55 + 17.)) * 2.2; float px = (dist + tb) * 1.4 / uRes.y, r1 = abs(vnoise(b * .62 + wv) - .5), r2 = abs(vnoise(b * 1.9 + wv * 1.6 + 5.) - .5), r3 = abs(vnoise(b * 5.1 + wv * 2.3 + 9.) - .5); float br = max(max(smoothstep(.055, .02, r1), .9 * smoothstep(.09, .04, r2)), .75 * smoothstep(.13, .05, r3)); br = mix(br, .62, sat(px * 4.)); br = mix(br, 1., SEASON * .7);
        col = mix(col, mix(vec3(.085, .075, .07), mix(vec3(.05, .09, .02), vec3(.16, .09, .025), sat(uYear.z)), SEASON) * giE(giFetch(P + N * 2.), vec3(0, 0, 1)), sat(c * 1.55 * br));
    }
    if (cover > 3.) col = mix(col, vec3(.16, .15, .14) * giE(giFetch(P + N * 1.2), N), cover > 50. ? 1. : .72 * smoothstep(3., 6., cover));      // ceiling and columns take most of the sky from the panes under a portico
    far = t; return col;
}
