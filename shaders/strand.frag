in vec3 vUV; in float vWhich; in float vThin;
#define vWhat int(vWhich + .5)
#define GROW .7
#define WISPS .38      // of locks: their gaps are wide enough to be seen, filled in they are cords
 uniform highp sampler2DArray uHairC;      // colour and coverage: the hair, the beard
// Strands of hair (strand.vert). What a pixel is covered by only in part is there in some of the frames, by a chance that goes on with the golden step, and taa.frag makes softness of it. Near by the way of the strand goes where the roughness is (own marks 102.25, and 102.375 where the pixel is covered in part), ownskin.cpp lights it with that.
#ifdef SHADOW
void main() { if (vWhat < 2 && texture(uHairC, vUV).a < .45) discard; }
#else
in vec3 vP; in vec3 vN; in vec3 vT; in vec4 vNow; in vec4 vWas; in float vOpen; in vec3 vTint; in float vGrown; uniform vec4 uFrame; uniform vec3 uBehind; uniform int uCloth; uniform float uFine; uniform vec2 uPart;      // uPart: from one range to the next both are drawn for a few steps, each on its share of the pixels, 0 0: all of them; uFrame: colour of the glasses' frame, how much it is metal; uFine: near by
layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
void main() {
    if (uPart.y > 0.) { float q = fract(ign(floor(gl_FragCoord.xy * .5) + 29.) + mod(FRAME, 4096.) * .6180340); if (q < uPart.x || q >= uPart.y) discard; }
    vec3 N = normalize(vN), V = normalize(uCam.xyz - vP); o2 = moved(vNow, vWas, 1.);
    if (vWhat == 2) {      // a frame thinner than a pixel is drawn as wide as one (strand.vert) and has then only its share of the colour, the rest is the skin behind it: a golden wire was a white ring from three metres off. Leaving pixels out by chance instead made dots of it
        if (!gl_FrontFacing) N = -N; float own = uBehind.x > 0. ? vThin : 1.; bool metal = uFrame.w * own > .5; o0 = vec4(sqrt(sat3(mix(uBehind, uFrame.rgb * vTint, own))), vOpen);
        o1 = vec4(octEnc(N), mix(.24 + .30 * smoothstep(1.8, 5., length(uCam.xyz - vP)), .22, uFrame.w) /* a frame thinner than a pixel must not gather the sky */, metal ? 1. / 3. : 0.); o2.b = metal ? 0. : 105.; return; }
    vec4 c = texture(uHairC, vUV, LODB) /* as sharp as the picture that is shown, not as the smaller one that is drawn */; c.rgb *= vTint;
    // Drawn small, a wisp of single hairs is no longer lines with gaps between them but an even haze of a tenth, and what a tenth of the frames shows taa.frag takes for a fault: short hair was gone from four metres on, or in a small window. The smaller the level the more of what lies behind it a card covers
    if (uCloth == 0 && vWhat == 1) { vec2 a = dFdx(vUV.xy) * 1024., b = dFdy(vUV.xy) * 1024.; float level = max(0., .5 * log2(max(max(dot(a, a), dot(b, b)), 1e-6)) + LODB); c.a = 1. - pow(1. - min(c.a, .999), 1. + (vUV.x < .625 ? WISPS : GROW) * level); if (vUV.x < .625) c.a = mix(c.a, smoothstep(.12, .80, c.a), min(1., level * .30)); /* and what is mostly covered is covered: a wisp has an edge, not a haze */ if (vUV.x < .625) c.a = mix(c.a, smoothstep(.22, .58, c.a), smoothstep(.38, .62, vUV.y)); /* at the ends most of all: dark hair on a white shirt ran out into dots */ } if (vWhat == 4) { c.a = vThin * 1.25; c.rgb = textureLod(uHairC, vUV, 5.).rgb * vTint; } bool rope = vGrown > .5 && vUV.x > .75 && vUV.x < .875; if (uCloth == 0) { float e = abs(dot(N, V)); if (vWhat == 1) c.a *= smoothstep(.0, .30, e + .06); } if (rope && vWhat < 2) c.a = 1.; /* a loc or a braid is a body: at the border of its column the sheet is thin */      // a card seen from its edge is a line that no lock of hair is
    float d = gl_FragCoord.z * 4096., r; if (uFine > 0. && uCloth == 0) { ivec2 q = ivec2(gl_FragCoord.xy); int k = (q.x & 1) ^ (q.y & 1); r = (float((k * 2 + (q.y & 1) + int(mod(FRAME, 4.)) + int(vUV.x * 13.)) & 3) + fract(ign(floor(gl_FragCoord.xy * .5)) + floor(mod(FRAME, 4096.) * .25) * .6180340 + d)) * .25; } else r = fract(ign(gl_FragCoord.xy) + mod(FRAME, 4096.) * .6180340 + d); if (c.a < .06 + .88 * r) discard;      // near by four neighbours share the coverage between them: ownsoft.frag. The depth gives locks that lie over each other chances of their own; with a step of .7548777 every second frame falls on nearly the same threshold
    if (uCloth != 0 && vWhat == 0) { if (!gl_FrontFacing) N = -N; o0 = vec4(sqrt(c.rgb), vOpen); o1 = vec4(octEnc(N), .82, 0.); o2.b = 105.; return; }
    if (dot(N, V) < 0. && !gl_FrontFacing) N = normalize(N - 1.6 * dot(N, V) * V);      // the far side of a lock takes the light of the near one: turned round it would be black among lit ones
    vec3 T = normalize(vT - N * dot(vT, N) + 1e-5), B = cross(N, T); float side = (vnoise(vec2(vUV.x * 900., vUV.y * 23. + vUV.z * 7.)) - .5) * 1.1; N = normalize(N + B * side * uFine);      // each strand is round
    if (vWhat < 2) { float g = vnoise(vec2(vUV.x * 1400., vUV.y * 9. + 3.)) + .6 * vnoise(vec2(vUV.x * 430. + 9., vUV.y * 5.)) - .8; c.rgb *= 1. + uFine * g * (vWhat == 1 ? .75 : .45); }      // no two hairs have one colour, and between them lies shade
    float rough = .52; o2.b = c.a > .93 ? 102. : 102.375; if (uFine > 0.) { T = normalize(T + B * (vnoise(vec2(vUV.x * 620. + 5., vUV.y * 5.)) - .5) * .9);      /* no two strands lie quite alike: the sheen breaks up into glints */ vec3 a = abs(N.z) < .9 ? normalize(cross(vec3(0., 0., 1.), N)) : normalize(cross(vec3(1., 0., 0.), N)), b = cross(N, a); float t = atan(dot(T, b), dot(T, a)) / PI; rough = .36 + .32 * fract(t + 1.); o2.b = rope ? 102.1875 /* matt */ : c.a > .93 ? 102.25 : 102.375; }
    o0 = vec4(sqrt(sat3(max(c.rgb, vGrown > .5 ? vec3(.0045, .0038, .0034) : vec3(.0072, .0060, .0052)))) /* the blackest hair is a dark brown */, vOpen); o1 = vec4(octEnc(N), rough, 0.);
}
#endif
