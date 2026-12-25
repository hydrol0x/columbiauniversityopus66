// The Hudson: wind waves in long broken crests over a slow swell, slicks where the wind does not reach, the colour of silt, and the path of the sun on it.
// p: place on the water, px: size of a pixel there in metres (mean of along and across the view)
void hudson(vec2 p, vec3 V, float dist, float px, inout vec3 alb, inout vec3 N, inout float rough) {
    vec2 w = vec2(.83, .56), s = vec2(0); float slick = smoothstep(.35, .62, vnoise(p * .011 + TIME * .004) * .6 + vnoise(p * vec2(.045, .02) + 7.) * .4);
    for (int i = 0; i < 4; i++) {
        float k = i == 0 ? .16 : i == 1 ? .47 : i == 2 ? 1.6 : 5.2, am = (i == 0 ? .05 : i == 1 ? .085 : i == 2 ? .13 : .12) * smoothstep(1.2, .25, px * k) * mix(.35, 1., slick), a = float(i) * .7 - .8; if (am <= 0.) break;
        mat2 R = mat2(cos(a), sin(a), -sin(a), cos(a)); vec2 q = R * p * vec2(1., .42) * k + w * TIME * (.35 + .4 * k); s += transpose(R) * vec2(vnoise(q + vec2(.22, 0)) - vnoise(q - vec2(.22, 0)), .42 * (vnoise(q + vec2(0, .22)) - vnoise(q - vec2(0, .22)))) * am * 6.5;
    }
    N = normalize(vec3(s, 1.)); vec3 R = reflect(-V, N); float lo = mix(.05, mix(.26, .07, 1. - smoothstep(.00004, .00012, uFog.x)), smoothstep(20., 160., dist));      // from afar the slopes that face the eye are the ones seen: they mirror the sky well above the horizon; under a grey sky the pale band over the horizon outshines what is higher up (drone films: the river as light and as grey as the low sky)
    { float d = R.z - lo; R.z = lo + .5 * (d + sqrt(d * d + .02)); } N = normalize(normalize(R) + V);
    rough = max(.108, mix(.11, .24, smoothstep(.05, 2., px)) * mix(.8, 1.1, slick));      /* below .1 light.frag takes it for a pane */ alb = vec3(.016, .021, .017) * (.85 + .3 * vnoise(p * .02));
    // too far off to see the waves: as many specks of a pixel or two as facets of a sea of this slope (variance .022) would stand to mirror the sun, each for a fraction of a second
    if (px > .04 && uSunDir.z > .02) {
        vec3 H = normalize(V + uSunDir.xyz); vec2 h = H.xy / H.z, c = floor(gl_FragCoord.xy / vec2(3., 1.5)); float t = TIME * 5. + hash12(c + 17.) * 9., go = .42 * exp(-dot(h, h) / .022) * mix(.35, 1.15, slick) * smoothstep(.04, .5, px) * (.5 + vnoise(p * .13 + TIME * .1));
        if (hash12(c + floor(t) * 7.31) < go - .006) { N = H; rough = .26; }
    }
}
