// What all leaves have in common: the light that passes through a blade, and how a leaf of a tree goes through the year.
// The third target holds, for everything of class 2, the colour of what comes out on the far side for light falling on this one (light.frag). A green blade keeps the blue and half the red and lets more green through than it
// throws back; red, orange and golden ones pass still more; thick waxy leaves hardly any. thin: 1 a plain blade, less on veins.
vec3 through(vec3 alb, float thin) { float q = alb.r / max(alb.g, .001), red = smoothstep(.95, 1.8, q); return min(alb * mix(mix(vec3(1.16, 1.17, .40), vec3(1.02, 1.00, .50), LATE), vec3(1.75, 1.10, .80), red) * thin, vec3(.80) - alb * .8); }
// own, hu: two random numbers of the leaf. pic: its picture; l: how light the picture is there against the mean of all.
// A single blade glows against the sun; farther off a card stands for many that lie behind one another.
float glow(float dist) { return mix(1.75, 1., smoothstep(5., 30., dist)) * mix(1., mix(.45, .58, LATE), smoothstep(30., 90., dist)); }
vec3 leafYear(vec3 alb, vec3 pic, float l, float own, float hu, vec4 tone, vec3 full, float pale) {
    float w = tone.w; if (w > 8.) return pow(pic, vec3(2.2)) * mix(vec3(1.), full, smoothstep(.02, .10, pic.r - pic.g + (full.g > .99 || full.b < .05 ? 1. : 0.)));
    if (w < 0.) { float red = smoothstep(1.6, 2.2, tone.r / max(tone.g, .001)); return mix(alb * pale, mix(tone.rgb, vec3(.62, .74, .40) * dot(tone.rgb, vec3(.4, .5, .1)) * 1.45, .45 - .45 * red) * l * .62, w < -1. ? .75 + .22 * red : min(.97, -w * (.7 + .9 * red))); }      // a young leaf is bronze over green, never plain orange; a red maple's is dark red through and through
    float e = w + (own - .5) * .85 * min(1., w * 4.); alb = mix(alb, tone.rgb * l * .70, smoothstep(.10, .45, e)); vec3 fu = mix(full, tone.rgb * .92, .85 * smoothstep(.42, .12, hu)); fu *= mix(vec3(1.), vec3(1.02, .60, .95), smoothstep(.62, .92, hu) * smoothstep(1.6, 3.4, full.r / max(full.g, .001)));      // yellow, olive and red leaves hang side by side; a ginkgo is all one gold
    alb = mix(alb, fu * l * .70, smoothstep(.45, .90, e)); return mix(alb, full * l * vec3(.40, .32, .29), smoothstep(1.08, 1.45, e));
}
// no two leaves are alike: lighter and darker, some yellower, some bluer
// w: tone.w. Summer green is duller and bluer than the pictures, autumn colours only a little, petals not at all. far: 1 where the crown runs together; there the sunny side is a deep, nearly even green (July film).
vec3 leafOwn(float a, float b, float w, float far) { float s = mix(1., .5, far); return (w > 8. ? vec3(1.14, 1.02, .98) : mix(mix(vec3(.85, .85, .86), mix(vec3(.80, .645, .86), vec3(.76, .59, .76), far), LATE), vec3(.92, .88, .90), smoothstep(0., .3, w))) * (1. + (a - .5) * .68 * s) * mix(vec3(1.), mix(vec3(.88, .98, 1.10), vec3(1.16, 1.02, .82), b), s); }
