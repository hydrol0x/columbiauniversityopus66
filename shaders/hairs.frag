// The hairs in a ribbon of hairs.vert, or on a card. What is written as normal is the way the hair as a whole looks, as roughness the angle of the strand round it, as what it is 110 and how many other hairs lie between it and the sun: light.frag (who 10) works out the light from these
in vec3 vN, vT; in vec4 vNow, vWas; in vec2 vUV; in vec4 vX; flat in float vSeed; in float vLock;
uniform highp sampler2DArray uStrand; uniform vec3 uRoot, uTip, uShow; uniform vec4 uLike; uniform float uGrey, uThick, uHairs;      // uShow: ribbons: how much thicker hairs are drawn because fewer are; cards: how much is left of the dense ones next to the skin (first column of the sheet), how many of the others; uThick: across a hair, metres; uHairs: at most so many in a ribbon
#ifndef CARDS
flat in vec4 vTint;      // the colour of this ribbon and how much of it: heads whose strands were taken from a picture
#endif
layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
void main() {
    float kind = mod(vSeed, 4.), step_ = kind < 1. ? .618034 : kind < 2. ? .754878 : kind < 3. ? .569840 : .414214, chance = fract(hash12(gl_FragCoord.xy + vSeed * vec2(.731, 1.373)) + step_ * mod(FRAME, 64.)) /* evenly spread in time at every pixel, at another pace for the next hair: a pattern in the plane made dotted lines of thin hairs */, along = vUV.y, own = hash11(vSeed + 3.), tone, up = 1., white; vec3 T = normalize(vT), N = normalize(vN); float ao = vX.x, n = vX.y;
#ifdef CARDS
    vec4 h = texture(uStrand, vec3(vUV, 0.)); if (vX.z > 0.) discard; bool outer = vUV.x > .125; if (outer && own > uShow.y) discard; if (h.a * (outer ? 1. : uShow.x * smoothstep(.94, .62, along) * mix(smoothstep(.0, .10, along), 1., clamp(uShow.x * 2.2 - 1.2, 0., 1.)) /* under single hairs it has no edge where it leaves the skin */) < .04 + .80 * chance) discard; tone = .82 + .36 * h.g; white = step(1. - clamp(uGrey + step(.01, uGrey) * .5 * (own - .5), 0., 1.), fract(h.g * 7.31 + own * 3.7)); white = mix(white, clamp(uGrey, 0., 1.), .65); /* from two metres on one sees grey, not white hairs beside dark ones: those glittered */ up = mix(.6, 1., h.r);
    T = normalize(T + N * (.03 * (h.g - .5) + uShow.y * uLike.w * (.55 * (fract(h.g * 7.31 + own * 3.1) - .5) + .35 * (fract(chance * 5.236 + own * 3.1) - .5))));      // a card stands for many hairs, which bend in and out by a quarter of a radian about its slope; all of one slope they were a mirror for the sky, brightest where long hair hangs straight. Most of it goes strand by strand, the rest by chance, so that the frames together have the wide gleam
#else
    float px = vX.w, r = .5 * uThick * uShow.x * mix(1., .7, smoothstep(.93, 1., along)), left = 1., best = 0.; int count = 1 + int(own * uHairs * .999); tone = 1.; white = 0.;
    for (int k = 0; k < 6; k++) { if (k >= count) break; vec2 q = hash22(vec2(vSeed * .37 + 1.7, float(k) * 7.1 + 2.3)); float x = count == 1 ? 0. : vX.z * ((q.x * 2. - 1.) * .82 + .30 * sin(along * (2.5 + 5. * q.y) + 40. * q.x)); float c = clamp((min(x + r, vUV.x + .5 * px) - max(x - r, vUV.x - .5 * px)) / px, 0., 1.); float hit = c * left; left -= hit; if (hit > best * (.5 + chance)) best = hit, tone = q.y, white = step(1. - clamp(uGrey + step(.01, uGrey) * 1.5 * (vLock - 1.), 0., 1.), fract(q.x * 13.7 + own)); }      // each hair takes of the pixel what lies in it and is not taken yet; the tone is that of one of them
    if (1. - left < .015 + .75 * chance) discard;      /* almost closed is closed: a white shirt behind made single light dots */ float seen = clamp(2.2 * uThick * uShow.x / px, .25, 1.); T = normalize(T + N * (seen * (.026 * (tone - .5) + .014 * (own - .5)))); tone = 1. + .18 * seen * (tone - .5);      // hairs much thinner than a pixel show as their mean, or they make dots
         // no two hairs lie, or carry their scales, at quite the same slope: the gleam falls apart into threads
#endif
    vec3 dye = mix(uRoot, uTip, smoothstep(.05, .95, along));
#ifndef CARDS
    if (vTint.a > 0.) dye = mix(dye, vTint.rgb * vTint.rgb, vTint.a);
#endif
    vec3 c = dye * tone * (.97 + .06 * hash11(vSeed + 11.)) * vLock * up; c = mix(c, vec3(.27, .258, .238), white * .8 + .08 * step(.01, uGrey))      /* grey beside dark, not white beside black */;
    N = normalize(N - T * dot(N, T) + 1e-5); vec3 X = normalize(abs(N.z) < .95 ? cross(vec3(0., 0., 1.), N) : cross(vec3(1., 0., 0.), N)), Y = cross(N, X); float an = atan(dot(T, Y), dot(T, X)) / (2. * PI) + .5, deep = floor(clamp(n / 4.2, 0., 1.) * 14. + ign(gl_FragCoord.yx + 5.588238 * mod(FRAME, 64.)) * .999) / 14.;
    o0 = vec4(sqrt(clamp(c, vec3(0.), vec3(1.))), ao * up); o1 = vec4(octEnc(N), an, 0.); o2 = moved(vNow, vWas, 1.); o2.b = 109.5625 + .875 * min(deep, 1.);
}
