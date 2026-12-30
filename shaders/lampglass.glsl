// Glass of the black campus lamps (campus_lamp, _b, _c): a bowl of moulded prisms under a lid of clearer glass, after the photographs of 4 Dec 2026 (day) and 25 Sep and 3 Dec 2026 (night).
// Milky below, greyer above; soot gathers under the rim, dead insects lie round the lamp holder, on one post more than on the next. Lit, the bowl is white and its foot less so; the lid, seen beside it, is many times darker.
// Close by (near = 1) the eye has settled on the lamp: it finds the bulb as a bright heart, the glass falling off to its rim, and the ribs and rings of the prisms cut into the light. From the path the bowl is one white (3 Dec 2026).
// h: height above the seat of the glass (0 to .42), p and n: place and normal in the lamp's own frame, v: towards the eye in the same frame, px: size of a pixel in metres.
// Returns the light of the glass; its mean over the lamp as seen from a path is .52, as with the round globes.
float lampGlass(float h, vec3 p, vec3 n, vec3 v, float seed, float px, float near, out vec3 alb, out float rough, out vec3 dn) {
    float a = atan(p.y, p.x), r = length(p.xy), lid = smoothstep(.2375, .2395, h), knob = smoothstep(.335, .352, h); vec2 vh = normalize(v.xy + vec2(1e-5, 0.)), side = vec2(-vh.y, vh.x);
    // the middle of the lamp, looked at through the glass
    float u = dot(p.xy, side), z = h - v.z * max(dot(p.xy, vh), 0.) / max(length(v.xy), .15), s1 = hash11(seed * 71. + 3.), s2 = hash11(seed * 37. + 8.), s3 = hash11(seed * 19. + 1.);
    float wob = vnoise(vec2(a * 9., h * 60.) + seed * 40.), pile = (1. - smoothstep(.25, 1.1, length(vec2((u + .02 * (s3 - .5)) / .055, (z - .062) / .040)) + .8 * (wob - .5))) * smoothstep(.25, .60, s1) * (1. - lid);
    float holder = (1. - smoothstep(.020, .032, abs(u))) * smoothstep(.10, .06, z) * (1. - lid) * .45;
    // soot: a ragged band under the rim, runs below it, a line in every step of the lid
    float run = vnoise(vec2(a * 11. + seed * 90., h * 9.)), rag = vnoise(vec2(a * 5. + seed * 50., 2.)), band = smoothstep(.186 + .026 * rag, .2145, h) * (1. - smoothstep(.2185, .2225, h)) * mix(.12, .94, s2 * sqrt(s2));
    float veil = (.10 + .30 * s2) * smoothstep(.05, .21, h) * run * (1. - lid) + .16 * smoothstep(.05, .0, h) * (1. - lid), step_ = lid * (.45 * smoothstep(.006, .001, abs(h - .277)) + .30 * smoothstep(.012, .002, abs(h - .345)) + .22 * run) * (.4 + .6 * s2);
    // moulded prisms: upright ribs on the bowl, rings on the rest
    float near_ = sat(1.6 - px / .0022), ribs = cos(a * 90.) * (1. - lid), rings = sin(h * 6.2832 / .0068) * mix(.55, .25, lid) * (1. - knob);
    dn = near_ * (vec3(-p.y, p.x, 0.) / max(r, .01) * ribs * .10 + vec3(0., 0., rings * .09));
    vec3 milk = mix(vec3(.74, .715, .66), vec3(.60, .63, .64), lid); milk = mix(milk, vec3(.46, .49, .51), knob); milk *= mix(1., .28, SUNNY * uHour.w); /* clear pressed glass: the sun goes through it, and before trees and walls it stands a dull grey, not white (3 and 17 November 2026) */ milk *= 1. + near_ * .022 * (ribs + rings) + .05 * (wob - .5); milk += vec3(.05, .045, .03) * exp(-u * u / .0018) * (1. - lid);
    alb = mix(milk, vec3(.085, .072, .056), sat(max(max(band, veil), max(step_, pile * .80)))); alb = mix(alb, vec3(.16, .15, .14), holder * (1. - pile)); rough = mix(.30, .14, lid) + .4 * max(band, .6 * veil);
    float k = u / max(r, .03), bowl = mix(.34, 1.90, smoothstep(.045, .125, mix(h, z, .4))) * (1. - .30 * k * k * k * k), top = mix(.085, .040, smoothstep(.24, .30, h)) + .025 * knob * smoothstep(.55, .0, abs(k));
    float heart = exp(-u * u / .0036 - (z - .122) * (z - .122) / .0066), cut = 1. + near_ * (.17 * ribs * (1. - .5 * heart) + .10 * rings);      // each rib is a small lens: bright line, dark line
    // seen close (25 Sep, 4 Dec 2026): a white band as wide as the glass over the upper half of the bowl, cut off sharply below; under it the foot of the lamp, dim, with light only along both edges
    float foot = smoothstep(.116, .100, z + .012 * k * k) * smoothstep(.80, .66, abs(k)), band_ = .30 + .65 * exp(-u * u / .0090 - (z - .160) * (z - .160) / .0110) + .10 * heart;
    bowl = mix(bowl, mix(band_, .038 + .020 * smoothstep(.03, .10, z), foot) * (1. - .42 * k * k * k * k) * cut, near); top *= mix(2.2, .62 * (1. + .8 * near_ * rings), near);
    return mix(bowl * (1. - .50 * holder), top, lid) * (1. - .80 * max(band, pile)) * (1. - .5 * veil) * (1. - .55 * step_) * .57;
}
// Colour of one post's glass, by its seed: orange-white to neutral (src/lamptone.h has the light it throws)
vec3 lampTone(float seed) { return mix(vec3(1., .79, .53), vec3(1., .97, .88), .5 - .5 * cos(seed * 31.4159)); }
// The share of a lamp's light that reaches the eye as brightness of its glass. Seen from far off it is the whole; coming nearer the eye closes, as a telephone does, until close by the glass has form and only a thin halo.
// (The light it throws on ground and walls is another matter, light.frag.)
// low belongs to full night (LAMPS .17). At dusk the eye stands open for less, so the glass may show more of its light: else a burning lamp looked switched off before an evening sky (tour 2120, 2152)
float settled(float dist, float low, float from) { if (uHour.w > .5) low = clamp(low * .17 / max(LAMPS, 1e-4), low, .30); return mix(mix(low, .30, smoothstep(from, 14., dist)), 1., smoothstep(22., 90., dist)); }
// A round globe of white opal glass: lit, it is one even ball, a little paler to the rim and brighter towards its foot, where the lamp sits; by day glossy, a grey film of rain dirt on its crown and in the ring of its holder.
// up: how far the place looks up (-1 to 1). Returns its light with the same mean over the disc as before, .44.
float globeGlass(float up, vec3 p, float seed, float k, out vec3 alb, out float rough) {
    float n = vnoise(p.xy * 23. + seed * 60.), run = vnoise(vec2(atan(p.y, p.x) * 7. + seed * 30., up * 1.3)), dirt = .20 * smoothstep(.45, 1., up) * (.4 + .6 * n) + .16 * smoothstep(.1, .8, run) * smoothstep(-.6, .3, up) * smoothstep(1., .4, up) + .45 * smoothstep(-.80, -.90, up);
    alb = mix(vec3(.80, .80, .775), vec3(.27, .25, .21), dirt); rough = .20 + .35 * dirt; return .535 * (.55 + .45 * k) * (1. - .16 * up) * (1. - .55 * dirt);
}

