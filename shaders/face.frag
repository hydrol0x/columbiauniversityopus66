#ifdef SHADOW
void main() {}
#else
in vec3 vP; in vec3 vN; in vec4 vT; in vec2 vUV; in vec4 vX; in vec4 vNow; in vec4 vWas; in vec3 vE; in vec3 vV; flat in mat3 vQ;
uniform highp sampler2DArray uSkinC, uSkinN, uFine; uniform int uTone; uniform vec3 uHair, uBrow, uIris[2]; uniform float uPupil;      // uTone: 0 light skin, 1 dark, 9 plain grey; uFine: eye, hairs, pores (tools/person/gnm_skin.py); uIris: colour at the rim and round the pupil; uPupil: its radius, mm
layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
void put(vec3 alb, float ao, vec3 N, float rough, float who) { o0 = vec4(sqrt(clamp(alb, vec3(0.), vec3(1.))), ao); o1 = vec4(octEnc(N), rough, 0.); o2 = moved(vNow, vWas, 1.); o2.b = who; }
// The ball of the eye, millimetres, x ahead: white of radius 15 (the model's), the clear front a ball of 7.8 set into it, the iris a disc behind that. The look into it is bent at the front (n = 1.336)
void eye() {
    const float LIMB = 5.9, C = 8.69, DISC = 13.0; vec3 p = vE * 1000.; float r = length(p.yz), clear_ = smoothstep(6.5, 5.5, r); vec3 n = normalize(mix(normalize(p), normalize(p - vec3(C, 0., 0.)), clear_)), v = normalize(vV), L = transpose(vQ) * uSunDir.xyz;
    vec3 d = refract(-v, n, 1. / 1.336); vec2 q = p.yz + d.yz * clamp((DISC - p.x) / min(d.x, -.15), 0., 9.); float s = length(q); vec2 e = s > 1e-4 ? q / s : vec2(1., 0.);
    float t = clamp((s - uPupil) / (LIMB - uPupil), 0., 1.); vec4 f = texture(uFine, vec3(e * (1.6 + t * (LIMB - 1.6)) / 28. + .5, 0.)); float fib = f.a, ring = f.g, veins = texture(uFine, vec3(p.yz / 28. + .5, 0.)).b;
    vec3 iris = mix(uIris[0], uIris[1], ring) * (fib * fib * 1.05 + .05); iris *= 1. + .8 * clamp(dot(e, -L.yz), 0., 1.) * t * clamp(L.x + .3, 0., 1.);      // light bent in from one side gathers on the other
    iris *= smoothstep(uPupil - .12, uPupil + .22, s); iris += vec3(.0025);
    vec3 white = mix(vec3(.47, .43, .395), vec3(.42, .27, .225), smoothstep(7.5, 13.5, abs(p.y)) * .55); white = mix(white, vec3(.47, .16, .12), veins * mix(.25, .55, smoothstep(7., 12., abs(p.y)))); { float m = vX.w < .5 ? -p.y : p.y; white = mix(white, vec3(.36, .135, .11) * (.8 + .4 * fib), smoothstep(7.6, 9.4, m + .5 * veins)); } /* the red flesh in the corner by the nose */ white = mix(white, vec3(.32, .32, .34), smoothstep(8., 6., r) * .45);
    vec3 a = mix(iris, white, smoothstep(5.05, 6.55, r + .25 * (fib - .5)));      // the dark edge of the iris is soft: the white grows clear over a millimetre and more
    float lid = vX.y; lid = mix(.10, .95, smoothstep(.10, .85, lid)); put(a, lid, normalize(vQ * n), mix(.115, .07, clear_), 106.);
}
void main() {
    int kind = int(vX.x + .5); vec3 N = normalize(vN);
    if (uTone == 9) { if (kind == 2 || kind == 3) discard; put(vec3(.42), vX.y, N, .75, 105.); return; }
    if (kind == 1) { eye(); return; }
    if (kind == 2 || kind == 3) {
        vec4 h = texture(uFine, vec3(vUV, 1.)); float cut = .20 + .55 * ign(gl_FragCoord.xy + 5.588238 * mod(FRAME, 64.)); if (h.g < cut) discard;
        if (!gl_FrontFacing) N = N; put(kind == 2 ? uHair * .6 : uBrow * (.55 + .9 * h.b), vX.y, N, .55, 102.); return; }
    if (kind == 4) { put(vec3(.60, .52, .40), vX.y, N, .22, 105.); return; }
    if (kind == 5) { put(vec3(.34, .105, .085), vX.y, N, .24, 105.); return; }
    vec4 c = texture(uSkinC, vec3(vUV, float(uTone))), m = texture(uSkinN, vec3(vUV, 0.)); vec3 T = normalize(vT.xyz - N * dot(vT.xyz, N)), B = cross(N, T); vec2 g = vec2(m.a, m.g) * 2. - 1.; float rough = m.r;
    const float TILE = 13.5; vec3 k = texture(uFine, vec3(vUV * TILE, 2.)).agb; float pore = vX.w * smoothstep(.0011, .00035, length(fwidth(vP)) * .5); g += (k.xy * 2. - 1.) * pore; float pit = mix(1., k.z, pore);
    N = normalize(T * g.x + B * g.y + N * sqrt(max(.04, 1. - dot(g, g)))); rough = clamp(rough + .10 * (1. - pit) + .035 * vX.w * (1. - smoothstep(.0011, .00035, length(fwidth(vP)) * .5)), .12, .9);
    float mm = vX.z * 25., thin = exp(-mm / 3.5) * c.a; thin = floor(clamp(thin, 0., 1.) * 14. + ign(gl_FragCoord.xy + 5.588238 * mod(FRAME, 64.)) * .999) / 14.;
    put(c.rgb * mix(.80, 1., pit), vX.y * mix(.8, 1., pit), N, rough, 100.5625 + .875 * min(thin, 1.));
}
#endif
