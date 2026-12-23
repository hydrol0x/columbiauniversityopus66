// What a pane at P mirrors of the campus: the ray R is followed through the 1 m map of mirror.cpp (roof heights, wall colours, bare crowns). hit: it meets a building; sky: what stands behind everything
uniform sampler2D uHgt, uWall, uRoof; uniform vec4 uMap;
// The pictures of src/pictures.cpp: what stands round the great glass fronts, drawn once from a point before each. uPicC: that point and where it looks (100 more: trees are in it), uPicR: its part of the sheet
uniform sampler2D uPic, uPicD; uniform int uPicN; uniform vec4 uPicC[10], uPicR[10];
bool gLeafy;      // the picture that was used holds the trees too
// Where the direction d lies on the sheet; false: beyond the edge of the picture
bool picAt(int k, vec3 d, out vec2 uv) { float y = uPicC[k].w; if (y > 50.) y -= 100.; vec2 f = vec2(cos(y), sin(y)); vec2 q = vec2(atan(f.x * d.y - f.y * d.x, dot(f, d.xy)) / PI + .5, (asin(clamp(d.z / length(d), -1., 1.)) + .4363323) / 1.5707963); uv = uPicR[k].xy + q * uPicR[k].zw; return min(q.x, q.y) > .001 && max(q.x, q.y) < .999; }
// The picture taken nearest to the pane at P that faces the same way
int picOf(vec3 P, vec3 N) { int b = -1; float m = 46.; for (int k = 0; k < 10; k++) { if (k >= uPicN) break; float y = uPicC[k].w; if (y > 50.) y -= 100.; vec3 d = P - uPicC[k].xyz; float r = length(vec3(d.xy, d.z * 1.3)); if (r < m && dot(N.xy, vec2(cos(y), sin(y))) > .55) { m = r; b = k; } } return b; }
// Colour and slope of what the picture shows at uv. pane: a window
vec3 picCol(vec2 uv, float lod, out vec3 n, out bool pane) { ivec2 s = textureSize(uPic, 0); float c = floor(texelFetch(uPic, clamp(ivec2(uv * vec2(s)), ivec2(0), s - 1), 0).a * 255. + .5) - 1.; pane = c < 0.; vec2 e = vec2(floor(max(c, 0.) / 17.), mod(max(c, 0.), 17.)) / vec2(14., 16.); n = octDec(e); vec3 a = textureLod(uPic, uv, lod).rgb; return a * a; }
// Distance at uv; along a roof's edge the four texels round it vote, so that the edge runs smooth and not in steps
float picDist(vec2 uv) { vec2 z = vec2(textureSize(uPicD, 0)), q = uv * z - .5, i = floor(q), f = q - i; float sky = 0., m = -1., d = 3e4; for (int k = 0; k < 4; k++) { vec2 o = vec2(k & 1, k >> 1), g = mix(1. - f, f, o); float w = g.x * g.y, t = texelFetch(uPicD, clamp(ivec2(i + o), ivec2(0), ivec2(z) - 1), 0).r; if (t > 2e4) sky += w; else if (w > m) { m = w; d = t; } } return sky > .5 ? 3e4 : d; }
float roofZ(vec2 p) { return textureLod(uHgt, (p - uMap.xy) * uMap.zw, 0.).r; }
vec3 mirrorTrace(vec3 P, vec3 N, vec3 R, float dist, out bool hit, out vec3 sky, out float far) {
    gLeafy = false;
    float rh = max(length(R.xy), 1e-3), s = R.z / rh; vec2 e = R.xy / rh; vec3 col; float st = 4. / max(4., abs(s)), t = .35 * st, tp = 0., tau = 0.; hit = false; bool lean = N.z > .3 && N.z < .95; vec2 q = P.xy + N.xy * (lean ? .1 : .7); bool out_ = lean || P.z >= roofZ(q); float z = P.z, tb = 0., cover = 0., pn = max(dot(e, N.xy), .02), near = .07, tn = -1.;      // cover: how far from the wall the ray is when it comes out from under a roof: a portico, an arcade
    for (int i = 0; i < 44; i++) {
        tp = t; t += max(.8, t * .115) * st; vec2 h = q + e * t; vec2 uv = (h - uMap.xy) * uMap.zw; z = P.z + s * t; if (min(uv.x, uv.y) < 0. || max(uv.x, uv.y) > 1. || (s > 0. && z > 190.)) break;
        vec4 m = textureLod(uHgt, uv, 0.); if (z >= m.x) { out_ = true; float gap = (z - m.x) / (t + 8.); if (gap < near) { near = gap; tn = t; } } else if (out_) { hit = true; break; } else { cover = pn * t; if (cover > 14. || (cover > 3.4 && z > m.x - 2.4)) { cover = 99.; break; } } if (m.w > 0. && z < m.y && z > m.z) { tau += m.w * (t - tp); if (tb == 0.) tb = t; }
    }
    { vec3 u = vec3(R.xy, abs(R.z) + .01); sky = skyPane(skyL(u, 0.)) * skyHeld(u); }      // held back like the sky above (light.frag), or its clouds would stand brighter in the panes than they are
    int own = picOf(P, N); vec2 pu = vec2(0); bool got = false;
    if (own >= 0 && cover < 50.) {      // a point on the ray that the picture shows at its true distance: each look tells how far the next one must be taken
        // the map tells roughly where to look first: at its hit, or where the ray passes closest over a roof, and a little before and behind that; else far away
        vec3 C = uPicC[own].xyz; float t0 = (hit ? t : tn) / rh, tt = t0 > 0. ? t0 : 3000.; bool open = false, seen = false; vec2 u2 = vec2(0); int more = hit ? 0 : t0 > 0. ? 3 : 0; if (uPicC[own].w > 50. && t0 > 0.) more++;
        for (int i = 0; i < 9; i++) {
            vec3 d = P + R * tt - C; if (!picAt(own, d, u2)) break; float s2 = picDist(u2); seen = true;
            if (s2 > 2e4) { open = true; if (more == 0) break; more--; tt = more == 2 ? t0 * .95 : more == 1 ? t0 * 1.05 : 3000.; continue; }
            vec3 X = C + d * (s2 / length(d)); float t2 = max(dot(X - P, R), .5); if (length(X - P - R * t2) < .12 + .006 * s2) { got = true; pu = u2; tt = t2; break; } tt = t2;
        }
        if (!got && seen && !open) { got = true; pu = u2; }      // behind a corner, seen from here: the nearest that the picture has
        if (got) { hit = true; t = tt * rh; tp = t; gLeafy = uPicC[own].w > 50.; } else if (open) { gLeafy = uPicC[own].w > 50.; if (hit) { float zh = P.z + s * t; if (zh > roofZ(q + e * (t + 1.)) - 4.) hit = false; } }
    }
    if (cover > 50.) col = vec3(0); else if (hit) {
        if (!got) for (int i = 0; i < 6; i++) { float m = .5 * (t + tp); if (P.z + s * m < roofZ(q + e * m)) t = m; else tp = m; }
        vec2 h = q + e * t, sg = sign(e) * 1.2; z = P.z + s * t; float zx = roofZ(h - vec2(sg.x, 0.)), zy = roofZ(h - vec2(0., sg.y)), zt = max(roofZ(h + e * .8), max(roofZ(h + vec2(sg.x, 0.)), roofZ(h + vec2(0., sg.y)))); bool wall = min(zx, zy) < zt - 1.5 && z < zt - .3; vec3 n = !wall ? vec3(0, 0, 1) : zx < zy ? vec3(-sign(e.x), 0, 0) : vec3(0, -sign(e.y), 0);
        if (!got) for (int k = 0; k < 10 && !got; k++) { if (k >= uPicN) break; vec3 d = vec3(h, z) - uPicC[k].xyz; if (picAt(k, d, pu)) { float r = length(d); got = abs(textureLod(uPicD, pu, 0.).r - r) < 1.1 + .012 * r; if (got) own = k; } }      // any other picture that shows this very spot
        vec2 uv = (h - n.xy - uMap.xy) * uMap.zw; float px = (dist + t / rh) * 1.4 / uRes.y; bool pane = false; vec3 al = wall ? textureLod(uWall, uv, 0.).rgb : textureLod(uRoof, uv, 0.).rgb; al *= al; if (got) al = picCol(pu, log2(max(1., px * uPicR[own].z * float(textureSize(uPic, 0).x) / (PI * length(vec3(h, z) - uPicC[own].xyz)))), n, pane); if (pane) { n = -vec3(abs(e.x) > abs(e.y) ? vec2(sign(e.x), 0.) : vec2(0., sign(e.y)), 0.); al = vec3(.02); } GI g = giFetch(vec3(h, z) + n * 1.6); vec3 E = giE(g, n);
        if (wall && !got) { float u = abs(n.x) > .5 ? h.y : h.x; vec2 c = vec2(u / 3.1, (z - min(zx, zy)) / 3.95); vec2 f = abs(fract(c) - vec2(.5, .55)) * vec2(3.1, 3.95); vec2 w = vec2(max(px, .04)); vec2 k = smoothstep(vec2(.58, 1.02) + w, vec2(.58, 1.02) - w, f); al *= 1. - .72 * mix(k.x * k.y, .19, sat(px * 1.2)); }
        if (uSunCol.w > 0.) { float nl = dot(n, uSunDir.xyz); if (nl > 0.) { vec2 se = uSunDir.xy / max(length(uSunDir.xy), .05); float ss = uSunDir.z / max(length(uSunDir.xy), .05), r = 1.5; bool lit = true; for (int i = 0; i < 14 && lit; i++) { r *= 1.42; lit = z + ss * r > roofZ(h + n.xy * 1.5 + se * r); } if (lit) E += uSunCol.rgb * nl / PI; } }
        col = al * E; if (pane) { vec3 r2 = reflect(R, n); float h2 = hash12(floor(vec2(abs(n.x) > .5 ? h.y : h.x, z) / 2.6) + 3.); col = skyPane(skyL(vec3(r2.xy, abs(r2.z) + .03), 3.)) * (.09 + .5 * pow(1. - abs(dot(R, n)), 4.)) * smoothstep(-.1, .45, r2.z) + (.012 + .03 * h2 * h2) * INTERIOR + (h2 < LITFRAC * .8 ? vec3(1., .80, .52) * ROOMS * .035 : vec3(0)); } float od = uFog.x * t; col = mix(col, sky, 1. - exp(-od));
    } else col = sky * smoothstep(-.10, .02, R.z + .02);
    if (tau > 0. && !gLeafy) {      // the haze of a bare crown breaks up into boughs and twigs
        float c = 1. - exp(-tau * mix(1., 5., SEASON)), az = atan(e.y, e.x) * tb, el = s * tb; vec2 b = vec2(az, el * .8); vec2 wv = vec2(vnoise(b * .55), vnoise(b * .55 + 17.)) * 2.2; float px = (dist + tb) * 1.4 / uRes.y, r1 = abs(vnoise(b * .62 + wv) - .5), r2 = abs(vnoise(b * 1.9 + wv * 1.6 + 5.) - .5), r3 = abs(vnoise(b * 5.1 + wv * 2.3 + 9.) - .5); float br = max(max(smoothstep(.055, .02, r1), .9 * smoothstep(.09, .04, r2)), .75 * smoothstep(.13, .05, r3)); br = mix(br, .62, sat(px * 4.)); br = mix(br, 1., SEASON * .7);
        col = mix(col, mix(vec3(.085, .075, .07), mix(vec3(.05, .09, .02), vec3(.16, .09, .025), sat(uYear.z)), SEASON) * giE(giFetch(P + N * 2.), vec3(0, 0, 1)), sat(c * 1.55 * br));
    }
    if (cover > 3.) col = mix(col, vec3(.16, .15, .14) * giE(giFetch(P + N * 1.2), N), cover > 50. ? 1. : .72 * smoothstep(3., 6., cover));      // ceiling and columns take most of the sky from the panes under a portico
    far = t; return col;
}
