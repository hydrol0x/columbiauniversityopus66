// The flat roofs of the campus halls: bitumen felt, gravelled felt or pale sheet, by the brightness of the tint, better kept than those of the houses. mean: the even colour of the coat.
// Films: drone1 178 and drone2 324 (Uris: black felt; pale cement with black growth), drone2 30 (Butler: grey sheet, lighter lanes, drains with a dark halo), drone2 110 and 262 (Barnard).
// Only the campus between Broadway and Amsterdam Avenue, Barnard, and the halls over Revson Plaza; every other roof is flatRoof()'s (rears.glsl).
bool hallRoof(vec3 p) { return p.y < 216. && (abs(p.x) < 126. ? p.y > -272. : p.x < 0. ? p.x > -232. && p.y > -38. : p.x < 282. && p.y > -112. && p.y < 62.); }
// Low's roof between the pediment and the drum: old black felt out to the chimneys, the pale membrane bare in the south-west (drone1 42, drone2 60)
bool lowFelt(vec3 p) {
    if (abs(p.x) > 16. || p.y < -27.4 || p.y > -17.95 || p.z < 67.3 || p.z > 68.4) return false; vec2 a = p.xy + .05 * (vnoise(p.xy * 1.3) - .5), r = a - vec2(13.6, -20.4), l = a - vec2(-13.8, -19.4);
    return dot(r, vec2(-.371, -.928)) > 0. && dot(r, vec2(-.928, .371)) > 0. && dot(l, vec2(.931, -.364)) > 0. && dot(l, vec2(.55, -.835)) > 0. && a.x > -15.7 && dot(a - vec2(7.7, -27.4), vec2(-.275, .961)) > 0.
        && !(a.x < -2.5 && a.y < -23.2 && dot(a - vec2(-15.7, -28.4), vec2(.873, -.487)) > 0.); }
void deckRoof(vec3 tint, vec3 mean, vec3 gN, float dist, inout vec3 alb, inout vec3 N, inout float rough) {
    vec2 p = vP.xy; vec3 own = floor(vC.rgb * 255. + .5) / 255.; float s = hash12(own.xy * 713. + own.z * 91.) /* in whole steps: the colour handed over trembles in its last digit, and half the lines took another number */, L = dot(mean, vec3(.3, .59, .11)), px = dist * .0011 + .002; bool pale = L > .20, dark = L < .035; if (s > .5) p = p.yx;
    float n0 = vnoise(p * .11 + s * 40.), n1 = vnoise(p * .39 + 7.), n2 = vnoise(p * 1.7 + 3.), n3 = mix(.5, vnoise(p * 9.), sat(1.4 - px * 7.)), n4 = mix(.5, vnoise(p * 43.), sat(1.4 - px * 32.)); vec3 c = mix(mean, alb, dark ? .35 : .5);
    float wd = pale ? 1.95 : .96, r = p.x / wd + s * 7., ri = floor(r), rh = hash11(ri + s * 300.), sx = abs(fract(r) - .5) * wd, e = abs(mod(p.y + rh * 11., 10.) - 5.), w = pale ? .022 : .035;      // sheets side by side, the joints at their ends staggered
    float seam = max(sat((w - abs(sx - wd * .5 + .03)) / px + .5) * min(2. * w / px, 1.), sat((.03 - e) / px + .5) * min(.06 / px, 1.));
    c *= (1. + (dark ? .34 : pale ? .07 : .16) * (rh - .5)) * (.80 + .30 * n0 + .14 * n1); float low = n0 * .50 + n1 * .34 + n2 * .16, pool = smoothstep(.54, .66, low), rim = smoothstep(.030, .0, abs(n0 * .6 + n1 * .4 - .545)) * (.4 + .5 * n2);
    vec3 dust = vec3(.150, .140, .122); if (dark) { c = mix(c, dust, .09 * smoothstep(.35, .8, n1 * .5 + n2 * .3 + n3 * .2) + .035 * rim); c = mix(c, c * .62 + dust * .05, pool * .7); c *= 1. - .45 * seam; c += .012 * seam * step(.7, rh); }
    else { c = mix(c, c * vec3(.62, .60, .55), pool * (pale ? .30 : .62)); c = mix(c, dust * .8, rim * (pale ? .20 : .45)); float grow = smoothstep(.52, .66, n1 * .34 + n2 * .32 + n3 * .28 + n4 * .06 + .34 * (n0 - .5)); c = mix(c, vec3(.045, .043, .038), grow * (pale ? .10 : .66)); c *= 1. - (pale ? .26 : .30) * seam; }
    c *= .86 + .28 * smoothstep(.25, .75, vnoise(vec2(p.x * 1.3, p.y * .16) + 60.));      // washed along the fall
    vec2 g = vec2(9.7, 8.3), q = p + s * 90., k = floor(q / g), h = hash22(k), t = hash22(k + 9.1); if (h.x < .34) { vec2 d = q - (k + .5 + (t - .5) * .4) * g, z = vec2(.45 + 1.4 * h.y * h.y, .4 + 1.1 * t.x); float b = rfBox(d, z, vec2(px + .02)), rm = rfBox(d, z + .07, vec2(px + .03)) - b; c = mix(c, t.y < .5 ? vec3(.030, .029, .030) : t.y < .8 ? mean * 1.25 : vec3(.21, .21, .205), b * .72); c = mix(c, vec3(.026), rm * .55); }      // mends
    c *= pale ? .97 + .06 * n4 : .90 + .20 * n4; alb = c; rough = .95; N = normalize(mix(N, gN, .85) + vec3(n3 - .5, n2 - .5, 0.) * .02);
}
// Lids of plant and sheet roofs of painted or bare metal up there: dull with soot and rain, no mirror of the sky (drone2 30).
void dullLid(inout vec3 alb, inout float rough) { float d = vnoise(vP.xy * 1.9) * .6 + vnoise(vP.xy * 7.) * .4; rough = max(rough, .78 + .16 * d); alb *= .92 + .16 * d; }
