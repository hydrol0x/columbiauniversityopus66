// Lamps of the vehicles that drive, mirrored in a wet street: each draws a long soft streak towards the eye, as far off as one sees the lamp itself.
// carLight (lamps.glsl) lights what is near a car and holds the mirror image there too; this takes over beyond its reach, for level wet ground only.
vec3 carStreaks(vec3 P, vec3 N, vec3 V, vec3 f0, float a) {
    vec3 col = vec3(0.), up = vec3(0., 0., 1.); vec2 e = V.xy / max(length(V.xy), 1e-4); N = normalize(mix(N, up, .55)); a = max(a, .14);      // e: from here to the eye, along the ground
    for (int i = 0; i < 16; i++) {
        if (i >= uBeams) break; vec4 b0 = uBeam[i * 3]; if (b0.w > 1.5) continue; vec3 D = P - b0.xyz; vec4 b1 = uBeam[i * 3 + 1], b2 = uBeam[i * 3 + 2]; float l = dot(D.xy, e); float off = abs(D.x * e.y - D.y * e.x) / (b1.w + .4 + .24 * l); if (l < .3 || off > 1. || dot(D, b1.xyz) < .2) continue;      // the lamp must stand across from the eye and shine this way
        float d2 = dot(D, D), w = 1. - d2 / 16900.; if (w <= 0.) continue; float k = max(0., 1. - d2 / (b2.w * b2.w)); w *= (1. - k * k) * (1. - smoothstep(.35, 1., off)) * (b0.w > .5 ? 1. : .55); vec3 side = normalize(vec3(-b1.y, b1.x, 0.));
        for (float s = -1.; s < 2.; s += 2.) {
            vec3 q = D - side * (s * b1.w); float f = dot(q, b1.xyz); if (f < .03) continue; float r2 = dot(q, q), r = sqrt(r2), g;
            if (b0.w > .5) g = 4. * f / r; else { float x = dot(q, side) / f, y = (q.z - b1.z * f) / f; g = 119. * exp(-x * x * 6.4 - y * y * 34.7) * smoothstep(.022, -.006, y) + .10 * f / r; }
            col += brdf(N, V, -q / r, vec3(0.), f0, min(1., a + .05 / r), 0., false, vec3(0.)) * b2.rgb * (g * .5 * w / r2);
        }
    }
    return col * LAMPS;
}
