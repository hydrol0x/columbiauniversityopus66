// What all leaves have in common: the light that passes through a blade, and how a leaf of a tree goes through the year.
// The third target holds, for everything of class 2, the colour of what comes out on the far side for light falling on this one (light.frag). A green blade keeps the blue and half the red and lets more green through than it
// throws back; red, orange and golden ones pass still more; thick waxy leaves hardly any. thin: 1 a plain blade, less on veins.
vec3 through(vec3 alb, float thin) { float q = alb.r / max(alb.g, .001), red = smoothstep(.95, 1.8, q); return min(alb * mix(vec3(1.02, 1.14, .52), vec3(1.30, 1.10, .52), red) * thin, vec3(.80) - alb * .8); }
// own, hu: two random numbers of the leaf. pic: its picture; l: how light the picture is there against the mean of all.
vec3 leafYear(vec3 alb, vec3 pic, float l, float own, float hu, vec4 tone, vec3 full, float pale) {
    float w = tone.w; if (w > 8.) return pow(pic, vec3(2.2)) * mix(vec3(1.), full, smoothstep(.02, .10, pic.r - pic.g + (full.g > .99 || full.b < .05 ? 1. : 0.)));
    if (w < 0.) return mix(alb * pale, mix(tone.rgb, vec3(.62, .74, .40) * dot(tone.rgb, vec3(.4, .5, .1)) * 1.45, .45) * l * .62, w < -1. ? .75 : -w * .7);      // a young leaf is bronze over green, never plain orange
    float e = w + (own - .5) * .85 * min(1., w * 4.); alb = mix(alb, tone.rgb * l * .70, smoothstep(.10, .45, e)); vec3 fu = mix(full, tone.rgb * .92, .85 * smoothstep(.42, .12, hu)); fu *= mix(vec3(1.), vec3(1.02, .60, .95), smoothstep(.62, .92, hu) * smoothstep(1.6, 3.4, full.r / max(full.g, .001)));      // yellow, olive and red leaves hang side by side; a ginkgo is all one gold
    alb = mix(alb, fu * l * .70, smoothstep(.45, .90, e)); return mix(alb, full * l * vec3(.40, .32, .29), smoothstep(1.08, 1.45, e));
}
// no two leaves are alike: lighter and darker, some yellower, some bluer
vec3 leafOwn(float a, float b) { return vec3(.82, .80, 1.04) * mix(.66, 1.34, a) * mix(vec3(.88, .98, 1.10), vec3(1.16, 1.02, .82), b); }
