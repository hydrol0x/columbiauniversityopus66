// What window panes mirror, added over the lit picture: every reflected ray is followed through the 1 m map of mirror.cpp (roof heights, wall colours, bare crowns); what is on screen comes from the screen.
in vec2 vUV; layout(location = 0) out vec4 o; uniform sampler2D uDepth, uG0, uG1, uSSR;
#include "gi.glsl"
#include "trace.glsl"
void main() {
    vec4 g1 = texelFetch(uG1, ivec2(gl_FragCoord.xy), 0); if (g1.w < .9 || g1.z > .1) discard; float d = texelFetch(uDepth, ivec2(gl_FragCoord.xy), 0).r; if (d >= 1.) discard;
    vec4 g0 = texelFetch(uG0, ivec2(gl_FragCoord.xy), 0); vec3 P = worldPos(vUV, d), N = octDec(g1.xy), V = uCam.xyz - P; float dist = length(V); V /= dist; float nv = sat(dot(N, V)); vec3 f0 = max(g0.rgb * g0.rgb, vec3(.045)); vec3 F = f0 + (1. - f0) * pow(1. - nv, 5.);
    vec3 R = reflect(-V, N), sky; bool hit; vec3 col = mirrorTrace(P, N, R, dist, hit, sky);
    if (g0.a < 1.) col = mix(col, vec3(.13, .125, .115) * giE(giFetch(P + N * .5), N), 1. - g0.a);      // the reveal the pane stands in
    vec4 ss = texture(uSSR, vUV); if (hit || ss.a > .7) col = mix(col, ss.rgb, ss.a);
    float h0 = uCam.z - uFog.z, dh = (P.z - uCam.z) * uFog.y, od = uFog.x * dist * exp(-max(h0, -20.) * uFog.y) * (abs(dh) > 1e-3 ? (1. - exp(-dh)) / dh : 1.); o = vec4(min(col * F * exp(-od), vec3(4000.)), 1.);
}
