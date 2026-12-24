// What stands in the way of rain and snow: a map of depth looking the way they fall (src/falling.cpp), 96 m wide round the eye, 5 cm a texel; beyond it the 1 m map of roofs that the panes use.
uniform highp sampler2D uRain, uHgt; uniform mat4 uRainM; uniform vec4 uMap, uDown;      // uDown: the way they fall; w: depth of the map in metres
// 1: it falls on P, 0: something is over it. soft: metres over which the edge is blurred, for drops do not all fall the same way
float openTo(vec3 P, float soft, float rnd, int n) {
    vec3 u = (uRainM * vec4(P, 1.)).xyz * .5 + .5; vec2 e = min(u.xy, 1. - u.xy); float in_ = smoothstep(.0, .04, min(e.x, e.y)), a = 0., b = 1.;
    if (in_ > 0.) { for (int i = 0; i < n; i++) { float t = float(i) * 2.39996 + rnd * 6.2832; vec2 o = sqrt((float(i) + .5) / float(n)) * vec2(cos(t), sin(t)) * soft / 96.; a += step(u.z, textureLod(uRain, u.xy + o, 0.).r); } a /= float(n); }
    if (in_ < 1.) { vec2 m = (P.xy - uMap.xy) * uMap.zw; b = any(lessThan(m, vec2(0.))) || any(greaterThan(m, vec2(1.))) ? 1. : step(textureLod(uHgt, m, 0.).r - 1.6, P.z); }
    return mix(b, a, in_);
}
