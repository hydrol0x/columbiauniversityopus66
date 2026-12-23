// What gathers on open paving: silt and sand in the joints and in hollows, earth from the beds, the walked middle, gum and drips where people stand, moss in the damp, winter salt. The map (src/silt.cpp, half a
// metre a square) says where: r fine stuff left behind, g earth, b feet (above .72: round bins, tables, benches), a damp. Seen in the 4K films:
//   brick        joints full of pale sand over areas of 2 to 6 m, next to dark ones (tour 190, 328, 384); near beds brown, then green (oct23 2438)
//   granite      rust-brown clouds of 30 to 90 cm in the middle of slabs, where water stands (tour 216, 236; oct23 1736)
//   concrete     an ochre band of 20 to 40 cm along walls, broad pale clouds, dark specks (tour 484, 574, kid 848)
//   winter       white salt in joints at stairs and ramps, dots of it on the slabs (tour 574, 1252)
// Everything swings about the mean of the surface, so that paving far away keeps its colour.
#ifndef INST
uniform sampler2D uSilt; uniform vec4 uSiltR;
void siltOn(int mat, vec2 p, float px, float jt, bool laid, Foot f, inout vec3 alb, inout float rough, inout vec3 N, inout float ao) {
    vec2 u = (p - uSiltR.xy) * uSiltR.zw; if (uSiltR.z <= 0. || px > .30 || any(lessThan(u, vec2(0.))) || any(greaterThan(u, vec2(1.)))) return; vec4 s = textureLod(uSilt, u, 0.); if (dot(s, vec4(1.)) < .01) return;
    bool stone = mat == GRANITEM || mat == PINKGRAN || mat == E_JURA || mat == STEPM || mat == STEPPINK || mat == PALEGR || mat == BLUEST || mat == AGGR, pour = mat == SLABM || mat == WALKM, road = mat == ASPH; if (!(laid || stone || pour || road)) return;      // ledges and copings belong to the weathering of walls
    float far = 1. - smoothstep(.10, .30, px), mid = 1. - smoothstep(.03, .09, px), fine = 1. - smoothstep(.003, .010, px), feet = min(s.b / .7, 1.), stand = smoothstep(.71, .95, s.b);
    float a = vnoise(p * .43 + 19.), b = vnoise(p * 1.9 + 47.), c = vnoise(p * 6.7 + 5.), d = mid > 0. ? vnoise(p * 23. + 13.) : .5, g = fine > 0. ? vnoise(p * 131.) : .5; float L = dot(alb, vec3(.30, .58, .12));
    // tone: broad clouds everywhere, stronger where silt lies
    float cloud = a * .50 + b * .32 + c * .18 - .5; alb *= 1. + far * cloud * (pour ? .22 : stone ? .20 : road ? .12 : .16) * (.6 + .8 * s.r); if (mid > 0.) alb *= 1. + mid * (d - .5) * (pour ? .07 : .05);
    // a veil of dried silt, with the tide line where a puddle dried up
    float lie = s.r * .95 + (a - .5) * .55 + (b - .5) * .42 + (c - .5) * .16, veil = smoothstep(.34, .72, lie) * (1. - .5 * feet) * (.72 + .56 * d), rim = exp(-abs(lie - .37) * 42.) * smoothstep(.06, .16, s.r) * mid; vec3 dust = mix(vec3(1.13, 1.01, .82), vec3(1.05, 1.01, .93), smoothstep(.35, .65, b));
    vec3 silt = dust * mix(L, .165, .30) * (L > .20 ? .90 : 1.); alb = mix(alb, silt, far * veil * (road ? .28 : laid ? .20 : .26)); alb *= 1. - .10 * rim * (road ? .4 : 1.); rough = mix(rough, .92, far * veil * .35);
    // stone: rust-brown clouds where water stands
    if (stone || pour) { float r = smoothstep(.56, .84, b * .50 + vnoise(p * 1.1 + 71.) * .36 + c * .22 + .16 * (s.r - .3)) * (stone ? 1. : .45); alb *= mix(vec3(1.), vec3(.78, .64, .48), .55 * r * far * (.8 + .4 * d)); alb *= 1. + .03 * far; }
    // joints
    if (jt > .0 && mid > 0.) {
        float full = smoothstep(.40, .56, s.r * .42 + a * .38 + b * .34 + c * .14 - .10 * feet), wet = smoothstep(.46, .74, s.a * .95 + (b - .5) * .7 + (c - .5) * .35 - .12 * feet), dirt = smoothstep(.30, .75, s.g + (c - .5) * .6);
        vec3 sand = mix(vec3(.225, .190, .148), vec3(.300, .265, .215), g) * (.72 + .56 * d), soil = vec3(.072, .055, .040) * (.6 + .8 * g), moss = mix(vec3(.040, .054, .018), vec3(.078, .096, .034), g) * (.6 + .8 * d);
        float k = jt * mid; alb = mix(alb, mix(sand, soil, dirt), k * full * .62); alb = mix(alb, moss, k * wet * .60); ao = mix(ao, 1., k * full * .35); rough = mix(rough, .95, k * max(full, wet));
    }
    // earth and chips thrown out of the beds, sand grains where silt lies, gum and drips where people stand
    if (fine > 0.) {
        float e = s.g * s.g * (1. - .4 * feet); alb = mix(alb, mix(vec3(.060, .045, .033), vec3(.150, .112, .075), c) * (.6 + .8 * g), .8 * fine * crumbs(p + 5.3, .10 * e + .025 * s.r, px));
        float gr = smoothstep(.70, .86, g) * veil * fine; alb = mix(alb, silt * 1.5, .35 * gr);
    }
    if (px < .03 && stand > 0.) { float w = spots(p + 1.7, .31, .009, .021, .55 * stand, px) * .34 + spots(p + 9.4, .57, .03, .10, .45 * stand, px) * .16; alb *= 1. - w; rough *= 1. - .3 * w; }
    // moss skin on ground that never dries
    float skin = smoothstep(.62, .95, s.a + (b - .5) * .5 + (c - .5) * .3) * (1. - feet * .8) * (road || pour ? .3 : 1.); alb = mix(alb, alb * vec3(.80, .90, .62), .55 * skin * far);
    // salt after frost: in joints near stairs and ramps, and in dots
    float frost = smoothstep(338., 350., uYear.x * 365.) + 1. - smoothstep(68., 84., uYear.x * 365.); frost *= 1. - WET;
    if (frost > 0. && mid > 0.) { float at = smoothstep(.40, .0, f.d) * step(.03, f.h) + smoothstep(.55, .95, s.r) * .5, z = smoothstep(.60, .78, a * .5 + b * .3 + c * .2) * at; vec3 SALT = vec3(.52, .52, .50); alb = mix(alb, SALT, frost * mid * z * (.30 * jt + .10 * smoothstep(.45, .8, d) + .35 * spots(p + 3.9, .060, .0010, .0035, .5, px))); }
    ao = min(ao, 1.);
}
#endif
