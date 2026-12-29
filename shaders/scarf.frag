// The cloth of a headscarf on a head of src/face.cpp (tools/person/scarves.py), drawn with face.vert: one colour, thin, a fine weave that one sees only from near, a hem
in vec3 vP; in vec3 vN; in vec4 vT; in vec2 vUV; in vec4 vX; in vec4 vNow; in vec4 vWas; in vec3 vE; in vec3 vV; flat in mat3 vQ; uniform vec3 uCloth; uniform float uGloss;      // uGloss: 0 cotton or wool crepe, 1 satin
layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
void main() {
    // it lies on collars and shoulders of many cuts (vX.z: how much): there it counts as a finger nearer than it is
    vec3 way = uCam.xyz - vP; float d = length(way); { vec4 c = seat(vP + way * min(.028 / d, .1) * vX.z, 0.); gl_FragDepth = clamp(.5 * c.z / c.w + .5, 0., 1.); }
    vec3 N = normalize(vN), V = way / d; bool inside = dot(N, V) < 0.; if (inside) N = -N;
    vec3 px = dFdx(vP), py = dFdy(vP); vec2 ux = dFdx(vUV), uy = dFdy(vUV); vec3 T = px * uy.y - py * ux.y; T -= N * dot(N, T); float tl = length(T); T = tl > 1e-12 ? T / tl : normalize(cross(N, vec3(.3, .2, .9))); vec3 B = cross(N, T);      // along the sheet and down
    vec2 q = vUV * vec2(1350., 420.) * 1.6; float pix = max(length(vec2(ux.x, uy.x)) * 1350., length(vec2(ux.y, uy.y)) * 420.) * 1.6, near = 1. - smoothstep(.25, .8, pix), mid = 1. - smoothstep(.25, .8, pix * .08);      // only as fine as a pixel can show: else it glitters
    float a = vnoise(q * vec2(1., .12)) - .5, b = vnoise(q * vec2(.12, 1.) + 40.) - .5, crepe = vnoise(q * .08) - .5, dull = 1. - uGloss;
    N = normalize(N + (T * a + B * b) * .22 * near * (.35 + .65 * dull) + (T * crepe + B * (vnoise(q * .08 + 71.) - .5)) * .07 * mid * dull);
    { vec2 f = vUV * vec2(16., 44.) + (vnoise(vUV * vec2(7., 9.)) - .5) * 5.; const float e = .06; float c = vnoise(f), fall = smoothstep(.03, .22, vUV.y) * smoothstep(1., .8, vUV.y); N = normalize(N + B * (vnoise(f + vec2(0., e)) - c) / e * .045 * fall + T * (vnoise(f + vec2(e, 0.)) - c) / e * .02 * fall); }      // small creases along the sheet, finer than its corners
    float under = step(.5, vX.w), fold = vUV.y / .052; N = normalize(N + B * .30 * mid * (1. - under) * (smoothstep(.72, 1., fold) - smoothstep(1., 1.05, fold)));      // the edge at the face is laid double
    float hem = smoothstep(.985, .977, vUV.y), seam = 1. - .22 * mid * smoothstep(.0035, .0, abs(vUV.y - .981));
    vec3 alb = uCloth * (1. + .10 * (a + b) * near + .05 * crepe * mid) * mix(.94, 1., hem) * seam * (1. - .25 * mid * smoothstep(.06, .0, abs(fold - 1.03))) * (inside ? .75 : 1.); alb = mix(alb, alb * .55 + .012, under);
    o0 = vec4(sqrt(clamp(alb, vec3(0.), vec3(1.))), vX.y); o1 = vec4(octEnc(N), mix(.88, .50, uGloss), 0.); o2 = moved(vNow, vWas, 1.); o2.b = 105.;
}
