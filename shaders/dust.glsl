// light.frag: the dirt on a window pane in the light that falls on it. Along everything that stands out of the pane, frame, bars, putty, more has gathered: found on the screen, so that it follows the bars that are really there.
float puttyDust(vec3 P, vec3 N, float dist, float rnd) {
    if (dist > 9.) return 0.; vec3 R = normalize(cross(vec3(0, 0, 1), N) + 1e-5), U = cross(N, R); float o = 0.; ivec2 z = textureSize(uDepth, 0);
    for (int k = 0; k < 4; k++) { vec3 D = k == 0 ? -U : k == 1 ? R : k == 2 ? -R : U; float w = k == 0 ? 1. : k == 3 ? .32 : .5; for (int i = 0; i < 3; i++) { float s = (.004 + .014 * float(i) * (1. + .5 * float(i))) * (.75 + .5 * rnd); vec4 q = uVP * vec4(P + D * s, 1.); vec2 t = q.xy / q.w * .5 + .5; if (min(t.x, t.y) < 0. || max(t.x, t.y) > 1.) break; float h = dot(worldPos(t, texelFetch(uDepth, ivec2(t * vec2(z)), 0).r) - P, N); if (h > .004 && h < .2) { o += w * exp(-s * 75.); break; } } }
    return o * smoothstep(9., 5., dist) * (.25 + 1.2 * vnoise(vec2(dot(P, R) * 26., P.z * 26.)));
}
const vec3 DUST = vec3(.36, .34, .30);
