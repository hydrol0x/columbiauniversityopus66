in vec3 vUV; in float vWhich; in float vThin;
#define vWhat int(vWhich + .5)
 uniform highp sampler2DArray uHairC;      // colour and coverage: the hair, the beard
// Strands of hair (strand.vert). What a pixel is covered by only in part is there in some of the frames, by a chance that goes on with the golden step, and taa.frag makes softness of it. Near by the way of the strand goes where the roughness is (own marks 102.25, and 102.375 where the pixel is covered in part), ownskin.cpp lights it with that.
#ifdef SHADOW
void main() { if (vWhat < 2 && texture(uHairC, vUV).a < .45) discard; }
#else
in vec3 vP; in vec3 vN; in vec3 vT; in vec4 vNow; in vec4 vWas; in float vOpen; in vec3 vTint; uniform vec4 uFrame; uniform int uCloth; uniform float uFine;      // uFrame: colour of the glasses' frame, how much it is metal; uFine: near by
layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
void main() {
    vec3 N = normalize(vN), V = normalize(uCam.xyz - vP); o2 = moved(vNow, vWas, 1.);
    if (vWhat == 2) { if (!gl_FrontFacing) N = -N; o0 = vec4(sqrt(sat3(uFrame.rgb * vTint)), vOpen); o1 = vec4(octEnc(N), mix(.24 + .30 * smoothstep(1.8, 5., length(uCam.xyz - vP)), .22, uFrame.w) /* a frame thinner than a pixel must not gather the sky */, uFrame.w > .5 ? 1. / 3. : 0.); o2.b = uFrame.w > .5 ? 0. : 105.; return; }
    vec4 c = texture(uHairC, vUV, LODB) /* as sharp as the picture that is shown, not as the smaller one that is drawn */; c.rgb *= vTint; if (vWhat == 4) c.a = vThin * 1.25; if (uCloth == 0) { float e = abs(dot(N, V)); if (vWhat == 1) c.a *= smoothstep(.0, .30, e + .06); }      // a card seen from its edge is a line that no lock of hair is
    float d = gl_FragCoord.z * 4096., r; if (uFine > 0. && uCloth == 0) { ivec2 q = ivec2(gl_FragCoord.xy); int k = (q.x & 1) ^ (q.y & 1); r = (float((k * 2 + (q.y & 1) + int(mod(FRAME, 4.)) + int(vUV.x * 13.)) & 3) + fract(ign(floor(gl_FragCoord.xy * .5)) + floor(mod(FRAME, 4096.) * .25) * .6180340 + d)) * .25; } else r = fract(ign(gl_FragCoord.xy) + mod(FRAME, 4096.) * .6180340 + d); if (c.a < .06 + .88 * r) discard;      // near by four neighbours share the coverage between them: ownsoft.frag. The depth gives locks that lie over each other chances of their own; with a step of .7548777 every second frame falls on nearly the same threshold
    if (uCloth != 0 && vWhat == 0) { if (!gl_FrontFacing) N = -N; o0 = vec4(sqrt(c.rgb), vOpen); o1 = vec4(octEnc(N), .82, 0.); o2.b = 105.; return; }
    if (dot(N, V) < 0. && !gl_FrontFacing) N = normalize(N - 1.6 * dot(N, V) * V);      // the far side of a lock takes the light of the near one: turned round it would be black among lit ones
    vec3 T = normalize(vT - N * dot(vT, N) + 1e-5), B = cross(N, T); float side = (vnoise(vec2(vUV.x * 900., vUV.y * 23. + vUV.z * 7.)) - .5) * 1.1; N = normalize(N + B * side * uFine);      // each strand is round
    if (vWhat < 2) { float g = vnoise(vec2(vUV.x * 1400., vUV.y * 9. + 3.)) + .6 * vnoise(vec2(vUV.x * 430. + 9., vUV.y * 5.)) - .8; c.rgb *= 1. + uFine * g * (vWhat == 1 ? .75 : .45); }      // no two hairs have one colour, and between them lies shade
    float shut = 1.; if (vWhat < 2 && vThin > .02) { vec2 q = vUV.xy * vec2(210., 135.) + vUV.z * 31.; float a = vnoise(q), b = vnoise(q * 1.13 + 41.7), h = vnoise(q * 2.1 + 7.3), k = vThin * (vWhat == 1 ? .45 : 1.); T = normalize(T * cos((a - .5) * 2.4 * k) + B * sin((a - .5) * 2.4 * k)); N = normalize(N + ((b - .5) * B + (h - .5) * T) * 2.6 * k + B * (vnoise(q * vec2(9., 3.)) - .5) * k); T = normalize(T + B * (vnoise(q * vec2(4., 7.) + 3.) - .5) * 1.8 * k); T = normalize(T - N * dot(T, N)); B = cross(N, T); shut = 1. - .55 * k; c.rgb *= mix(1., .45 + 1.25 * smoothstep(.15, .85, b * .6 + h * .4), k); }      // curls: each bow turns another way, and between them it is deep: no band of sheen lies on them
    float rough = .52; o2.b = c.a > .93 ? 102. : 102.375; if (uFine > 0.) { T = normalize(T + B * (vnoise(vec2(vUV.x * 620. + 5., vUV.y * 5.)) - .5) * .9);      /* no two strands lie quite alike: the sheen breaks up into glints */ vec3 a = abs(N.z) < .9 ? normalize(cross(vec3(0., 0., 1.), N)) : normalize(cross(vec3(1., 0., 0.), N)), b = cross(N, a); float t = atan(dot(T, b), dot(T, a)) / PI; rough = .36 + .32 * fract(t + 1.); o2.b = c.a > .93 ? 102.25 : 102.375; }
    o0 = vec4(sqrt(sat3(max(c.rgb, vec3(.0155, .0135, .012)))) /* the blackest hair is a dark brown */, vOpen * shut); o1 = vec4(octEnc(N), rough, 0.);
}
#endif
