// Clear glass, drawn twice over the lit picture: first what it lets through (multiplied), then what it reflects (added).
in vec3 vP; in vec3 vN; in vec4 vC; layout(location = 0) out vec4 o;
uniform int uPass, uBoxes, uTrees; uniform vec4 uBox[16], uTree[8];
#include "gi.glsl"
#include "trace.glsl"
// a bare tree seen edge on: folded branches, seven forks, stirred by noise so that the halves differ. p in units of the tree's height, px = size of a pixel
float bareTree(vec2 p, float seed, float px) {
    if (abs(p.x) > .75 || p.y < 0. || p.y > 1.15) return 0.;
    float c = 0., l = .30, w = .016, k = 1.; p.x += (vnoise(p * 5. + seed) - .5) * .10 * p.y; p.y += (vnoise(p * 6. + seed + 9.) - .5) * .06;
    for (int i = 0; i < 8; i++) { float d = length(vec2(p.x, p.y - clamp(p.y, 0., l))); float a = w * (1. - .35 * sat(p.y / l)); c = max(c, sat((a - d) * k / px + .5) * sat(a * k / px * 2.5)); p.y -= l; float s = sign(p.x); p.x = abs(p.x); float t = .42 + .22 * hash12(vec2(seed + 3., float(i) * 2. + s)); float cs = cos(t), sn = sin(t); p = vec2(cs * p.x - sn * p.y, sn * p.x + cs * p.y); l *= .76; w *= .62; }
    return c;
}
void main() {
    vec3 V = normalize(uCam.xyz - vP), N = normalize(vN); if (dot(N, V) < 0.) N = -N; float nv = sat(dot(N, V)); bool coat = vC.g > vC.b; float F = (coat ? .095 : .06); F += (1. - F) * pow(1. - nv, 5.);     // the hall's glass is coated and green, other panes are plain
    if (uPass == 0) { o = vec4(vC.rgb * vC.rgb * (1. - F), 1.); return; }
    vec2 pane = floor(vec2(dot(vP.xy, vec2(-N.y, N.x)) / 1.738, vP.z / 2.72)); vec3 R = reflect(-V, normalize(N + .006 * (vec3(hash22(pane), hash12(pane + 7.)) - .5)));
    GI g = giFetch(vP + N * 1.5); float vis = sat((g.a0 + dot(g.a1, R)) * 1.7 - .35); vec3 amb = max(vec3(0), g.b0 * max(.15, 1. + dot(g.d, R))); vec3 far = skyL(vec3(R.xy, abs(R.z)), 1.) * mix(vec3(1), vec3(.62, .93, 1.24), uMisc2.y); float az = atan(R.x, R.y); float up = smoothstep(.07, .15, R.z - .10 * vnoise(vec2(az * 9., 3.)) - .05 * vnoise(vec2(az * 40., R.z * 30.))); amb *= .35;   // trees and far buildings stand along the horizon
    // the buildings opposite are given as boxes, so that their outline is sharp in the glass
    float hit = 0., th = 1e6; vec3 hc = vec3(0);
    for (int i = 0; i < 8; i++) { if (i >= uBoxes) break; vec3 a = (uBox[i * 2].xyz - vP) / R, b = (uBox[i * 2 + 1].xyz - vP) / R, lo = min(a, b), hi = max(a, b); float t0 = max(max(lo.x, lo.y), lo.z), t1 = min(min(hi.x, hi.y), hi.z); if (t0 > 0. && t0 < t1 && t0 < th) { vec3 q = vP + R * t0; vec3 n = lo.x >= t0 ? vec3(-sign(R.x), 0, 0) : lo.y >= t0 ? vec3(0, -sign(R.y), 0) : vec3(0, 0, 1); float u = abs(n.x) > .5 ? q.y : q.x; float win = step(.62, fract(u / 2.6)) * step(.45, fract(q.z / 3.7)); hc = skyE(n) * .10 * mix(q.z < uBox[i * 2].w ? vec3(.42, .40, .36) : vec3(.20, .10, .08), vec3(.03), win * .55); hit = 1.; th = t0; } }
    vec3 col = mix(mix(amb, far, up * mix(vis, 1., .6)) * mix(coat ? vec3(.55, 1.02, 1.) : vec3(.86, .92, 1.), vec3(1.), pow(1. - nv, 5.)), hc, hit);
    { bool h2; vec3 k2, m = mirrorTrace(vP, N, normalize(reflect(-V, normalize(N + .010 * (vec3(hash22(pane), hash12(pane + 7.)) - .5) + .004 * (vnoise(vP.xz * 1.7 + vP.yy) - .5)))), length(uCam.xyz - vP), h2, k2); o = vec4(min(m * F, vec3(4000.)), 1.); return; }      // everywhere but at the hall whose neighbours are given as boxes: the campus map
    float rh = max(length(R.xy), 1e-3), path = length(uCam.xyz - vP), tr = 0.;
    for (int i = 0; i < 8; i++) { if (i >= uTrees) break; vec2 d = uTree[i].xy - vP.xy, e = R.xy / rh; float t = dot(d, e); if (t < .5 || t / rh > th) continue; float h = uTree[i].w; vec2 q = vec2(d.x * e.y - d.y * e.x, vP.z + R.z * t / rh - uTree[i].z) / h; float px = (path + t) * .0014 / h; tr = max(tr, max(bareTree(q, float(i) * 7.3, px), bareTree(vec2(q.x * -1.35, q.y * 1.12), float(i) * 7.3 + 31., px))); }
    col = mix(col, skyE(vec3(0, 0, 1)) * .035, tr * .85);
    o = vec4(min(col * F, vec3(4000.)), 1.);
}
