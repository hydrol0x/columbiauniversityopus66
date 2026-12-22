// What window panes and car paint mirror, added over the lit picture: every reflected ray is followed through the 1 m map of mirror.cpp (roof heights, wall colours, bare crowns); what is on screen comes from the screen.
in vec2 vUV; layout(location = 0) out vec4 o; uniform sampler2D uDepth, uG0, uG1, uSSR, uHgt, uWall, uRoof; uniform vec4 uMap;
#include "gi.glsl"
float roofZ(vec2 p) { return textureLod(uHgt, (p - uMap.xy) * uMap.zw, 0.).r; }
void main() {
    vec4 g1 = texelFetch(uG1, ivec2(gl_FragCoord.xy), 0); if (g1.w < .9 || g1.z > .1) discard; float d = texelFetch(uDepth, ivec2(gl_FragCoord.xy), 0).r; if (d >= 1.) discard;
    vec4 g0 = texelFetch(uG0, ivec2(gl_FragCoord.xy), 0); vec3 P = worldPos(vUV, d), N = octDec(g1.xy), V = uCam.xyz - P; float dist = length(V); V /= dist; float nv = sat(dot(N, V)); vec3 f0 = g1.z > .066 ? vec3(.045) : max(g0.rgb * g0.rgb, vec3(.045)); vec3 F = f0 + (1. - f0) * pow(1. - nv, 5.);
    vec3 R = reflect(-V, N); if (g1.z > .066) { vec2 j = gl_FragCoord.xy + 5.588 * mod(FRAME, 64.); R = normalize(R + (vec3(ign(j), ign(j + 31.7), ign(j + 73.1)) - .5) * .075); }      // orange peel and road film soften what the paint mirrors
    float rh = max(length(R.xy), 1e-3), s = R.z / rh; vec2 e = R.xy / rh; vec3 col; float t = .35, tp = 0., tau = 0.; bool hit = false, out_ = false; vec2 q = P.xy + N.xy * .7; float z = P.z, tb = 0.;
    for (int i = 0; i < 44; i++) {
        tp = t; t += max(.8, t * .115); vec2 h = q + e * t; vec2 uv = (h - uMap.xy) * uMap.zw; z = P.z + s * t; if (min(uv.x, uv.y) < 0. || max(uv.x, uv.y) > 1. || (s > 0. && z > 190.)) break;
        vec4 m = textureLod(uHgt, uv, 0.); if (z >= m.x) out_ = true; else if (out_ || t > 4.5) { hit = true; break; } if (m.w > 0. && z < m.y && z > m.z) { tau += m.w * (t - tp); if (tb == 0.) tb = t; }
    }
    vec3 sky = skyL(vec3(R.xy, abs(R.z) + .01), 1.) * mix(vec3(1), mix(vec3(.90, 1.0, 1.10), vec3(.70, .95, 1.22), smoothstep(.03, .5, R.z)), uMisc2.y);
    if (hit) {
        for (int i = 0; i < 6; i++) { float m = .5 * (t + tp); if (P.z + s * m < roofZ(q + e * m)) t = m; else tp = m; }
        vec2 h = q + e * t, sg = sign(e) * 1.2; z = P.z + s * t; float zx = roofZ(h - vec2(sg.x, 0.)), zy = roofZ(h - vec2(0., sg.y)), zt = max(roofZ(h + e * .8), max(roofZ(h + vec2(sg.x, 0.)), roofZ(h + vec2(0., sg.y)))); bool wall = min(zx, zy) < zt - 1.5 && z < zt - .3; vec3 n = !wall ? vec3(0, 0, 1) : zx < zy ? vec3(-sign(e.x), 0, 0) : vec3(0, -sign(e.y), 0);
        vec2 uv = (h - n.xy - uMap.xy) * uMap.zw; vec3 al = wall ? textureLod(uWall, uv, 0.).rgb : textureLod(uRoof, uv, 0.).rgb; al *= al; GI g = giFetch(vec3(h, z) + n * 1.6); vec3 E = giE(g, n); float px = (dist + t / rh) * 1.4 / uRes.y;
        if (wall) { float u = abs(n.x) > .5 ? h.y : h.x; vec2 c = vec2(u / 3.1, (z - min(zx, zy)) / 3.95); vec2 f = abs(fract(c) - vec2(.5, .55)) * vec2(3.1, 3.95); vec2 w = vec2(max(px, .04)); vec2 k = smoothstep(vec2(.58, 1.02) + w, vec2(.58, 1.02) - w, f); al *= 1. - .72 * mix(k.x * k.y, .19, sat(px * 1.2)); }
        if (uSunCol.w > 0.) { float nl = dot(n, uSunDir.xyz); if (nl > 0.) { vec2 se = uSunDir.xy / max(length(uSunDir.xy), .05); float ss = uSunDir.z / max(length(uSunDir.xy), .05), r = 1.5; bool lit = true; for (int i = 0; i < 14 && lit; i++) { r *= 1.42; lit = z + ss * r > roofZ(h + n.xy * 1.5 + se * r); } if (lit) E += uSunCol.rgb * nl / PI; } }
        col = al * E; float od = uFog.x * t; col = mix(col, sky, 1. - exp(-od));
    } else col = sky * smoothstep(-.10, .02, R.z + .02);
    if (tau > 0.) {      // the haze of a bare crown breaks up into boughs and twigs
        float c = 1. - exp(-tau * mix(1., 5., SEASON)), az = atan(e.y, e.x) * tb, el = s * tb; vec2 b = vec2(az, el * .8); vec2 wv = vec2(vnoise(b * .55), vnoise(b * .55 + 17.)) * 2.2; float px = (dist + tb) * 1.4 / uRes.y, r1 = abs(vnoise(b * .62 + wv) - .5), r2 = abs(vnoise(b * 1.9 + wv * 1.6 + 5.) - .5), r3 = abs(vnoise(b * 5.1 + wv * 2.3 + 9.) - .5); float br = max(max(smoothstep(.055, .02, r1), .9 * smoothstep(.09, .04, r2)), .75 * smoothstep(.13, .05, r3)); br = mix(br, .62, sat(px * 4.)); br = mix(br, 1., SEASON * .7);
        col = mix(col, mix(vec3(.085, .075, .07), vec3(.05, .09, .02), SEASON) * giE(giFetch(P + N * 2.), vec3(0, 0, 1)), sat(c * 1.55 * br));
    }
    if (hit && s < 0. && g1.z > .066) col *= mix(.22, 1., smoothstep(.2, 3.4, t));      // a car keeps the light off the ground it stands on
    vec4 ss = texture(uSSR, vUV); if (hit || ss.a > .7) col = mix(col, ss.rgb, ss.a);
    float h0 = uCam.z - uFog.z, dh = (P.z - uCam.z) * uFog.y, od = uFog.x * dist * exp(-max(h0, -20.) * uFog.y) * (abs(dh) > 1e-3 ? (1. - exp(-dh)) / dh : 1.); o = vec4(min(col * F * exp(-od) * mix(1., g0.a, .3), vec3(4000.)), 1.);
}
