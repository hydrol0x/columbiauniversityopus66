in vec3 vUV; flat in int vWhat; in vec3 vP; in vec3 vN; in vec3 vT; in vec4 vNow; in vec4 vWas; in float vOpen; layout(location = 0) out vec4 o; uniform sampler2D uSky; uniform vec4 uLens;      // uLens: colour and density
// The lenses of glasses (strand.vert), laid over the lit picture: what they mirror is added, what they swallow is in the alpha (blended ONE, SRC_ALPHA). A coated lens mirrors two hundredths, a little green in it, more towards its edge.
#include "gi.glsl"
void main() {
    vec3 N = normalize(vN), V = normalize(uCam.xyz - vP); float side = dot(N, V); if (side < 0.) N = -N; float nv = abs(side), F = .018 + .98 * pow(1. - nv, 5.); vec3 R = reflect(-V, N); GI g = giFetch(vP + V * .1);
    float seen = sat((g.a0 + dot(g.a1, R)) * 1.7 - .35); vec3 low = max(vec3(0.), g.b0 * max(.15, 1. + dot(g.d, R))), c = mix(low, skyL(vec3(R.xy, max(R.z, .02)), 1.5), seen * smoothstep(-.02, .06, R.z)) * mix(vec3(.72, 1., .86), vec3(1.), pow(1. - nv, 2.));
    if (uSunCol.w > 0.) { vec3 H = normalize(V + uSunDir.xyz); c += uSunCol.rgb * exp(-(1. - dot(N, H)) * 9000.) * 60. * seen; }
    float T = (1. - F) * exp(-uLens.w * 3.2 / max(.35, nv)); o = vec4(min(c * F + uLens.rgb * uLens.w * .02 * skyE(vec3(0., 0., 1.)) / PI, vec3(4000.)), T);
}
