// What window panes and car paint mirror, added over the lit picture: every reflected ray is followed through the 1 m map of mirror.cpp (roof heights, wall colours, bare crowns); what is on screen comes from the screen.
in vec2 vUV; layout(location = 0) out vec4 o; uniform sampler2D uDepth, uG0, uG1, uSSR;
#include "gi.glsl"
#include "trace.glsl"
void main() {
    vec4 g1 = texelFetch(uG1, ivec2(gl_FragCoord.xy), 0); if (g1.w < .9 || g1.z > .1) discard; float d = texelFetch(uDepth, ivec2(gl_FragCoord.xy), 0).r; if (d >= 1.) discard;
    vec4 g0 = texelFetch(uG0, ivec2(gl_FragCoord.xy), 0); vec3 P = worldPos(vUV, d), N = octDec(g1.xy), V = uCam.xyz - P; float dist = length(V); V /= dist; float nv = sat(dot(N, V)); vec3 f0 = g1.z > .066 ? vec3(.04) : max(g0.rgb * g0.rgb, vec3(.003)); vec3 F = f0 + (1. - f0) * pow(1. - nv, g1.z > .066 ? 5. : 3.6);      // a pane has two faces: together they give back more at a slant than one (exact for glass of 1.52 to within .01)
   
    vec3 R = reflect(-V, N); if (g1.z > .066) { vec2 j = gl_FragCoord.xy + 5.588 * mod(FRAME, 64.); R = normalize(R + (vec3(ign(j), ign(j + 31.7), ign(j + 73.1)) - .5) * (mix(.012, .040, smoothstep(.3, .9, N.z)) + max(0., g1.z - (g1.z > .0842 ? .0872 : .0717)) * 4.)); }      // road film softens what the paint mirrors: never quite sharp: a bonnet is hammered and dusty, and the 1 m map has hard squares for windows
    vec3 sky; bool hit; float far; vec3 col = mirrorTrace(P, N, R, dist, hit, sky, far);
    if (g0.a < 1. && g1.z < .066) col = mix(col, vec3(.20, .19, .175) * giE(giFetch(P + N * 1.6), N), 1. - g0.a);      // the reveal the pane stands in
    if (hit && g1.z > .066) col = mix(col, vec3(dot(col, vec3(.3, .6, .1))), .35);      // brick and stone in the lacquer: paler than the 1 m map has them
    if (hit && R.z < 0. && g1.z > .066) col *= mix(.22, 1., smoothstep(.2, 3.4, far));      // a car keeps the light off the ground it stands on
    vec4 ss = texture(uSSR, vUV); if (gSeen) ss.a *= smoothstep(.88, .68, nv);      // the picture shows the far side of things, which the screen does not know; at a slant the screen has the wall's own ribs and jambs
    if (g1.z < .066) col = lampsIn(col, P, R, hit ? far : 1e4, dist); if (hit || ss.a > .7) col = mix(col, ss.rgb, ss.a);
    float h0 = uCam.z - uFog.z, dh = (P.z - uCam.z) * uFog.y, od = uFog.x * dist * exp(-max(h0, -20.) * uFog.y) * (abs(dh) > 1e-3 ? (1. - exp(-dh)) / dh : 1.); o = vec4(min(col * F * exp(-od) * (g1.z > .066 ? mix(1., g0.a, .3) : 1.), vec3(4000.)), 1.);
}
