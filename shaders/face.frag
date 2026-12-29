#ifdef SHADOW
#ifdef HAIR
in vec2 vUV; flat in float vLock; uniform highp sampler2DArray uStrand;
void main() { if (texture(uStrand, vec3(vUV, 0.)).a < .08 + .84 * fract(ign(gl_FragCoord.xy) + vLock * .618034)) discard; }
#else
void main() {}
#endif
#else
in vec3 vP; in vec3 vN; in vec4 vT; in vec2 vUV; in vec4 vX; in vec4 vNow; in vec4 vWas; in vec3 vE; in vec3 vV; flat in mat3 vQ;
uniform highp sampler2DArray uSkinC, uOwn, uSkinN, uFine; uniform int uTone; uniform vec3 uHair, uBrow, uIris[2]; uniform float uPupil;      // uTone: whose pictures, -1 plain grey; uSkinC: colour, uOwn: folds, marks and gloss of the person, uSkinN: the pores, one set for all; uFine: eye, hairs (tools/person/gnm_skin.py); uIris: colour at the rim and round the pupil; uPupil: its radius, mm
uniform highp sampler2DArray uStrand; uniform vec3 uRoot, uTip; uniform float uGrey, uScalp;      // hair: a sheet of strands (a: covered, g: how light the strand is, r: how far up it lies in its lock), its colour at the root and at the tip, how many are white
layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
void put(vec3 alb, float ao, vec3 N, float rough, float who) { o0 = vec4(sqrt(clamp(alb, vec3(0.), vec3(1.))), ao); o1 = vec4(octEnc(N), rough, 0.); o2 = moved(vNow, vWas, 1.); o2.b = who; }
// The ball of the eye, millimetres, x ahead: white of radius 15 (the model's), the clear front a ball of 7.8 set into it, the iris a disc behind that. The look into it is bent at the front (n = 1.336)
void eye() {
    const float LIMB = 5.9, C = 8.69, DISC = 13.0; vec3 p = vE * 1000.; float r = length(p.yz), clear_ = smoothstep(6.5, 5.5, r); vec3 n = normalize(mix(normalize(p), normalize(p - vec3(C, 0., 0.)), clear_)), v = normalize(vV), L = transpose(vQ) * uSunDir.xyz;
    vec3 d = refract(-v, n, 1. / 1.336); vec2 q = p.yz + d.yz * clamp((DISC - p.x) / min(d.x, -.15), 0., 9.); float s = length(q); vec2 e = s > 1e-4 ? q / s : vec2(1., 0.);
    float t = clamp((s - uPupil) / (LIMB - uPupil), 0., 1.); vec4 f = texture(uFine, vec3(e * (1.6 + t * (LIMB - 1.6)) / 28. + .5, 0.)); float fib = f.a, ring = f.g, veins = texture(uFine, vec3(p.yz / 28. + .5, 0.)).b;
    vec3 iris = mix(uIris[0], uIris[1], .42 * ring + .38 * (1. - t) * (1. - t)) /* a narrow bright ring alone looks like a lamp mirrored in it */ * (.49 + 1.53 * fib * fib) /* 1 in the mean: the iris is as light as its colour says */; iris = max(iris, vec3(.026, .019, .014) * (.6 + .7 * fib)) /* and the darkest is no hole */; iris *= 1. + .8 * clamp(dot(e, -L.yz), 0., 1.) * t * clamp(L.x + .3, 0., 1.);      // light bent in from one side gathers on the other
    iris *= smoothstep(uPupil - .12, uPupil + .22, s); iris += vec3(.0025);
    vec3 white = mix(vec3(.49, .435, .385), vec3(.43, .275, .230), smoothstep(6., 12.5, abs(p.y)) * .7) * mix(1., .86, texture(uFine, vec3(p.yz / 60. + .5, 0.)).b); white = mix(white, vec3(.50, .19, .145), min(1., veins * 1.5) * mix(.20, .45, smoothstep(6., 11.5, abs(p.y)))); { float m = vX.w < .5 ? -p.y : p.y; white = mix(white, vec3(.36, .135, .11) * (.8 + .4 * fib), smoothstep(8., 9.6, m + .5 * veins) * .8); } /* the red flesh in the corner by the nose */ white = mix(white, vec3(.32, .300, .288), smoothstep(8.2, 5.8, r) * .5);
    vec3 a = mix(iris, white, smoothstep(4.75, 6.75, r + .35 * (fib - .5)));      // the dark edge of the iris is soft: the white grows clear over a millimetre and more
    float by = smoothstep(.06, .26, dot(textureLod(uSkinC, vec3(.66, .52, float(uTone)), 7.).rgb, vec3(.2126, .7152, .0722))); a *= mix(.42, 1., by) * mix(1., mix(.66, 1., smoothstep(0., .4, by)), smoothstep(4.75, 6.75, r));      // much of the light on an eye comes from the skin round it: less from dark skin, and the white shows that most
    float lid = vX.y; lid = mix(.10, .74, smoothstep(.10, .85, lid)); float edge = 1. - vX.z, over = min(smoothstep(-.02, .39, edge) * mix(.55, 1., smoothstep(.0, .13, edge)), smoothstep(6.6, 3.2, p.z)) /* edge: how far below the edge of the lid, of 8 mm; files made before December 26 do not know it, there the height on the ball stands in */ * mix(1., .6, smoothstep(6.5, 11., abs(p.y))) * mix(1., .8, smoothstep(-3.5, -6., p.z)); lid *= mix(.22, 1., over); /* the upper lid and its lashes shade the upper third of the ball, softly, the corners too: once, in how open it lies, not in its colour as well */ put(a, lid, normalize(vQ * n), mix(.115, .07, clear_), 107.);
}
// A card of hair. What is written as normal is the way the lock as a whole looks, as roughness the angle of the strand round it; light.frag (who 9) works out the light on a fibre from both
void hair() {
    vec4 h = texture(uStrand, vec3(vUV, 0.)); float lock = vX.w * 255., near = exp2(-max(0., log2(max(length(dFdx(vUV)), length(dFdy(vUV))) * 2048.) - 1.)), fine = textureLod(uStrand, vec3(vUV, 0.), 0.).g; if (h.a < .04 + .92 * fract(ign(gl_FragCoord.xy + 5.588238 * mod(FRAME, 64.)) + lock * .618034)) discard;      // covered in part: by chance, another for every card, or all that lie behind each other would let the same pixel through. The mean of the picture's coarser steps is still how much is covered, so hair does not thin out far away
    vec3 N = normalize(vN), T = normalize(vT.xyz); float along = vUV.y, own = hash11(lock + 3.), g = h.g, white = mix(step(1. - clamp(uGrey + step(.01, uGrey) * .5 * (own - .5), 0., 1.), fract(g * 7.31 + own * 3.7)), clamp(uGrey, 0., 1.), .65) /* as in hairs.frag: from two metres on one sees grey, not white hairs beside dark ones */;
    vec3 c = mix(uRoot, uTip, smoothstep(.05, .95, along)) * (.55 + .90 * g) * (vUV.x > .75 ? 1.16 + .16 * own : .90 + .20 * own) * (vUV.x > .75 ? 1. : mix(.55, 1., smoothstep(0., .14, along))); c = mix(c, vec3(.27, .258, .238), white * .8 + .08 * step(.01, uGrey)); c *= mix(vUV.x > .75 ? .22 : .45, 1.08, h.r);      // strand by strand, lock by lock; what lies deep in the lock is darker
    if (vUV.x > .875) { float a = PI * fract(h.r * 2.7 + g * .35); T = normalize(T * cos(a) + cross(N, T) * sin(a)); } /* rings: every curl its own way */ else if (vUV.x > .75) T = normalize(T + cross(N, T) * (2.6 * (h.r - .55)));      // a curl winds: in front its hair runs across the lock one way, behind the other
    float wisp = vUV.x * 72. + .8 * sin(along * 5.), wi = floor(wisp), tilt = mix(hash11(wi), hash11(wi + 1.), smoothstep(.15, .85, wisp - wi)) - .5;      // hairs run in wisps a millimetre or two wide: each has its gleam a little higher or lower, or it is one flat sheet with an edge
    N = normalize(N + T * ((vUV.x > .75 ? .20 : 0.) * (g - .5) + .16 * (h.r - .6) + (vUV.x > .75 ? 0. : .85 * near * (fine - .5) + .62 * (1. - near) * (g - .5) + .24 * tilt)));      // no two strands lie at quite the same slope: the gleam falls apart into threads
    vec3 X = normalize(abs(N.z) < .95 ? cross(vec3(0., 0., 1.), N) : cross(vec3(1., 0., 0.), N)), Y = cross(N, X); float an = atan(dot(T, Y), dot(T, X)) / (2. * PI) + .5;
    float deep = clamp((vUV.x > .75 ? vX.z * mix(.12, .44, h.r) : (.10 + .90 * vX.z) * mix(.75, 1., h.r)), 0., 1.); deep = floor(deep * 14. + ign(gl_FragCoord.yx + 5.588238 * mod(FRAME, 64.)) * .999) / 14.;
    o0 = vec4(sqrt(clamp(c, vec3(0.), vec3(1.))), (vUV.x > .75 ? vX.y : .15 + .85 * vX.y) * mix(.72, 1., h.r)); o1 = vec4(octEnc(N), an, 0.); o2 = moved(vNow, vWas, 1.); o2.b = 108.5625 + .875 * min(deep, 1.);
}
void main() {
    int kind = int(vX.x + .5); if (abs(vX.x - float(kind)) > 1e-4) kind = vX.x < 3.5 ? 0 : vX.x > 5.5 ? 6 : 5; if (kind == 6) { hair(); return; } /* between lip (0) and the mouth inside (5) one runs into the other: not over eyes, hair and teeth */ vec3 N = normalize(vN);
    if (uTone < 0) { if (kind == 2 || kind == 3) discard; put(vec3(.42), vX.y, N, .75, 105.); return; }
    if (kind == 1) { eye(); return; }
    if (kind == 2 || kind == 3) {
        vec4 h = texture(uFine, vec3(vUV, 1.)); float cut = .20 + .55 * ign(gl_FragCoord.xy + 5.588238 * mod(FRAME, 64.)); if (kind == 2) h.g *= 1. + .20 * max(0., log2(max(fwidth(vUV.x), fwidth(vUV.y)) * 1024.)); /* far off a lash is thinner than a pixel and would vanish */ if (h.g < cut) discard;
        if (!gl_FrontFacing) N = N; put(kind == 2 ? uHair * .6 * min(1., .024 / max(dot(uHair, vec3(.2126, .7152, .0722)) * .6, 1e-4)) /* lashes stay dark when the hair goes grey */ : uBrow * (.30 + 1.6 * h.b), vX.y * (kind == 2 ? 1. : .6), N, kind == 2 ? .55 : .72, 102.); return; }
    if (kind == 4) { float z = vX.z * sqrt(vX.z); N = normalize(N * .5 + vQ[0] * .5); /* light goes through a tooth and comes out all over it: no edge of it is dark, it would look like metal */ put(vec3(.60, .49, .365) * mix(vec3(.16, .10, .08), vec3(1.), z), mix(.40, 1., vX.y) * (.25 + .75 * z), N, .40, 105.); return; }
    if (kind == 5) { put(vec3(.34, .105, .085) * (.4 + .6 * vX.z), vX.y * vX.z, N, .24, 105.); return; }
    vec4 c = texture(uSkinC, vec3(vUV, float(uTone))), m = texture(uSkinN, vec3(vUV, 0.), -1.) /* a little finer than the pixels: the highlight falls apart into sparks between the pores, the frames together smooth it */; vec3 T = normalize(vT.xyz - N * dot(vT.xyz, N)), B = cross(N, T); vec4 o = texture(uOwn, vec3(vUV, float(uTone))); vec2 g = vec2(m.a, m.g) * 2. - 1.; g += vec2(o.a, o.g) * 2. - 1.; float rough = m.r + (o.r - .5) * .6;
    vec2 fw = fwidth(vUV); float far = smoothstep(.3, 4.7, log2(max(1., .5 * (fw.x + fw.y) * float(textureSize(uSkinN, 0).x))) - 1.);      // pores that fall between the pixels: how much their slopes differ (measured in skin_n for each step of the picture) goes into the gloss instead, else skin far off shines like rubber
    N = normalize(T * g.x + B * g.y + N * sqrt(max(.04, 1. - dot(g, g)))); rough = clamp(rough, .12, .9); rough = sqrt(sqrt(rough * rough * rough * rough + .006 * vX.w * vX.w * far));
    if (vUV.y > .60 && vUV.y < .72 && abs(vUV.x - .5) > .035 && abs(vUV.x - .5) < .20) rough = mix(rough, max(rough, .50), smoothstep(.48, .36, rough) * smoothstep(1.38, 1.05, sin(vUV.x * 190. + float(uTone) * 2.1) + .6 * sin(vUV.x * 307. + 1.)));      // round the eyes only: the wet edge of the lower lid gleams in one or two short places, not as a thread
    float mm = vX.z * 25., thin = exp(-mm / 3.5) * c.a; thin = floor(clamp(thin, 0., 1.) * 14. + ign(gl_FragCoord.xy + 5.588238 * mod(FRAME, 64.)) * .999) / 14.;
    if (uScalp > 0.) { float q = vnoise(vUV * vec2(520., 260.)), s = smoothstep(.25, .85, vT.w + .5 * (q - .5)); c.rgb = mix(c.rgb, min(c.rgb, uRoot * mix(1.05, .34 + .34 * vnoise(vUV * vec2(1100., 240.)), smoothstep(.55, 1., vT.w))), .86 * s); rough = mix(rough, .75, s); }      // between cards of hair: short hair and the roots, not bare skin
    put(c.rgb, vX.y, N, rough, 100.5625 + .875 * min(thin, 1.));
}
#endif
