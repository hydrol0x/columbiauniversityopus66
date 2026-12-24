#ifdef SHADOW
void main() {}
#else
layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
in vec3 vP; in vec3 vN; in vec4 vNow; in vec4 vWas;
#ifdef ROPE
in vec3 vC; void main() { vec3 N = normalize(vN); if (dot(N, uCam.xyz - vP) < 0.) N = -N; o0 = vec4(sqrt(vC), 1.); o1 = vec4(octEnc(N), .6, 0.); o2 = moved(vNow, vWas, 1.); }
#else
in vec3 vB; in vec4 vMix; in vec3 vFl; in vec2 vH; in float vNose; flat in vec2 vKind; flat in int vRow; uniform highp sampler2D uBones; uniform highp sampler3D uHair;
vec4 T(vec3 p) { return texture(uHair, p / 64.) * 8. - 4.; }
void main() {      // vB: the place on the skin before anything moved; vH: how far out along the hair, how long it is; vMix: main colour, light parts, dark parts, bare skin; tools/dogs/see.py makes the same sums
    vec4 a = texelFetch(uBones, ivec2(193, vRow), 0), l = texelFetch(uBones, ivec2(194, vRow), 0), d = texelFetch(uBones, ivec2(195, vRow), 0); int kind = vNose > .5 ? 1 : int(vKind.x + .5); float h = vH.x, L = vH.y, curl = l.w; vec3 N = normalize(vN), V = normalize(uCam.xyz - vP);
    vec4 c0 = texelFetch(uBones, ivec2(196, vRow), 0), c1 = texelFetch(uBones, ivec2(197, vRow), 0), c2 = texelFetch(uBones, ivec2(198, vRow), 0);
    if (c1.w > 0. && kind == 0) { vec3 q = vB - c0.xyz; float s = dot(q, c1.xyz); if (abs(s) < c1.w && length(q - c1.xyz * s) < c0.w * 1.7) { if (h > (L > .02 ? .45 : .75) && vKind.y > 1.5) discard; float e = abs(s) / c1.w; o0 = vec4(sqrt(c2.rgb * (e > .8 ? .6 : 1.)), 1.); o1 = vec4(octEnc(N), .55, 0.); o2 = moved(vNow, vWas, 1.); return; } }
    if (kind > 0) {      // nose and claws, eyes: hard and without hair
        if (h > 0. && vKind.y > 1.5) discard; vec3 e = vec3(.016, .013, .012); float rough = .42; if (kind == 1) { vec3 g = T(vB * 1400.).xyz; N = normalize(N + g * .10); e *= 1. + .25 * g.x; } else {      // the ball between its lids: vFl is the way out of its middle; the lids have the colour of the face, dark at the edge
            vec3 m = normalize(vFl + 1e-4); m.y = abs(m.y); float s = dot(m, vec3(.80, -.60, 0.)), z = m.z + .04 - .10 * s, gap = .56 * sqrt(max(0., 1. - s * s * 1.35)) - abs(z), front = dot(m, vec3(.58, .78, .20)); if (gap < 0. || dot(m, vec3(.60, .80, 0.)) < 0.) { e = mix(vec3(.018, .014, .012), a.rgb * vMix.x + l.rgb * vMix.y + d.rgb * max(vMix.z, step(vMix.x + vMix.y, .01)), smoothstep(.10, .22, -gap)); rough = .75; } else { rough = .05; e = front > .90 ? vec3(.004) : mix(vec3(.010, .007, .005), vec3(.026, .012, .005), smoothstep(.45, .62, front)); } } o0 = vec4(sqrt(e), 1.); o1 = vec4(octEnc(N), rough, 0.); o2 = moved(vNow, vWas, 1.); o2.b = 0.; return; }
    vec3 own = vec3(d.w * 7., d.w * 3., 0.), P = vB + own; vec4 b = T(P * 30.); vec3 q = P + (b.y * vec3(1., .4, -.3) + b.z * vec3(-.3, 1., .5)) * (curl * h * L); float big = T(P * 22.).w, clump = T(q * (curl > 0. ? 70. : 110.)).z, fine = T(q * (curl > 0. ? 620. : 900.)).x, mid = T(q * 300.).y; bool shorn = L < .0012;
    float hair = (curl > 0. ? .55 * fine + .45 * mid : .75 * fine + .25 * mid) * (curl > 0. ? .75 : .85) + clump * (curl > 0. ? .65 : L > .016 ? .22 : .08), th = -1.6 + 2.35 * pow(h, .8); if (vKind.y > 1.5) { th += (ign(gl_FragCoord.xy + FRAME * 5.3) - .5) * .30; if (h > 0. && !shorn && hair < th) discard; }
    float ao = shorn ? 1. : mix(curl > 0. ? .30 : L < .016 ? .62 : .45, 1., pow(h, .9)) + (curl > 0. ? .10 : .04) * clump; if (vKind.y < 1.5) ao = .80; float tip = 1. + (curl > 0. ? .20 : .09) * T(P * 420.).y; vec3 c = a.rgb * vMix.x + l.rgb * vMix.y + d.rgb * vMix.z; c *= 1. - .93 * smoothstep(.35, .65, vMix.w); c *= tip * (1. + .10 * big) * mix(.45, 1., sat(ao)); { vec3 f = normalize(vFl + 1e-4); float st = T((P - f * dot(P, f) * .86) * (curl > 0. ? 170. : 230.)).x; c *= 1. + (curl > 0. ? .10 : .13) * st + .10 * T(P * 9.).x; }
    vec3 g = T(q * (curl > 0. ? 130. : 260.)).xyz; if (curl == 0.) { vec3 f = normalize(vFl + 1e-4); g += T((P - f * dot(P, f) * .90) * 150.).yzw * 2.2; } N = normalize(N + g * (curl > 0. ? .22 : L > .016 ? .10 : .045) * (shorn ? .3 : 1.));
    o0 = vec4(sqrt(sat3(c)), sat(ao)); o1 = vec4(octEnc(N), mix(.85, .42, a.w), 0.); o2 = moved(vNow, vWas, 1.); o2.b = 103.;
}
#endif
#endif