// Lantern with flat panes round a bulb (Butler, John Jay, Hartley): p the place on the pane from the bulb, n its normal, v towards the eye, all in the lamp's own frame; r the distance from bulb to pane.
// The glass scatters: every point shines by the light that falls on it, and brighter where one looks straight through it at the bulb (tour 1544). soft: 0 thin frosting, 1 milk glass. Mean over what is seen about 1
float paneGlass(vec3 p, vec3 n, vec3 v, float r, float tall, float soft) {
    vec3 q = p; q.z -= clamp(q.z, -tall, tall); float d2 = dot(q, q), fall = max(dot(n, q), 0.) * r * r / (d2 * sqrt(d2));      // two or three bulbs above each other: an upright line of light
    vec3 w = p - v * dot(p, v); w.z -= clamp(w.z, -tall, tall); float s = mix(.045, .10, soft), hot = exp(-dot(w, w) / (2. * s * s));
    return mix(.72 * fall + .13 + 3.4 * hot, .73 * fall + .29 + .42 * hot, soft);
}

// Pane under a box lamp (kid 932): a long oval of satin reflector behind the glass, a bright rim round it, pale corners. q from the pane's middle, h its half sizes, v towards the eye; returns the pattern of the light, mean about 1
float boxLens(vec2 q, vec2 h, vec3 v, float seed, out vec3 alb, out float rough) {
    vec2 a = q / h, d = a - v.xy / max(abs(v.z), .25) * .035 / h; float o = pow(pow(abs(a.x) / .97, 2.6) + pow(abs(a.y) / .93, 2.6), .385), i = pow(pow(abs(d.x) / .97, 2.6) + pow(abs(d.y) / .93, 2.6), .385);      // the rim lies at the glass, the reflector behind it
    float in_ = smoothstep(1.02, .98, o), rim = smoothstep(.945, .965, o) * in_, band = .55 + .45 * smoothstep(.62, .20, abs(d.x)) - .22 * smoothstep(.10, .04, abs(d.x - .44)) + .16 * smoothstep(.10, .02, abs(d.x + .30)), dirt = vnoise(q * 40. + seed * 9.) * smoothstep(.6, 1., max(abs(a.x), abs(a.y)));
    alb = mix(vec3(.36, .36, .33), mix(vec3(.30, .30, .265) * (.55 + .75 * band) * mix(1., .55, smoothstep(.75, 1.05, i)), vec3(.52, .51, .47), rim), in_) * (1. - .45 * dirt); rough = .14 + .3 * dirt;
    return mix(.40, .62 + 1.1 * exp(-dot(d * vec2(1.6, 1.3), d * vec2(1.6, 1.3)) * 1.6) + .5 * rim, in_);
}
