// What grows where on the lawns: shared by the surface of the turf (gbuffer.frag) and its blades (grass.vert), so that the two agree and the place where the blades end cannot be seen.
uniform sampler2D uLawn; uniform vec4 uLawnR;      // map of the lawns: r metres to the edge of the turf (-0.5 to 2), g how worn it is
uniform vec4 uGrass;                               // x: factor on distances (small pictures and weak machines see the lawn as if from farther away), y: blades are drawn, z: distance at which the last blade is gone
const vec3 STRAW = vec3(.270, .226, .122), SOIL = vec3(.082, .060, .040);
struct Turf { float dry, vig, bare; vec3 live; };  // share of dead leaves, vigour (1 is ordinary), bare soil, colour of the living leaves
// The turf does not end on a drawn line: it laps over the stone by a finger's breadth here and falls short of it there.
float ragged(vec2 p) { return .004 + .044 * (vnoise(p * 1.3 + 9.) - .5) + .040 * (vnoise(p * 5.1 + 3.) - .5) + .026 * (vnoise(p * 17.) - .5); }
vec2 lawnEdge(vec2 p) { vec2 u = (p - uLawnR.xy) * uLawnR.zw; if (any(lessThan(u, vec2(0.))) || any(greaterThan(u, vec2(1.)))) return vec2(2., 0.); vec2 t = textureLod(uLawn, u, 0.).rg; float d = t.r * 2.5 - .5; return vec2(d < .3 ? d + ragged(p) : d, t.g); }
Turf turf(vec2 p, vec2 ew) {
    Turf t; vec2 q = p + 1.3 * (vec2(vnoise(p * .6 + 7.), vnoise(p * .6 + 31.)) - .5); float a = vnoise(q * .13 + 3.1), b = vnoise(q * vec2(.42, .55) + 11.), c = vnoise(q * 1.45 + 5.), d = vnoise(p * 5.3 + 2.);
    float m = a * .30 + b * .38 + c * .22 + d * .10, w = ew.y * (.55 + .9 * c) + .10 * smoothstep(.12, .0, ew.x);
    float dry = smoothstep(.40, .80, m) * .44 + .13 + .30 * w; t.dry = mix(clamp(dry, .05, .75), clamp(.03 + .22 * smoothstep(.55, .85, m) + .25 * w, 0., .6), SEASON);
    t.bare = smoothstep(.56, .86, w + .40 * (d - .5) + .34 * smoothstep(.68, .84, m) * (1. - SEASON)); t.vig = (.72 + .56 * vnoise(q * .8 + 17.)) * (1. - .45 * w) * mix(1., 1.12, smoothstep(.55, .3, m));
    vec3 g0 = mix(vec3(.042, .080, .0190), vec3(.080, .114, .023), smoothstep(.25, .75, vnoise(q * .29 + 23.) * .65 + d * .35)); t.live = mix(g0, mix(vec3(.045, .099, .023), vec3(.080, .136, .032), d * .4 + .6 * b), SEASON); return t;
}
// how much of the full stand of blades is drawn at a distance: in each patch the blades with a rank below this are, and they widen to make up for the others
float stand(float de) { return pow(max(de, 1.), -1.5) * smoothstep(uGrass.z, uGrass.z * .72, de); }
