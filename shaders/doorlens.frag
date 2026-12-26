// The lenses of glasses (docs/OWNHEADS.md, GLAS): what they mirror lies over the finished light, a little of what is behind them stays away. Out: colour times cover, cover
in vec3 vP; in vec3 vN; in vec3 vUV; uniform vec4 uLensC; layout(location = 0) out vec4 o;      // uLensC: colour, density
void main() {
    vec3 N = normalize(vN), V = normalize(uCam.xyz - vP); if (dot(N, V) < 0.) N = -N; float nv = sat(dot(N, V)), f = .022 + .96 * pow(1. - nv, 5.) /* coated, both sides together */; vec3 R = reflect(-V, N), H = normalize(V + uSunDir.xyz); float nh = sat(dot(N, H));
    vec3 c = skyL(R, 0.) * f + uSunCol.rgb * f * exp(-(1. - nh) * 5000.) * 40.; float hold = 1. - (1. - f) * (1. - uLensC.a); o = vec4(c + uLensC.rgb * uLensC.a * .08, hold);
}
