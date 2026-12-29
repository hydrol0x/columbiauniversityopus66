// The cloth of a headscarf on a head of src/face.cpp (tools/person/scarves.py), drawn with face.vert: one colour, thin, a fine weave that one sees only from near, a hem
in vec3 vP; in vec3 vN; in vec4 vT; in vec2 vUV; in vec4 vX; in vec4 vNow; in vec4 vWas; in vec3 vE; in vec3 vV; flat in mat3 vQ; uniform vec3 uCloth; uniform float uOver, uGloss;      // uGloss: 0 cotton or wool crepe, 1 satin
layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
void main() {
    // it lies on collars and shoulders of many cuts: there it counts as a finger nearer than it is
    { float back = smoothstep(.0, .5, cos(6.2832 * vUV.x)), low = smoothstep(.45 - .12 * back, .62 - .12 * back, vUV.y) * uOver; vec3 way = uCam.xyz - vP; vec4 c = seat(vP + normalize(way) * min(.028, .1 * length(way)) * low, 0.); gl_FragDepth = clamp(.5 * c.z / c.w + .5, 0., 1.); }
    vec3 N = normalize(vN), V = normalize(uCam.xyz - vP); if (dot(N, V) < 0. && !gl_FrontFacing) N = -N; vec3 T = normalize(vT.xyz - N * dot(N, vT.xyz)), B = cross(N, T); float d = length(uCam.xyz - vP), near = smoothstep(2.6, .9, d);
    vec2 q = vUV * vec2(1300., 620.); float a = vnoise(q * vec2(1., .18)), b = vnoise(q * vec2(.18, 1.) + 40.), soft = vnoise(vUV * vec2(46., 17.)) - .5, slub = vnoise(vUV * vec2(210., 95.)) - .5;
    N = normalize(N + T * ((a - .5) * .16 * near + soft * .16 + slub * .07) + B * ((b - .5) * .16 * near + (vnoise(vUV.yx * vec2(23., 61.)) - .5) * .16)); float hem = smoothstep(.988, .980, vUV.y) * smoothstep(.010, .018, vUV.y);
    vec3 alb = uCloth * (1. + .10 * slub + .10 * (a + b - 1.) * near) * mix(.80, 1., hem) * (gl_FrontFacing ? 1. : .8);
    o0 = vec4(sqrt(clamp(alb, vec3(0.), vec3(1.))), vX.y); o1 = vec4(octEnc(N), mix(.86, .46, uGloss), 0.); o2 = moved(vNow, vWas, 1.); o2.b = 105.;
}
