// The camera: glare of the lens, exposure, vignette, white balance, tone curve, sharpening, grain. The numbers are fitted to the film of the walk (tools/light_fit.py, README "The camera").
in vec2 vUV; layout(location = 0) out vec4 o; uniform sampler2D uTex, uBloom, uLum;
uniform sampler2D uEye; uniform vec2 uEven;      // broad brightness (eye.frag), and the share of its contrasts that is kept above and below the mean; 1: all, as on the walk
uniform vec2 uFilmCam; uniform float uDim, uNight; uniform vec4 uGrade, uCurve, uPost;   // white balance, sharpening; curve: slope, half point, shoulder, saturation; exposure bias, how far the brightest blues fade to white (the sky; lamps keep their yellow rim), vignette, grain
// The curve works on each channel of a slightly smaller gamut (AgX's), so that very bright colours go to white instead of clipping to a pure hue.
vec3 film(vec3 c) {
    const mat3 M = mat3(.842479062253094, .0423282422610123, .0423756549057051, .0784335999999992, .878468636469772, .0784336, .0792237451477643, .0791661274605434, .879142973793104);
    const mat3 I = mat3(1.19687900512017, -.0528968517574562, -.0529716355144438, -.0980208811401368, 1.15190312990417, -.0980434501171241, -.0990297440797205, -.0989611768448433, 1.15107367264116);
    vec3 y = pow(max(M * c, vec3(1e-7)) / .18, vec3(uCurve.x)); y = min(y, vec3(60.)); vec3 v = min(y * (1. + uCurve.z * y * y * y) / (y + uCurve.y), vec3(1.)); float l = dot(v, vec3(.2126, .7152, .0722)); return I * (l + (v - l) * uCurve.w * (1. - uPost.y * smoothstep(.6, 1., l) * min(max(v.b - v.r, 0.) * 8., 1.)));
}
void main() {
    vec2 px = 1. / vec2(textureSize(uTex, 0)); float lm = texelFetch(uLum, ivec2(0), 0).r, ev = exp2(-lm + uPost.x) * .27; if (uDim > 0.) { float k = log2(1.03 - 2. / (2. + log2(1. + exp2(lm - uDim) * 1000.) * .30103)) + .667; ev *= exp2(max(k, -2.4)); }      // at night the eye does not make up for everything (uDim: stops of the common gain, daylight.cpp)
    vec3 c = texture(uTex, vUV).rgb; if (uEven.y < 1.) { vec2 e = texture(uEye, vUV).rg; float l = e.x * log2(max(dot(c, vec3(.2126, .7152, .0722)), 1e-5)) + e.y; l -= lm; ev *= exp2(((l > 0. ? uEven.x : uEven.y) - 1.) * l); } c *= ev;
    {   // sharpen in a bounded range, less where the contrast is high already
        vec3 n = texture(uTex, vUV + vec2(0, px.y)).rgb * ev, s = texture(uTex, vUV - vec2(0, px.y)).rgb * ev, e = texture(uTex, vUV + vec2(px.x, 0)).rgb * ev, w = texture(uTex, vUV - vec2(px.x, 0)).rgb * ev; c /= 1. + c; n /= 1. + n; s /= 1. + s; e /= 1. + e; w /= 1. + w;
        vec3 mn = min(c, min(min(n, s), min(e, w))), mx = max(c, max(max(n, s), max(e, w))), amt = sqrt(sat3(min(mn, 1. - mx) / max(mx, 1e-3))) * -uGrade.w; c = sat3((c + (n + s + e + w) * amt) / (1. + 4. * amt)); c /= max(1. - c, 1e-3);
    }
    c += texture(uBloom, vUV).rgb * ev; vec2 q = vUV - .5; q.x *= uRes.x / uRes.y * .8; c *= max(1. - uPost.z * dot(q, q), .3) * uGrade.rgb;
    // FILMCAM=1, for comparing with the film of the walk only, never for walking: its phone turns red towards purple. Measured on 264 patches of red brick, stone and paving against the colour four other
    // films give the same things: green is a seventh lower in the walk, for a dull red paver as for the reddest brick; pale stone (red over green = y) stays. It scatters by a tenth from frame to frame.
    if (uFilmCam.x > 0.) c.g *= 1. - uFilmCam.x * clamp(4. - 4. * uFilmCam.y * c.g / max(c.r, 1e-5), 0., 1.);
    if (uNight > 0.) { float l = dot(c, vec3(.2126, .7152, .0722)); c = mix(l * vec3(1.12, .99, .80), c, 1. - uNight * max(.55 * (1. - smoothstep(.0, .16, l)), .34 * smoothstep(1.9, 3.4, c.r / max(c.g, 1e-5))) * smoothstep(-.1, .25, (c.r - c.b) / max(c.r + c.b, 1e-5))); }      // in the dark colours fade, reds and blues first: the plaza's red brick is brown by lamplight in all night photographs
    c = film(c);
    c += (hash12(gl_FragCoord.xy + mod(FRAME, 61.) * 7.) - .5) * uPost.w; o = vec4(sat3(c), 1.);
}
