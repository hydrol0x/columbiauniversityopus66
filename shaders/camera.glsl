// What the camera makes of light, for post.frag and for whatever is drawn over the finished picture (falling drops): col = shown(film(light * exposure(light behind it, uv) * through(uv))).
// Build the program twice, with and without HDR defined, and let `camera` in Renderer::frame (render.cpp) set the uniforms; it takes texture units 2 and 3.
uniform sampler2D uLum, uEye; uniform vec2 uEven;      // broad brightness (eye.frag), and the share of its contrasts that is kept above and below the mean; 1: all, as on the walk
uniform vec2 uHalf;      // in a room (inside::half): the share of dark and light corners that the meter leaves as they are, and the light of the whole room as a logarithm
uniform float uOpen;      // 1: with the opening of shade where nothing near stands in the sun (switch "openshade")
uniform float uFaces;      // 1: the meter also says how many stops the faces close by need (lum.frag)
uniform float uDim, uNight, uDeep /* share of the colour that is lost where the picture is dark */; uniform vec4 uGrade, uCurve, uPost;   // white balance, sharpening; curve: slope, half point, shoulder, saturation; exposure bias, how far the brightest blues fade to white (the sky; lamps keep their yellow rim), vignette, grain
// A telephone does not open up the shade of a sunny day as far as its exposure would: next to the film of September ours was lighter there and kept twice the colour of brick (Lab a 15 for 8), in views full of shade as
// in views full of sun, so it goes by the light that comes from a thing itself and not by how light it is in the picture. x, y: all shade below, all sun above; z: stops darker; w: share of the colour lost. y = 0: no sunshine.
uniform vec4 uShade; float inShade = 0.;
#define SNOW_SUN .14      /* share of the sun's light that level snow sends to the eye, as measured in the picture: its grain and the clouds take half */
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
    if (uNight > 0.) { float l = dot(c, vec3(.2126, .7152, .0722)); c = mix(l * vec3(1.09, .99, .85), c, 1. - uNight * max(.74 * (1. - smoothstep(.0, .16, l)), .34 * smoothstep(1.9, 3.4, c.r / max(c.g, 1e-5))) * smoothstep(-.1, .25, (c.r - c.b) / max(c.r + c.b, 1e-5))); }      // in the dark colours fade, reds and blues first: the plaza's red brick is brown by lamplight in all night photographs
    vec3 y = pow(max(M * c, vec3(1e-7)) / .18, vec3(uCurve.x)); y = min(y, vec3(60.));
#ifdef HDR
    vec3 v = y * (1. + uCurve.z * y * y * y) / (y + uCurve.y), x = max(M * c / uKnee.x - 1., vec3(0.)), r = x * (uKnee.z + uLift * x / (1. + x)); v = mix(v, max(min(v, vec3(1.)), over(uKnee.y + uKnee.y * r / (1. + r / (uKnee.w / uKnee.y - 1.)))), step(1e-9, x));      // never darker than the ordinary picture, however little room there is
#else
    vec3 v = min(y * (1. + uCurve.z * y * y * y) / (y + uCurve.y), vec3(1.));
#endif
    float l = dot(v, vec3(.2126, .7152, .0722));
    // A curve for each channel alone raises the ratios between the channels to a power where it is steep: red brick came out twice as red in the shade as in the sun beside it. Telephones do the opposite, so there colour is taken back.
    float leaf = smoothstep(.94, 1.12, v.g / max(v.r, 1e-4)) * smoothstep(1.4, 1.9, v.g / max(v.b, 1e-4)) * (1. - sat(uNight));      // but the green of leaves and lawns stays in the shade (July film, crowns by Low 46 59 27, ours had 47 56 40); patina, green paint, glass and stone have too much blue to count
    return I * (l + (v - l) * uCurve.w * (1. - max(uDeep * (1. - smoothstep(.2, .5, l)), uShade.w * inShade) * (1. - .70 * leaf)) * (1. - uPost.y * smoothstep(.6, 1., l) * min(max(v.b - v.r, 0.) * 8., 1.)));
}
// how much the light is brightened at this place of the picture
float exposure(vec3 c, vec2 uv) {
    vec2 met = texelFetch(uLum, ivec2(0), 0).rg; float lm = met.x, face = uFaces > 0. ? met.y : 0., ev = exp2(-lm + uPost.x) * .27; if (uDim > 0.) { float k = log2(1.03 - 2. / (2. + log2(1. + exp2(lm - uDim) * 1000.) * .30103)) + .667; ev *= exp2(max(k, -2.4)); } if (uHalf.x > 0.) ev *= exp2(clamp(uHalf.x * (lm - uHalf.y), -1.2, .7));      // at night the eye does not make up for everything (uDim: stops of the common gain, daylight.cpp)
    if (uFall.z > 0. && uNight < 1.) {      // lying snow: a meter makes grey of it. Whoever photographs snow opens up until it is white again: in the sun as far as snow in this very sun needs, under a grey sky by two thirds of a stop
        float k = .65; if (uSunCol.w > 0.) k = log2(max(1.25 * exp2(uPost.x) / max(SNOW_SUN * dot(uSunCol.rgb, vec3(.2126, .7152, .0722)) * (max(uSunDir.z, 0.) + .15) * ev, 1e-6), 1.)); ev *= exp2(min(k, 1.7) * uFall.z * (1. - max(uNight, 0.)) * (1. - min(1., uHalf.x * 4.)) /* not for an eye in a room */); }
    // Nothing near stands in the sun, under a clear sky: the meter reads more than four and a half stops less than a wall in this very sun would give. A telephone then keeps the sky from burning and shows a shaded wall as a middle grey, a stop to a stop
    // and a half under the sky (19 November, 16:07, College Walk), where the curve that is fitted to views with sun left it nearly black. With sun in the picture the shade stays as dark as it is. It goes by the strength that the sun has at the moment, through veils too, and by the meter, so as slowly as the exposure; without sun (cloud, dusk, night) and in rooms nothing changes.
    vec2 even = uEven; if (uOpen > 0. && uSunCol.w > 0. && uEven.y < 1.) { float open_ = smoothstep(4.4, 6.5, log2(max(dot(uSunCol.rgb, vec3(.2126, .7152, .0722)) * .064, 1e-4)) - lm) * (1. - min(1., uHalf.x * 4.)) * (1. - max(uNight, 0.)); even = mix(even, vec2(.45, .50), open_); ev *= exp2(open_); }
    if (uEven.y < 1.) { vec2 e = texture(uEye, uv).rg; float l = e.x * log2(max(dot(c, vec3(.2126, .7152, .0722)), 1e-5)) + e.y; l -= lm; if (face > 0.) face -= min(max(face - .35, 0.), .54 * max(l + .4, 0.)) /* the bright wall behind them is held back, as a telephone does; slowly, half a stop for each: faster, and the lines of the steps behind went out */; ev *= exp2(((l > 0. ? even.x : even.y) - 1.) * l); }
    if (face > 0.) ev *= exp2(face);
    if (uShade.y > 0.) { inShade = 1. - smoothstep(uShade.x, uShade.y, dot(c, vec3(.2126, .7152, .0722))); ev *= exp2(-uShade.z * inShade); }
    return ev;
}
vec3 through(vec2 uv) { vec2 q = uv - .5; q.x *= uRes.x / uRes.y * .8; return max(1. - uPost.z * dot(q, q), .3) * uGrade.rgb; }      // vignette, white balance
vec3 shown(vec3 c) {      // the numbers for the screen
#ifdef HDR
    return clamp(c, vec3(0.), over(vec3(uKnee.w)));
#else
    return sat3(c);
#endif
}
