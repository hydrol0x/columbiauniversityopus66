// What gathers on open paving: silt and sand in the joints and in hollows, earth from the beds, the walked middle, gum and drips where people stand, moss in the damp, winter salt. The map (src/silt.cpp, half a
// metre a square) says where: r fine stuff left behind, g earth, b feet (above .72: round bins, tables, benches), a damp. Seen in the 4K films:
//   brick        joints full of pale sand over areas of 2 to 6 m, next to dark ones (tour 190, 328, 384); near beds brown, then green (oct23 2438)
//   granite      rust-brown clouds of 30 to 90 cm in the middle of slabs, where water stands (tour 216, 236; oct23 1736)
//   concrete     an ochre band of 20 to 40 cm along walls, broad pale clouds, dark specks (tour 484, 574, kid 848)
//   winter       white salt in joints at stairs and ramps, dots of it on the slabs (tour 574, 1252)
// Everything swings about the mean of the surface, so that paving far away keeps its colour.
#ifndef INST
uniform sampler2D uSilt; uniform vec4 uSiltR;
// slow noise for one fetch (drift.glsl), 0 to 1, repeats after 32 cells: only for what is broader than a hand, the finest two are worked out
float sn(vec2 p) { return clamp(.5 + .22 * drift1(p), 0., 1.); }
void siltOn(int mat, vec2 p, float px, float jt, bool laid, vec3 face, Foot f, inout vec3 alb, inout float rough, inout vec3 N, inout float ao) {
    vec2 u = (p - uSiltR.xy) * uSiltR.zw; if (uSiltR.z <= 0. || px > .30 || any(lessThan(u, vec2(0.))) || any(greaterThan(u, vec2(1.)))) return; vec4 s = textureLod(uSilt, u, 0.); if (dot(s, vec4(1.)) < .01) return;
    float lies = smoothstep(.74, .45, abs(vP.z - textureLod(uGz, (p - uGzR.xy) * uGzR.zw, 0.).r)); if (lies <= 0.) return; vec3 alb0 = alb, clear = N; float rough0 = rough, ao0 = ao;      // copings and benches stand out of it: gbuffer.frag asks for 75 cm, and that line ran slantwise over a coping like the edge of a second sheet
    bool stone = IS(GRANITEM) || IS(PINKGRAN) || IS(E_JURA) || IS(STEPM) || IS(STEPPINK) || IS(PALEGR) || IS(BLUEST) || IS(AGGR), pour = IS(SLABM) || IS(WALKM), road = IS(ASPH); if (!(laid || stone || pour || road) || (road && gIron > .5)) return;      // ledges and copings belong to the weathering of walls
    float far = 1. - smoothstep(.10, .30, px), mid = 1. - smoothstep(.03, .09, px), fine = 1. - smoothstep(.003, .010, px), feet = min(s.b / .7, 1.), stand = smoothstep(.71, .95, s.b);
    float a = sn(p * .43 + 19.), b = sn(p * 1.9 + 47.), c = sn(p * 6.7 + 5.), d = mid > 0. ? vnoise(p * 23. + 13.) : .5, g = fine > 0. ? vnoise(p * 131.) : .5; float L = dot(alb, vec3(.30, .58, .12));
    // tone: broad clouds where silt lies; the general drift of tone and hue is that of drift.glsl
    float cloud = a * .50 + b * .32 + c * .18 - .5; alb *= 1. + far * cloud * (pour ? .22 : stone ? .20 : road ? .12 : .16) * (.15 + 1.1 * s.r); if (mid > 0.) alb *= 1. + mid * (d - .5) * (pour ? .07 : .05);
    // poured concrete: clouds of a hand to half a metre and a dark spot every other square metre (tour 484, 574, 676, kid 890); what is broader, and the hue, comes from drift.glsl
    if (pour) { alb *= 1. + far * ((sn(p * 3.3 + 27.) - .5) * .26 + (c - .5) * .13); if (px < .03) alb *= 1. - .45 * spots(p + 2.3, 1.05, .006, .015, .55, px); }
    // a veil of dried silt, with the tide line where a puddle dried up
    float lie = s.r * .95 + (a - .5) * .55 + (b - .5) * .42 + (c - .5) * .16, veil = smoothstep(.34, .72, lie) * (1. - .5 * feet) * (.72 + .56 * d), rim = exp(-abs(lie - .37) * 42.) * smoothstep(.06, .16, s.r) * mid; vec3 dust = mix(vec3(1.12, 1.01, .88), vec3(1.05, 1.01, .95), smoothstep(.35, .65, b));
    vec3 silt = dust * mix(L, .165, .30) * (L > .20 ? .90 : 1.); alb = mix(alb, silt, far * veil * (road ? .28 : laid ? .20 : .26)); alb *= 1. - .10 * rim * (road ? .4 : 1.); rough = mix(rough, .92, far * veil * .35);
    // stone: rust-brown clouds where water stands
    if (stone || pour) { float r = smoothstep(.56, .84, b * .50 + sn(p * 1.1 + 71.) * .36 + c * .22 + .16 * (s.r - .3)) * (stone ? 1. : .6); alb *= mix(vec3(1.), stone ? vec3(.66, .61, .52) : vec3(.86, .75, .63), .75 * r * far * (.8 + .4 * d)); alb *= 1. + .03 * far; }      // measured: stain / clean stone beside it = .76 .76 .68 (tour 236), .56 .54 .49 (oct23 1736); concrete .94 .83 .71 to .73 .64 .62 (tour 574)
    // joints: swept full of the dust of the paving itself they all but close, over patches of 1 to 5 m (tour 328, 384, 392, 416); some are pale with sand, brown by the beds, green where it never dries
    if (jt > .0 && mid > 0.) {
        float lie2 = s.r * .55 + a * .52 + b * .34 + c * .14, full = smoothstep(.60, .86, lie2 - .06 * feet), pale = smoothstep(.60, .70, sn(p * .83 + 90.) * .62 + b * .20 + c * .18) * full, high = smoothstep(63., 60., abs(p.x + .5)) * (IS(PLAZAB) ? 0. : smoothstep(-64., -60., p.y)) * smoothstep(-32., -41., p.y), dry = smoothstep(.62, .30, s.a), wet = smoothstep(.62, .90, s.a * .95 + (b - .5) * .7 + (c - .5) * .35 - .12 * feet), dirt = smoothstep(.40, .85, s.g + (c - .5) * .6);
        vec3 sand = mix(vec3(.225, .190, .148), vec3(.300, .265, .215), g) * (.72 + .56 * d), soil = vec3(.072, .055, .040) * (.6 + .8 * g), moss = mix(vec3(.040, .054, .018), vec3(.078, .096, .034), g) * (.6 + .8 * d);
        // between red bricks the sand takes their colour and lies lower than they do: a joint is never paler than the brick beside it (photographs of 16 April 2026 at the benches by Earl Hall; in sun the cream sand made a white net of it)
        if (face.r > face.b * 1.3) { const vec3 W = vec3(.30, .58, .12); float lf = dot(face, W); sand = mix(sand, face * (dot(sand, W) / max(lf, 1e-4)), .55); sand *= min(1., .72 * lf / max(dot(sand, W), 1e-4)); }
        if (IS(HEXP) || IS(HEXPL)) pale = wet = 0.;      // the joints of the hexagons stay thin and dark, without moss (tour 52, 58, feb21 613)
        if (IS(PLAZAB)) pale = wet = 0.;      // Low Plaza: laid anew in 2026, its joints are dark and clean
        // the walk before Low, at the head of the steps, was swept full of pale sand; it stays where the sky is open and is gone in the shade, where the joints are dark and damp (film of early autumn, 628, 660, 1716, 1780; dark: 308, 436, 1140, 1364, 1684)
        // beside and behind Low the joints stand open and dark (sept 1082, 1132, 1140, 1218 to 1234, 1318, 1352); only behind the apse lie short pale stretches (1262, 1270, 1278)
        float ring = smoothstep(-41., -32., p.y) * smoothstep(76., 70., p.y) * smoothstep(78., 72., abs(p.x + .5)); if (ring > 0. && !(IS(HEXP) || IS(HEXPL))) { float apse = smoothstep(56., 58., p.y) * smoothstep(5., -2., p.x) * smoothstep(-36., -28., p.x); pale = mix(pale, .75 * apse * smoothstep(.48, .60, b * .45 + c * .55), ring); full *= 1. - .75 * ring * (1. - .6 * apse); }
        if (!(IS(HEXP) || IS(HEXPL))) { float swept = high * smoothstep(.22, .40, a * .5 + b * .3 + c * .2 + .25 * s.r); pale = max(pale, swept) * dry; full = max(full, swept * dry); alb *= 1. - .30 * jt * mid * (1. - dry) * (1. - wet); }
        vec3 dustB = vec3(.285, .176, .164) * (.72 + .56 * d); if (face.r > face.b * 1.3) dustB *= min(1., .90 * dot(face, vec3(.30, .58, .12)) / dot(dustB, vec3(.30, .58, .12)));      // nor is the dust: beside Earl Hall it stood white in the sun (photograph of 11 April 2026, 11:48)
        pale *= 1. - .8 * WET; float k = jt * mid, m = k * full * (IS(HEXP) || IS(HEXPL) ? .15 : .45) * (.62 + .30 * d); alb = mix(alb, face * (.84 + .22 * d), m); ao = mix(ao, vE.z, m); N = normalize(mix(N, vec3(0., 0., 1.), m * .8)); float hand = mix(1., .22 + .78 * smoothstep(.40, .60, sn(p * 9.7 + 3.) * .55 + b * .45), high) /* full for a hand's length, then nearly empty again */; alb = mix(alb, mix(sand, dustB, high) /* round Low it is dust of the bricks themselves, a dull pink, no sand (film 1770, 1776, measured) */, k * pale * hand * mix(.55, .92, high)); alb = mix(alb, soil, k * dirt * full * .60); alb = mix(alb, moss, k * wet * .60); rough = mix(rough, .95, k * max(full, wet));
    }
    // scored joints of the walks: soot and soil, and in autumn the crumbs of leaves (oct23 656); as far from them as wear() found
    if (gJoint >= 0. && mid > 0.) {
        float w = gJoint, on = smoothstep(.35, .65, b * .6 + s.r * .5 + a * .2), day = uYear.x * 365., fall = smoothstep(278., 300., day) * (1. - .7 * smoothstep(340., 362., day));
        alb = mix(alb, vec3(.105, .086, .066) * (.6 + .8 * d), .55 * mid * on * (1. - smoothstep(.008, .018 + px, w))); if (fine > 0. && w < .05) alb = mix(alb, mix(vec3(.16, .085, .035), vec3(.36, .24, .06), g), .85 * fine * crumbs(p + 1.9, .5 * fall * on * smoothstep(.05, .01, w), px));
    }
    // along walls, kerbs and steps the rain leaves a tan band a foot wide on concrete and stone (tour 574)
    if ((pour || stone) && f.d < .40 && f.h > .03) { float w = smoothstep(.34, .04, f.d + (b - .5) * .30 + (c - .5) * .12) * (.45 + .55 * a) * min(1., f.h * 6.); alb *= mix(vec3(1.), vec3(.80, .70, .58), w * (.75 + .5 * (d - .5)) * (stone ? .7 : 1.)); }
    // earth and chips thrown out of the beds, sand grains where silt lies, gum and drips where people stand
    if (fine > 0.) {
        float e = s.g * s.g * (1. - .4 * feet); alb = mix(alb, mix(vec3(.060, .045, .033), vec3(.150, .112, .075), c) * (.6 + .8 * g), .8 * fine * crumbs(p + 5.3, .10 * e + .025 * s.r, px));
        float gr = smoothstep(.70, .86, g) * veil * fine; alb = mix(alb, silt * (laid ? 1.15 : 1.5), (laid ? .12 : .35) * gr);
    }
    if (px < .03 && stand > 0.) { float w = spots(p + 1.7, .31, .009, .021, .55 * stand, px) * .34 + spots(p + 9.4, .57, .03, .10, .45 * stand, px) * .16; alb *= 1. - w; rough *= 1. - .3 * w; }
    // moss skin on ground that never dries
    if (laid) { float skin = smoothstep(.72, 1.05, s.a + (sn(p * 1.3 + 33.) - .5) * .6 + (c - .5) * .3) * (1. - feet * .8); alb = mix(alb, alb * vec3(.82, .90, .66), .5 * skin * far); }
    // salt from December to March, most in February: at the foot of walls and steps, in the joints of brick (feb21 759), as grains on it (419) and as a pale bloom in the middle of the hexagons (613)
    float day = uYear.x * 365., frost = (day > 200. ? .55 * smoothstep(338., 350., day) : (.55 + .45 * smoothstep(5., 30., day)) * (1. - smoothstep(68., 84., day))) * (1. - WET);
    if (frost > 0. && mid > 0.) {
        float at = smoothstep(.40, .0, f.d) * step(.03, f.h) + smoothstep(.55, .95, s.r) * .5, z = smoothstep(laid ? .53 : .50, laid ? .80 : .72, a * .5 + b * .3 + c * .2), seam = (pour || stone) && f.h > .03 ? exp(-max(f.d - .006, 0.) * 70.) * smoothstep(.40, .62, sn(p * 1.1 + 5.) * .7 + c * .3) : 0.; vec3 SALT = vec3(.52, .52, .50);
        alb = mix(alb, SALT, .55 * frost * mid * seam); alb = mix(alb, SALT, frost * mid * z * (at + .45) * (.20 * jt * (IS(HEXP) || IS(HEXPL) ? .1 : 1.) + (laid ? .040 * smoothstep(.30, .90, c * .5 + d * .3 + g * .2) : .10 * smoothstep(.30, .95, d * .8 + g * .2))));      // on the face of a brick a breath of white without an edge, on stone faint clouds
        if (px < .012) alb = mix(alb, SALT * .62, (road ? .5 : .34) * frost * spots(p + 3.9, .11, .0010, .0028, .7 * z * min(at + .5, 1.) * (road ? .3 : 1.), px));      // grains of salt: pale, not white dots (they shone on the bricks near the camera)
        if (IS(HEXP) || IS(HEXPL)) alb = mix(alb, SALT * .75, .16 * frost * (day > 200. ? .15 : 1.) /* the bloom is of February; College Walk is one even grey in December (tour 52 to 60) */ * mid * (1. - jt) * smoothstep(.40, .70, a * .5 + b * .3 + d * .2));
    }
    ao = min(ao, 1.); if (lies < 1.) { alb = mix(alb0, alb, lies); rough = mix(rough0, rough, lies); N = normalize(mix(clear, N, lies)); ao = mix(ao0, ao, lies); }
}
#endif
