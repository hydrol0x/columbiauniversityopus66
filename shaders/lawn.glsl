// What grows where on the lawns: shared by the surface of the turf (gbuffer.frag) and its blades (grass.vert), so that the two agree and the place where the blades end cannot be seen.
uniform sampler2D uLawn; uniform vec4 uLawnR;      // map of the lawns: r metres to the edge of the turf (-0.5 to 2), g how worn it is
uniform vec4 uGrass;                               // x: factor on distances (small pictures and weak machines see the lawn as if from farther away), y: blades are drawn, z: distance at which the last blade is gone
// Grass keeps a calendar of its own: green from the first days of April, long before the trees, and until the first hard frosts after the middle of December (photographs of 16 April, 23 November and 10 December).
#define DAY (uYear.x * 365.)
#define GRASSY (smoothstep(74., 100., DAY) * (1. - smoothstep(344., 358., DAY)))
#define TUFTY mix(.35, mix(1., .65, smoothstep(214., 262., DAY)), GRASSY)      // how strongly light and dark tufts stand side by side: most in July, least in winter (films at 8 m: .43, .29 and .21 of the mean at 3 cm)
const vec3 STRAW = vec3(.238, .198, .098), SOIL = vec3(.082, .060, .040);
struct Turf { float dry, vig, bare; vec3 live, straw; };  // share of dead leaves, vigour (1 is ordinary), bare soil, colour of the living and of the dead leaves
// How far a lawn has gone into winter, from the 4K film of 27 December 2021: x olive to straw (1: College Walk, Low Plaza and the strip in the middle before Butler, 86 to 204 s: (90,86,56) in sRGB; half: Revson,
// 984 to 1056 s: (83,89,52)), y still fresh (Avery court, 684 s: (98,126,58)). The upper campus lies between (420 s: (70,91,54)).
vec2 winter(vec2 p) {
    float hedged = mix(.66, 1., smoothstep(8., -8., p.x)) * mix(.62, 1., smoothstep(-202., -184., p.y)) * smoothstep(47., 43., abs(p.x));      // the two big lawns are as olive as the strip between them, the western one more than the eastern, both fresher towards Butler; only the small lawns beside John Jay and Hartley stay green (red to green in linear light by squares of 9 by 12 m, 60 frames of three films: west 1.0 to 1.15, east .92, before Butler .75 to .85, beside John Jay .45 to .7)
    float south = smoothstep(58., 54., abs(p.x)) * mix(smoothstep(-206., -202., p.y), max(smoothstep(-127., -124., p.y), hedged * smoothstep(-210., -207., p.y)), smoothstep(8., 12., abs(p.x))) * smoothstep(-40., -44., p.y) * mix(1., .58, max(smoothstep(-108., -106., p.y) * smoothstep(-88., -90., p.y), smoothstep(8., 12., p.x) * smoothstep(-90., -88., p.y)))      /* greener: the northern lawns of College Walk (red to green .83 to 1.0, the southern ones 1.05 to 1.15) and those east of Low Plaza (.8 to .97, west of it 1.1) */ , revson = smoothstep(112., 116., p.x) * smoothstep(210., 206., p.x) * smoothstep(-94., -90., p.y) * smoothstep(28., 24., p.y);
    float park = smoothstep(218., 230., max(abs(p.x), abs(p.y) - 130.)), avery = smoothstep(30., 34., p.x) * smoothstep(104., 100., p.x) * smoothstep(118., 122., p.y) * smoothstep(182., 178., p.y); avery = max(avery, .60 * smoothstep(46., 49., p.x) * smoothstep(62., 58., p.x) * smoothstep(-206., -202., p.y) * smoothstep(-124., -128., p.y)); /* the small lawn between the hedges by John Jay, fresh as well (1458: (70,103,70)) */ return vec2(max(max(south, .52 * revson), .45 * park), avery) * (1. - GRASSY);
}
// The turf does not end on a drawn line: it laps over the stone by a finger's breadth here and falls short of it there.
// Long stretches run nearly clean, others are worn or overgrown, and no two tufts are of a size: the noise is turned out of the walks' directions and its cells are pulled about.
float ragged(vec2 p) {
    vec2 q = mat2(.79, .61, -.61, .79) * p; q += .55 * (vec2(vnoise(q * .83 + 7.), vnoise(q * .83 + 31.)) - .5); float w = smoothstep(.30, .78, vnoise(q * .47 + 19.));
    return .012 + .055 * (vnoise(q * .71 + 9.) - .5) + mix(.012, .070, w) * (vnoise(q * 2.9 + 3.) - .5) + mix(.010, .048, w) * (vnoise(q * 7.7 + 41.) - .5) + .024 * (vnoise(q * 23.) - .5);
}
vec2 lawnEdge(vec2 p) { vec2 u = (p - uLawnR.xy) * uLawnR.zw; if (any(lessThan(u, vec2(0.))) || any(greaterThan(u, vec2(1.)))) return vec2(2., 0.); vec2 t = textureLod(uLawn, u, 0.).rg; float d = t.r * 2.5 - .5; return vec2(d < .3 ? d + ragged(p) : d, t.g); }
// Sunlight on turf seen from some way off, where one blade stands for many: a layer of leaves, not a flat sheet. Lommel and Seeliger's law for such layers (brighter than paint at flat angles,
// darker from above), with the hot spot of leaves that hide their own shadows when the sun is behind the eye. V to the eye, U up from the ground; 1 = like a painted surface.
// The young grass of April and May in the sun, after two photographs of one week, one with the sun behind the eye and one against it, each beside a brick walk in the same sun (green in linear light: lawn .75 of the walk with the sun
// behind, .5 to .6 against it; ours had .3 and .57). YOUNG: how far it is that time of year and sunny. FRESH: how much more a blade gives back and lets through than the colour in turf() says (grass.frag makes the light that comes through
// it from the same colour). youngSun: the share of the sun seen on it, by the direction alone: with the sun behind the eye the blades hide their own shadows, against it one looks into them, and what shines through and glances off is
// held down with it. Straight from above it is near 1, whatever way the sun stands. Blades, the ground between them and the carpet far away all take these same numbers, so that no ring shows where one follows on the other.
// TRYDEFS=OLDLAWN: as it was
#ifdef OLDLAWN
#define YOUNG 0.
#else
#define YOUNG (uHour.w * SUNNY * smoothstep(84., 104., DAY) * (1. - smoothstep(128., 160., DAY)))
#endif
const vec3 FRESH = vec3(2.55, 2.25, 2.4);
float youngSun(vec3 V) { float y = YOUNG; return y > 0. ? mix(1., mix(.28, 1.5, smoothstep(-.75, .75, dot(V.xy, normalize(uSunDir.xy + 1e-5)))), y) : 1.; }
float canopySun(vec3 V, vec3 U) { float s = max(dot(uSunDir.xyz, U), .06), v = max(dot(V, U), .06), g = acos(clamp(dot(V, uSunDir.xyz), -1., 1.)); float d = uHour.w * SUNNY * smoothstep(110., 130., DAY) * (1. - smoothstep(312., 326., DAY)), thick = mix(1., mix(.80, .77, smoothstep(205., 250., DAY)), d); /* thick summer grass: the far lawn hardly brighter than the near one (September 46 and 464, July 102 and 2216) */ return min(clamp(.80 / (s + v), mix(.62, .74, d), mix(mix(1.30, 1., uHour.w), .84, d)) * thick * /* between dense blades the sun is soon lost: a hundred views of each film, sun only */ (.90 + .55 * exp(-g * 2.6)) * youngSun(V), 1.45); }
// Without the sun, or under a low one, a lawn seen flat along is twice as bright as at one's feet: only the tips are seen, which have the whole sky, and none of the shade between them (23 November: .074 of the white paving near by, .17 across the lawns of Low Plaza; ours had .06 there).
float grazed(vec3 V, vec3 U) { return 1. + .80 * smoothstep(.24, .03, dot(V, U)) * step(.5, uHour.w) * max(1. - SUNNY, smoothstep(.70, .25, uSunDir.z)); }
// Lawns outside the fences of the campus: 0 on the campus (114th to 120th Street, Broadway to Morningside Drive) and in Barnard's block, 1 beyond; it changes on the asphalt of the streets between, where no lawn lies.
float beyond(vec2 p) {
    vec2 a = vec2(max(-128. - p.x, p.x - 296. + .16 * max(0., p.y - 140.)), abs(p.y - 8.) - 252.), b = abs(p - vec2(-199., 52.)) - vec2(41., 162.); return smoothstep(-2.5, 2.5, min(max(a.x, a.y), max(b.x, b.y)));
}
// How far such a lawn has gone into winter. After dated photographs of parks and house lawns between 77th and 125th Street: green still at the beginning of November, only duller than in summer (red to green .8 in linear light),
// olive with straw-coloured patches, paler than the green, at the end of December (.9 to 1.2), yellowest at the beginning of March (1.1), and each lawn in its own way. park: the parks turn later than the lawns between the houses.
float dormant(float park) { return DAY > 200. ? mix(.40, .22, park) * smoothstep(278., 306., DAY) + mix(.38, .56, park) * smoothstep(312., 356., DAY) : (.78 + .32 * smoothstep(10., 50., DAY)) * (1. - smoothstep(72., 102., DAY)); }
void wintered(inout Turf t, vec2 p, vec2 ew, float o) {
    float river = smoothstep(-296., -304., p.x), park = max(river, smoothstep(292., 298., p.x)), s = o * dormant(park); if (s <= 0.) return; float lot = smoothstep(.30, .70, vnoise(p * .021 + 5.)), n = vnoise(p * .31 + 41.) * .5 + vnoise(p * 1.3 + 9.) * .3 + vnoise(p * 4.7 + 27.) * .2;      // lot: from lawn to lawn
    t.live *= mix(vec3(1.), vec3(.66, 1.02, .90), o * river * smoothstep(278., 306., DAY) * (1. - smoothstep(318., 350., DAY)));      // the ground of Riverside Park is tinted brown: its grass has to be greener for it
    float tan_ = clamp(s * (.70 + .34 * lot) + s * 1.9 * (n - .5), 0., .92), l = dot(t.live, vec3(.2126, .7152, .0722)); t.dry = max(t.dry, tan_); t.live = mix(t.live, l * vec3(DAY < 200. ? 1.30 - .12 * park : 1.14, 1.01, .46), min(1., s * (.85 + .30 * lot)));
    float up = 1. + s * mix(.25, 1.35, park); t.live *= up; t.straw = mix(t.straw, vec3(1.16, 1., .58) * l * 2.1, .75 * min(1., s)) * mix(1., up, .8);      // withered blades lie flat and are paler than the green ones
    t.vig *= 1. - .22 * s; t.bare = max(t.bare, s * smoothstep(.62, .80, n + .16 * ew.y + .20 * smoothstep(.9, .1, ew.x)) * mix(.7, .35, park));
}
Turf turf(vec2 p, vec2 ew) {
    Turf t; vec2 q = p + 1.3 * (vec2(vnoise(p * .6 + 7.), vnoise(p * .6 + 31.)) - .5); float a = vnoise(q * .13 + 3.1), b = vnoise(q * vec2(.42, .55) + 11.), c = vnoise(q * 1.45 + 5.), d = vnoise(p * 5.3 + 2.);
    float m = a * .30 + b * .38 + c * .22 + d * .10, w = ew.y * (1. - .62 * uHour.w * smoothstep(128., 150., DAY) * (1. - smoothstep(292., 316., DAY))) /* watered and thick in the warm half: worn places show far less (July 2216, September 46) */ * (.55 + .9 * c) + .10 * smoothstep(.12, .0, ew.x);
    float dry = smoothstep(.40, .80, m) * .44 + .13 + .30 * w; t.dry = mix(clamp(dry, .05, .75), clamp(.03 + .22 * smoothstep(.55, .85, m) + .25 * w, 0., .6), GRASSY);
    t.bare = smoothstep(.56, .86, w + .40 * (d - .5) + .34 * smoothstep(.68, .84, m) * (1. - GRASSY)); t.vig = (.72 + .56 * vnoise(q * .8 + 17.)) * (1. - .45 * w) * mix(1., 1.12, smoothstep(.55, .3, m));
    vec3 g0 = mix(vec3(.042, .080, .0190), vec3(.080, .114, .023), smoothstep(.25, .75, vnoise(q * .29 + 23.) * .65 + d * .35)); t.live = mix(g0, mix(vec3(.045, .099, .023), vec3(.080, .136, .032), d * .4 + .6 * b), GRASSY);
    // hand-sized clumps: deep green and high where the grass is thick, pale, thin and full of straw between (the film at 172, 204 and 420 s has twice the colour of an even mat at 5 to 40 cm)
    float amp = uHour.w > .5 ? mix(.95, 1.25, smoothstep(236., 256., DAY) * (1. - smoothstep(284., 306., DAY))) : 1.4; vec2 pw = p + .16 * (vec2(vnoise(p * 4.1 + 3.), vnoise(p * 4.1 + 47.)) - .5); float lush = .5 + (smoothstep(.28, .72, c * .20 + vnoise(pw * 6.7 + 2.) * .30 + vnoise(pw * 13.1 + 13.) * .28 + vnoise(pw * 25. + 71.) * .22) - .5) * amp;      // most uneven after the summer
    if (uHour.w < .5) t.bare = max(t.bare, .55 * smoothstep(.60, .74, vnoise(p * vec2(1.7, 2.9) + 77.) * .55 + vnoise(p * 6.1 + 5.) * .45));      // earth showing in palm-sized patches (420 s)
    t.dry = clamp(t.dry + (.44 - lush) * mix(.34, .10, GRASSY), .03, .85); t.vig *= mix(.80, 1.16, lush); t.live *= mix(mix(vec3(1.22, 1.15, 1.06), vec3(.66, .86, .60), lush), mix(vec3(1.06, 1.03, .98) * 1.3, vec3(.94, 1., .92) * .66, lush), GRASSY);
    float heap = mix(1., mix(1.45, .55, lush), GRASSY);      // in the growing season the clumps differ in brightness, not in how much is withered: straw between them would look like a sick lawn (summer film at 8 m: .13 of the mean at 10 cm, .06 at 40 cm)
    vec2 wi = winter(p); t.dry = mix(mix(t.dry * mix(.62, 1., GRASSY), clamp(t.dry * 1.25 + .26, 0., .85), wi.x), t.dry * .5, wi.y); t.live *= mix(vec3(mix(.86, 1., GRASSY)), vec3(1.90, 1.38, 1.60), wi.x) * mix(vec3(1), vec3(1.90, 1.95, 1.45), wi.y); t.live *= mix(vec3(1), vec3(.86, .66, .60), wi.y * smoothstep(62., 58., p.x));      /* Marteleur's lawn is browner than Avery's (drone2 346) */ t.straw = STRAW * mix(1., 1.13, wi.x) * heap; vec3 fit = mix(vec3(.90, .88, .85), vec3(1), GRASSY); t.live *= fit; t.straw *= fit;
    if (uHour.w < .5) { vec3 k = mix(mix(vec3(.60, .60, .66), vec3(.62, .52, .66), wi.x), vec3(1), GRASSY); t.live *= k; t.straw *= mix(k, vec3(dot(k, vec3(.333))), .5); }      // the walk of December, measured again beside paving and walls (150, 172, 420, 1458 s): duller, half as bright
    if (ew.x < .6) t.dry = max(t.dry, .80 * GRASSY * smoothstep(.62, .16, ew.x + .3 * (d - .5)) * smoothstep(.60, .74, vnoise(p * 2.7 + 83.)));      // a few worn, straw-coloured spots of 20 to 50 cm along the stone (summer film)
    if (uHour.w > .5) {      // any hour, from dated photographs: less yellow-green than the film of the walk made of it, darker under a high sun that shines down between the blades than under a low one, and patchy
        float sun = SUNNY, sap = smoothstep(56., 82., DAY) * (1. - smoothstep(128., 160., DAY)), mar = sap * (1. - GRASSY); vec3 k = mix(mix(vec3(.44, .45, .55), vec3(.39, .33, .19) * mix(1., 1.7, smoothstep(272., 318., DAY)), GRASSY), vec3(.84, .86, 1.05) * mix(.42, .33, smoothstep(.40, .85, uSunDir.z)) * mix(vec3(1.), vec3(.86, .73, 1.02), sap), sun) * exp2((.20 + .80 * sap) * (vnoise(q * 1.05 + 51.) - .5) + (.15 + .75 * sap) * (vnoise(p * 3.1 + 13.) - .5) + .9 * sap * (vnoise(p * 11. + 29.) - .5)) * mix(1., .42, mar); t.dry = mix(t.dry, mix(.12, .80, smoothstep(.46, .62, vnoise(q * .35 + 61.) * .6 + vnoise(q * 1.3 + 19.) * .4)), .8 * mar);      /* March: green coming through, sandy patches between */
        k *= mix(vec3(1.), vec3(1.28, .88, 1.), (1. - sun) * (1. - GRASSY) * smoothstep(.46, .66, wi.x));      // under a grey sky the olive lawns stay olive (27 December, beside grey paving: red to green 1.0 to 1.07 on the eastern South Lawn; ours had .76)
        t.live *= k; t.straw *= sqrt(k) * mix(1., .50, sap); t.dry *= mix(1., .40, sap * smoothstep(74., 98., DAY)); }      // sap: the thick young grass of spring, deep green down between its blades (photographs of 26 March, 13 and 16 April)
    if (abs(DAY - 172.) > .5 && GRASSY > 0.) {
        float spring = smoothstep(84., 104., DAY) * (1. - smoothstep(128., 160., DAY)), late = smoothstep(272., 318., DAY), use = smoothstep(236., 256., DAY) * (1. - smoothstep(268., 292., DAY)); t.live *= mix(vec3(1.), vec3(.67, .69, .30), spring) * mix(vec3(1.), vec3(.95, .90, .82), late);
        // the first weeks of term wear the South Lawns down to the soil in places (22 September); they are sown again in October and even green by its end (28 October to 9 November)
        if (use > 0.) { float s = step(abs(p.x), 57.) * step(-204., p.y) * step(p.y, -118.) * use, k = s * smoothstep(.44, .60, vnoise(p * .052 + 40.) * .62 + vnoise(p * .21 + 8.) * .26 + d * .12); k *= .22; t.dry = max(t.dry, .82 * k); t.bare = max(t.bare, .52 * k); t.vig *= 1. - .5 * k; t.straw = mix(t.straw, vec3(.150, .108, .064), k); }      // seldom: the owner's walk late in September finds them whole, with a bald palm of earth here and there
        float ripe = smoothstep(214., 246., DAY) * (1. - smoothstep(284., 306., DAY)); t.live = mix(t.live, vec3(mix(t.live.r, t.live.g * .68, .8), t.live.g * .97, t.live.b * .80) * .91, ripe); t.live *= mix(vec3(1.), vec3(1.44, 1.36, 1.22), smoothstep(150., 172., DAY) * (1. - smoothstep(214., 246., DAY)));      /* July: paler than ours was (121 160 100 behind the hedge before Hamilton, 2318) */ t.straw *= mix(1., .95, ripe);      // olive at the end of the summer (472, 1640), as bright beside the pale stone as in the walk of September (46, 1836, 1880)
    }
    { float y = YOUNG; if (y > 0.) t.live *= mix(vec3(1.), FRESH, y); }
    // The end of the year before the hard frost, after dated photographs of 2026. Under a grey sky beside white paving a lawn stands at .077 of it on 23 November, still green, and at .071 on 10 December, duller and a little brown, with thin yellowish places
    // since the first days of the month, but no straw (ours stood at .12 to .16 and as pure as in May); in the sun of 17 November it is lighter than ours was. Not all at once: what is thin and trodden goes first.
    if (uHour.w > .5 && DAY > 284.) { float own = vnoise(p * .19 + 83.) * .5 + vnoise(q * .9 + 37.) * .5, late = smoothstep(290., 318., DAY) * GRASSY, wane = smoothstep(320., 344., DAY + 20. * (own - .5) + 8. * w), l = dot(t.live, vec3(.2126, .7152, .0722));
        t.live = mix(t.live, l * mix(vec3(.84, 1.12, .27), vec3(.93, 1.085, .40), wane), late * (1. - SUNNY)); t.live = mix(t.live, mix(t.live, l * vec3(.94, 1.08, .30), .5 * wane) * vec3(1.80, 1.64, 1.45), late * SUNNY); t.straw *= mix(1., .72, late * (1. - SUNNY)); t.dry = max(t.dry, .22 * late * wane * smoothstep(.45, .75, own)); }
    if (uHour.w > .5 && LAMPS > 0.) { vec3 k = mix(vec3(1.), vec3(.65, 1.03, 1.10), sat(LAMPS * 40.) * (1. - GRASSY)); t.live *= k; t.straw *= k; }      // under the lamps of December the lawns are olive green, no straw gold: beside the paving red to green .8 (photographs of 4 and 5 December 2026)
    float o = beyond(p); if (o > 0.) wintered(t, p, ew, o); return t;      // fit: measured on 21 frames of the film
}
// how much of the full stand of blades is drawn at a distance: in each patch the blades with a rank below this are, and they widen to make up for the others
uniform float uFeet;      // near one's feet the factor is this many times smaller (grass.cpp)
float lawnFar(float d) { return d * uGrass.x * mix(uFeet, 1., smoothstep(1.8, 5.5, d)); }
float stand(float de) { return pow(max(de, 1.), -1.5) * smoothstep(uGrass.z, uGrass.z * .45, de); }
