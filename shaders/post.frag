// The camera: glare of the lens, exposure, vignette, white balance, tone curve, sharpening, grain. The numbers are fitted to the film of the walk (tools/light_fit.py, README "The camera").
in vec2 vUV; layout(location = 0) out vec4 o; uniform sampler2D uTex, uBloom, uLum;
uniform sampler2D uEye; uniform vec2 uEven;      // broad brightness (eye.frag), and the share of its contrasts that is kept above and below the mean; 1: all, as on the walk
uniform vec2 uFilmCam; uniform float uDim; uniform vec4 uGrade, uCurve, uPost;   // white balance, sharpening; curve: slope, half point, shoulder, saturation; exposure bias, how far the brightest blues fade to white (the sky; lamps keep their yellow rim), vignette, grain
#ifdef HDR
// On a screen that can show more than paper white (src/hdr.cpp, docs/HDR.md): the same curve up to the knee, and above it the highlights go on, first as steeply as the curve arrives there, then steeper, and at last
// flattening towards the brightest that the screen has at the moment. Numbers above 1 are lights brighter than paper white, on the same scale as those below it.
uniform vec4 uKnee;      // the knee: exposure, light shown, how steeply light grows with exposure (both as multiples of their own size); the brightest light. 1 is paper white
uniform float uLift;     // how much steeper
vec3 over(vec3 l) { return 1.055 * pow(l, vec3(1. / 2.4)) - .055; }
#endif
// The curve works on each channel of a slightly smaller gamut (AgX's), so that very bright colours go to white instead of clipping to a pure hue.
vec3 film(vec3 c) {
    const mat3 M = mat3(.842479062253094, .0423282422610123, .0423756549057051, .0784335999999992, .878468636469772, .0784336, .0792237451477643, .0791661274605434, .879142973793104);
    const mat3 I = mat3(1.19687900512017, -.0528968517574562, -.0529716355144438, -.0980208811401368, 1.15190312990417, -.0980434501171241, -.0990297440797205, -.0989611768448433, 1.15107367264116);
    vec3 y = pow(max(M * c, vec3(1e-7)) / .18, vec3(uCurve.x)); y = min(y, vec3(60.));
#ifdef HDR
    vec3 v = y * (1. + uCurve.z * y * y * y) / (y + uCurve.y), x = max(M * c / uKnee.x - 1., vec3(0.)), r = x * (uKnee.z + uLift * x / (1. + x)); v = mix(v, max(min(v, vec3(1.)), over(uKnee.y + uKnee.y * r / (1. + r / (uKnee.w / uKnee.y - 1.)))), step(1e-9, x));      // never darker than the ordinary picture, however little room there is
#else
    vec3 v = min(y * (1. + uCurve.z * y * y * y) / (y + uCurve.y), vec3(1.));
#endif
    float l = dot(v, vec3(.2126, .7152, .0722)); return I * (l + (v - l) * uCurve.w * (1. - uPost.y * smoothstep(.6, 1., l) * min(max(v.b - v.r, 0.) * 8., 1.)));
}
// The small wide lens of a camera worn on the body: straight lines bow outwards, the corners stay where they are. 0: none.
uniform float uLens; vec2 gUV; vec2 bulge() { if (uLens <= 0.) return vUV; vec2 p = vUV - .5; float a = uRes.x / uRes.y, k = .22 * uLens; p.x *= a; p *= (1. + k * dot(p, p)) / (1. + k * .25 * (1. + a * a)); p.x /= a; return p + .5; }
#define vUV gUV
void main() {
    gUV = bulge(); vec2 px = 1. / vec2(textureSize(uTex, 0)); float lm = texelFetch(uLum, ivec2(0), 0).r, ev = exp2(-lm + uPost.x) * .27; if (uDim > 0.) { float k = log2(1.03 - 2. / (2. + log2(1. + exp2(lm - uDim) * 1000.) * .30103)) + .667; ev *= exp2(max(k, -2.4)); }      // at night the eye does not make up for everything (uDim: stops of the common gain, daylight.cpp)
    vec3 c = texture(uTex, vUV).rgb; if (uEven.y < 1.) { vec2 e = texture(uEye, vUV).rg; float l = e.x * log2(max(dot(c, vec3(.2126, .7152, .0722)), 1e-5)) + e.y; l -= lm; ev *= exp2(((l > 0. ? uEven.x : uEven.y) - 1.) * l); } c *= ev;
    {   // sharpen in a bounded range, less where the contrast is high already
        vec3 n = texture(uTex, vUV + vec2(0, px.y)).rgb * ev, s = texture(uTex, vUV - vec2(0, px.y)).rgb * ev, e = texture(uTex, vUV + vec2(px.x, 0)).rgb * ev, w = texture(uTex, vUV - vec2(px.x, 0)).rgb * ev; c /= 1. + c; n /= 1. + n; s /= 1. + s; e /= 1. + e; w /= 1. + w;
        vec3 mn = min(c, min(min(n, s), min(e, w))), mx = max(c, max(max(n, s), max(e, w))), amt = sqrt(sat3(min(mn, 1. - mx) / max(mx, 1e-3))) * -uGrade.w; c = sat3((c + (n + s + e + w) * amt) / (1. + 4. * amt)); c /= max(1. - c, 1e-3);
    }
    c += texture(uBloom, vUV).rgb * ev; vec2 q = vUV - .5; q.x *= uRes.x / uRes.y * .8; c *= max(1. - uPost.z * dot(q, q), .3) * uGrade.rgb;
    // FILMCAM=1, for comparing with the film of the walk only, never for walking: its phone turns red towards purple. Measured on 264 patches of red brick, stone and paving against the colour four other
    // films give the same things: green is a seventh lower in the walk, for a dull red paver as for the reddest brick; pale stone (red over green = y) stays. It scatters by a tenth from frame to frame.
    if (uFilmCam.x > 0.) c.g *= 1. - uFilmCam.x * clamp(4. - 4. * uFilmCam.y * c.g / max(c.r, 1e-5), 0., 1.);
    c = film(c);
    c += (hash12(gl_FragCoord.xy + mod(FRAME, 61.) * 7.) - .5) * uPost.w;
#ifdef HDR
    o = vec4(clamp(c, vec3(0.), over(vec3(uKnee.w))), 1.);
#else
    o = vec4(sat3(c), 1.);
#endif
}
