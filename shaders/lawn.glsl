// What grows where on the lawns: shared by the surface of the turf (gbuffer.frag) and its blades (grass.vert), so that the two agree and the place where the blades end cannot be seen.
uniform sampler2D uLawn; uniform vec4 uLawnR;      // map of the lawns: r metres to the edge of the turf (-0.5 to 2), g how worn it is
uniform vec4 uGrass;                               // x: factor on distances (small pictures and weak machines see the lawn as if from farther away), y: blades are drawn, z: distance at which the last blade is gone
const vec3 STRAW = vec3(.270, .226, .122), SOIL = vec3(.082, .060, .040);
struct Turf { float dry, vig, bare; vec3 live, straw; };  // share of dead leaves, vigour (1 is ordinary), bare soil, colour of the living and of the dead leaves
// How far a lawn has gone into winter, from the 4K film of 27 December 2021: x olive to straw (1: College Walk, Low Plaza and the lawns before Butler, 86 to 204 s: (90,86,56) in sRGB; half: Revson,
// 984 to 1056 s: (83,89,52)), y still fresh (Avery court, 684 s: (98,126,58)). The upper campus lies between (420 s: (70,91,54)).
vec2 winter(vec2 p) {
    float south = smoothstep(58., 54., abs(p.x)) * smoothstep(-206., -202., p.y) * smoothstep(-40., -44., p.y), revson = smoothstep(112., 116., p.x) * smoothstep(210., 206., p.x) * smoothstep(-94., -90., p.y) * smoothstep(28., 24., p.y);
    float park = smoothstep(218., 230., max(abs(p.x), abs(p.y) - 130.)), avery = smoothstep(30., 34., p.x) * smoothstep(104., 100., p.x) * smoothstep(118., 122., p.y) * smoothstep(182., 178., p.y); return vec2(max(max(south, .52 * revson), .45 * park), avery) * (1. - SEASON);
}
// The turf does not end on a drawn line: it laps over the stone by a finger's breadth here and falls short of it there.
float ragged(vec2 p) { return .004 + .115 * (vnoise(p * 1.3 + 9.) - .5) + .105 * (vnoise(p * 5.1 + 3.) - .5) + .055 * (vnoise(p * 17.) - .5); }
vec2 lawnEdge(vec2 p) { vec2 u = (p - uLawnR.xy) * uLawnR.zw; if (any(lessThan(u, vec2(0.))) || any(greaterThan(u, vec2(1.)))) return vec2(2., 0.); vec2 t = textureLod(uLawn, u, 0.).rg; float d = t.r * 2.5 - .5; return vec2(d < .3 ? d + ragged(p) : d, t.g); }
Turf turf(vec2 p, vec2 ew) {
    Turf t; vec2 q = p + 1.3 * (vec2(vnoise(p * .6 + 7.), vnoise(p * .6 + 31.)) - .5); float a = vnoise(q * .13 + 3.1), b = vnoise(q * vec2(.42, .55) + 11.), c = vnoise(q * 1.45 + 5.), d = vnoise(p * 5.3 + 2.);
    float m = a * .30 + b * .38 + c * .22 + d * .10, w = ew.y * (.55 + .9 * c) + .10 * smoothstep(.12, .0, ew.x);
    float dry = smoothstep(.40, .80, m) * .44 + .13 + .30 * w; t.dry = mix(clamp(dry, .05, .75), clamp(.03 + .22 * smoothstep(.55, .85, m) + .25 * w, 0., .6), SEASON);
    t.bare = smoothstep(.56, .86, w + .40 * (d - .5) + .34 * smoothstep(.68, .84, m) * (1. - SEASON)); t.vig = (.72 + .56 * vnoise(q * .8 + 17.)) * (1. - .45 * w) * mix(1., 1.12, smoothstep(.55, .3, m));
    vec3 g0 = mix(vec3(.042, .080, .0190), vec3(.080, .114, .023), smoothstep(.25, .75, vnoise(q * .29 + 23.) * .65 + d * .35)); t.live = mix(g0, mix(vec3(.045, .099, .023), vec3(.080, .136, .032), d * .4 + .6 * b), SEASON);
    vec2 wi = winter(p); t.dry = mix(mix(t.dry * mix(.62, 1., SEASON), clamp(t.dry * 1.25 + .26, 0., .85), wi.x), t.dry * .5, wi.y); t.live *= mix(vec3(mix(.86, 1., SEASON)), vec3(1.90, 1.38, 1.60), wi.x) * mix(vec3(1), vec3(1.90, 1.95, 1.45), wi.y); t.straw = STRAW * mix(1., 1.13, wi.x); vec3 fit = mix(vec3(.90, .88, .85), vec3(1), SEASON); t.live *= fit; t.straw *= fit; return t;      // fit: measured on 21 frames of the film
}
// how much of the full stand of blades is drawn at a distance: in each patch the blades with a rank below this are, and they widen to make up for the others
float stand(float de) { return pow(max(de, 1.), -1.5) * smoothstep(uGrass.z, uGrass.z * .72, de); }
