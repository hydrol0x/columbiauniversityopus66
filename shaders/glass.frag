// Clear glass, drawn twice over the lit picture: first what it lets through (multiplied), then what it reflects (added).
in vec3 vP; in vec3 vN; in vec4 vC; layout(location = 0) out vec4 o;
uniform int uPass, uBoxes; uniform vec4 uBox[16];
#include "gi.glsl"
void main() {
    vec3 V = normalize(uCam.xyz - vP), N = normalize(vN); if (dot(N, V) < 0.) N = -N; float nv = sat(dot(N, V)); float F = .10 + .90 * pow(1. - nv, 5.);
    if (uPass == 0) { o = vec4(vC.rgb * vC.rgb * (1. - F), 1.); return; }
    vec2 pane = floor(vec2(dot(vP.xy, vec2(-N.y, N.x)) / 1.738, vP.z / 2.72)); vec3 R = reflect(-V, normalize(N + .006 * (vec3(hash22(pane), hash12(pane + 7.)) - .5)));
    GI g = giFetch(vP + N * 1.5); float vis = sat((g.a0 + dot(g.a1, R)) * 1.7 - .35); vec3 amb = max(vec3(0), g.b0 * max(.15, 1. + dot(g.d, R))); vec3 far = skyL(vec3(R.xy, abs(R.z)), 1.); float az = atan(R.x, R.y); float up = smoothstep(.05, .20, R.z - .10 * vnoise(vec2(az * 9., 3.)) - .05 * vnoise(vec2(az * 40., R.z * 30.))); amb *= .35;   // trees and far buildings stand along the horizon
    // the buildings opposite are given as boxes, so that their outline is sharp in the glass
    float hit = 0.; vec3 hc = vec3(0);
    for (int i = 0; i < 8; i++) { if (i >= uBoxes) break; vec3 a = (uBox[i * 2].xyz - vP) / R, b = (uBox[i * 2 + 1].xyz - vP) / R, lo = min(a, b), hi = max(a, b); float t0 = max(max(lo.x, lo.y), lo.z), t1 = min(min(hi.x, hi.y), hi.z); if (t0 > 0. && t0 < t1) { vec3 q = vP + R * t0; vec3 n = lo.x >= t0 ? vec3(-sign(R.x), 0, 0) : lo.y >= t0 ? vec3(0, -sign(R.y), 0) : vec3(0, 0, 1); float u = abs(n.x) > .5 ? q.y : q.x; float win = step(.62, fract(u / 2.6)) * step(.45, fract(q.z / 3.7)); hc = skyE(n) * .5 * mix(q.z < uBox[i * 2].w ? vec3(.42, .40, .36) : vec3(.20, .10, .08), vec3(.03), win * .8); hit = 1.; break; } }
    o = vec4(min(mix(mix(amb, far, up * mix(vis, 1., .6)) * mix(vec3(.45, .92, 1.), vec3(1.), pow(1. - nv, 5.)), hc, hit) * F, vec3(4000.)), 1.);
}
