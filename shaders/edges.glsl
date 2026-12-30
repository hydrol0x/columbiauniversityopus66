// Where one material of the ground meets another, and where walls, steps and kerbs stand on it. src/borders.cpp finds these lines in the finished geometry; each square metre
// lists the ones that pass near it, so distances are exact. Seen in the 4K films (tour, 27 December 2021):
//   lawn at a kerb or path      the turf line wanders 1 to 3 cm to either side, laps over the stone here, shows a crumbling strip of earth 3 to 8 cm wide there (84, 96, 204 s)
//   planting behind a kerb      nought to 12 cm of dark earth and dead leaves in front of the plants (58, 72 s)
//   ring of mulch               grass is cut back to a dark lip, ground cover spills 3 to 15 cm over it (48, 420 s)
//   paving at kerb, step, wall  an open black joint 5 to 15 mm wide, dirt in the angle that fans out to 5 to 12 cm in places, green where it stays damp (48, 192, 744, 1848 s)
//   foot of the stone           brown or green to 2 to 15 cm, darkest in the last two (744, 876, 996 s)
//   gutter                      grit and sand, 5 to 30 cm (oct23:3400)
#ifndef INST
uniform usampler2D uEdC, uEdI, uEdS; uniform vec4 uEdR;      // squares (first << 8 | how many; lowest | highest << 16 in steps of 2 cm), lists, lines; corner and size of the table
#endif
struct Rim { float d, dz; int o; vec3 tint; };               // nearest border on this level: distance, how much higher the other side is, its material (-1: none) and tint
struct Foot { float d, h; vec2 n; float fall; };                         // nearest upright face: distance from its foot (on the ground) or height above it (on the face), direction towards it, dead leaves that gather there (0 to about 1.5)
#ifdef INST      // copies ask for no borders; and the vehicles' own two maps (auto.glsl) lie where these lists do: a driver that counts what a program only names refuses to draw it, and the cars are not there
void edgesAt(vec3 p, int mat, bool ground, out Rim r, out Foot f) { r = Rim(9., 0., -1, vec3(1)); f = Foot(9., 9., vec2(1, 0), 0.); }
#else
void edgesAt(vec3 p, int mat, bool ground, out Rim r, out Foot f) {
    r = Rim(9., 0., -1, vec3(1)); f = Foot(9., 9., vec2(1, 0), 0.); ivec2 c = ivec2(floor(p.xy - uEdR.xy)); if (any(lessThan(c, ivec2(0))) || any(greaterThanEqual(c, ivec2(uEdR.zw)))) return;
    uvec2 q = texelFetch(uEdC, c, 0).rg; int n = int(q.r & 255u), k0 = int(q.r >> 8); float h = (p.z + 200.) * 50.; if (n == 0 || h < float(q.g & 65535u) || h > float(q.g >> 16)) return;      // nothing here, or far above or below it
    uint m0 = n > 31 ? 4294967295u : (1u << uint(n)) - 1u, m1 = n > 32 ? 255u : 0u;      // the lines still to ask, one bit each; where there are many, a quarter of a metre knows which are out of reach
    if (n > 4) { ivec2 q4 = ivec2(fract(p.xy - uEdR.xy) * 4.); int w = n > 32 ? 2 : 1, at = k0 + (q4.y * 4 + q4.x + (ground ? 0 : 16)) * w; m0 = texelFetch(uEdI, ivec2(at & 2047, at >> 11), 0).r; if (w == 2) m1 = texelFetch(uEdI, ivec2((at + 1) & 2047, (at + 1) >> 11), 0).r; k0 += 32 * w; }
    for (int turn = 0; turn < 40 && (m0 | m1) != 0u; turn++) {
        uint m = m0 != 0u ? m0 : m1, bit = m & (~m + 1u); int k = int(floatBitsToUint(float(bit)) >> 23) - (m0 != 0u ? 127 : 95); if (m0 != 0u) m0 ^= bit; else m1 ^= bit;      // the lowest bit set, and its number
        int i = k0 + k, s = int(texelFetch(uEdI, ivec2(i & 2047, i >> 11), 0).r) * 2; vec4 a = uintBitsToFloat(texelFetch(uEdS, ivec2(s & 2047, s >> 11), 0)); vec2 ab = a.zw - a.xy, ap = p.xy - a.xy; float t = clamp(dot(ap, ab) / max(dot(ab, ab), 1e-8), 0., 1.); vec2 v = ab * t - ap; float d = length(v);
        if (d > (ground ? min(.40, max(r.d, f.d)) : min(.05, f.d))) continue;
        uvec4 b = texelFetch(uEdS, ivec2((s & 2047) + 1, s >> 11), 0); float z = uintBitsToFloat(b.x) + float(int(b.y << 16) >> 16) * .001 * t, dz = float(int(b.y) >> 16) * .001; int ml = int(b.z & 127u), mr = int(b.z >> 7 & 127u); bool foot = (b.z >> 14 & 1u) == 1u;
        if (!ground) { float lo = foot ? z : min(z, z + dz), hi = foot ? z + dz : max(z, z + dz); if (p.z < lo - .05 || p.z > hi + .03) continue; f.d = d; f.h = p.z - lo; continue; }
        if (foot) { if (d < f.d && z - p.z < .06 && p.z - z < min(.06, dz * .6) /* not the top of the very stone whose foot this is: kerbs less than 6 cm high got leaf mould and moss on top (flag 4) */) { f.d = d; f.n = v / max(d, 1e-4); f.h = dz; f.fall = float(b.z >> 15 & 31u) / 20.; } continue; }
        bool left; if (mat == ml && mat != mr) left = true; else if (mat == mr && mat != ml) left = false; else if (mat == ml) left = ab.x * ap.y - ab.y * ap.x > 0.; else continue;
        float own = left ? z : z + dz, up = left ? dz : -dz; if (abs(p.z - own) > .06) continue;
        if (d < r.d) { r.d = d; r.dz = up; r.o = left ? mr : ml; uint tc = left ? b.w >> 16 : b.w & 65535u; vec3 g = vec3(float(tc >> 11), float(tc >> 5 & 63u), float(tc & 31u)) / vec3(31., 63., 31.); r.tint = g * g * (g * .3 + .7); }
    }
}
#endif
// which of two neighbours grows, blows or crumbles over the other
int creep(int m) { return m == LAWN ? 4 : m == IVY ? 5 : m == E_GRAVEL ? 3 : m == LITTERM || m == LEAFBED ? 2 : m == E_MULCH || m == E_SOIL || m == BANKM ? 1 : 0; }
const bool SOFT = HAS(LAWN) || HAS(IVY) || HAS(E_GRAVEL) || HAS(LITTERM) || HAS(LEAFBED) || HAS(E_MULCH) || HAS(E_SOIL) || HAS(BANKM);      // something here creeps
// Shifts the border: a point close to it may show the neighbour's material, or bare earth where a planted one draws back from stone.
void edgeSwap(inout int mat, inout vec3 tint, inout vec2 uv, vec2 p, Rim r) {
    if (r.o < 0 || r.d > .17 || abs(r.dz) > .045) return; int a = creep(mat), b = creep(r.o); if (a == b) return; int hi = max(a, b), lo = min(a, b);
    float n1 = vnoise(p * 4.3 + 11.) - .5, n2 = vnoise(p * 15. + 5.) - .5, n3 = vnoise(p * 47.) - .5, n0 = vnoise(p * 1.1 + 23.) - .5, s;      // s: how far the creeping one reaches over
    if (hi == 4) s = lo > 0 ? .06 * n1 + .03 * n2 + .012 * n3 : ragged(p) + .012 * n3; if (hi == 4 && mat == KERB) s = min(s, .006 + .014 * n3);      // over the narrow stone of a kerb hang tips of blades, no turf (kid 1750)
    else if (hi == 5) s = lo > 0 ? .02 + .16 * n1 + .08 * n2 : -.035 - .13 * max(n0 + n1 * .8, -.25) + .05 * n2 + .02 * n3;
    else s = lo > 0 ? .20 * n1 + .11 * n2 + .05 * n3 : .05 * n1 + .04 * n2 + .025 * n3;
    if (a > b ? r.d < -s : r.d < s) { bool earth = a > b && b == 0; mat = earth ? (a == 4 || a == 5 ? E_SOIL : mat) : r.o; tint = earth ? vec3(.40, .33, .29) : r.tint; uv = p; }
}
// splinters and flakes, not drops: turned any way, longer than wide, with corners
float shard(vec2 p, float cell, float r0, float r1, float dens, float px) {
    vec2 c = floor(p / cell), h = hash22(c + 211.), g = hash22(c * 1.7 + 505.3); if (g.x > dens) return 0.; float r = mix(r0, r1, g.y * g.y), e = max(r * .12, px), a = h.x * 97.; vec2 d = p - c * cell - mix(vec2(r * 1.3), vec2(cell - r * 1.3), h); d = mat2(cos(a), sin(a), -sin(a), cos(a)) * d; d.x += d.y * (h.y - .5) * 1.4; d.y = d.y * (1.3 + 1.6 * fract(h.y * 7.3)) + .25 * r * (h.x - .5) + d.x * d.x / r * (g.y - .4) * .6; d = abs(d);
    return (1. - smoothstep(r - e, r + e, max(d.x + .35 * d.y, d.y * 1.15 + .2 * d.x))) * min(1., r * r * 1.7 / (e * e));
}
float crumbs(vec2 p, float dens, float px) { return max(shard(p, .019, .0014, .0068, dens * .8, px), shard(p * vec2(1., -1.) + 3.7, .0085, .0009, .0034, dens * 1.3, px)); }
// Dirt, joints and growth along the borders. hgt: height in the relief of the surface, 0 in its joints.
void edgeWear(int mat, vec3 P, float px, float hgt, bool ground, Rim r, Foot f, inout vec3 alb, inout float rough, inout vec3 N, inout float ao) {
    const vec3 DIRT = vec3(.050, .042, .032), GRIT = vec3(.190, .170, .138), MOSS = vec3(.052, .066, .021); vec2 p = P.xy; int kind = SOFT ? creep(mat) : 0;
    if (!ground) {                                                                  // the foot of a face: splashed earth, green film, the last two centimetres black
        if (f.d > .045 || f.h > .4 || f.h < -.010) return;      /* deeper it is hidden by the ground, or it is no foot at all: earth that touches the back of a ledge */  float u = dot(p, normalize(vec2(-N.y, N.x) + 1e-5)), n1 = vnoise(vec2(u * 2.3, 3.)), n2 = vnoise(vec2(u * 11., f.h * 9.)), n3 = vnoise(vec2(u * 43., f.h * 37.)); float g = smoothstep(.50, .78, vnoise(p * .23 + 41.) * .6 + n1 * .4), w = .03 + .13 * n1 * n1 + .05 * (n2 - .5);
        bool wx = weathered(mat) && !IS(STEPM) && !IS(STEPPINK);      // those get their green foot in weather.glsl
        float band = wx ? 0. : smoothstep(w, w * .15, f.h) * (.55 + .45 * n3), line = smoothstep(.009, .001, f.h + .008 * (n2 - .5)); alb *= mix(vec3(1), mix(vec3(.66, .59, .47), vec3(.62, .68, .40), g), band * (IS(KERB) ? .4 : .75)); alb = mix(alb, DIRT * .8, line * .60); rough = mix(rough, .92, .6 * band); ao *= 1. - .25 * line; return;
    }
    float n1 = vnoise(p * 2.1 + 7.), n2 = vnoise(p * 9.3 + 3.), n3 = vnoise(p * 37.), n0 = vnoise(p * .47 + 13.), low = 1. - smoothstep(.15, .7, hgt); vec3 soil = mix(DIRT, vec3(.092, .070, .048), n2);
    if (kind == 0) {
        bool road = IS(ASPH), rimmed = r.o >= 0 && abs(r.dz) < .03; float lip = step(-.008, r.dz);      // on a stone that stands higher than its neighbour the line found is where the flat top turns into the rounded edge, a finger inside the stone: the joint itself lies at the foot of that edge, not there
        if (rimmed && creep(r.o) == 0 && r.o != mat) {                              // two pavings: a cut joint filled with dirt
            bool laid = IS(HERRING) || r.o == HERRING || IS(HEXP) || r.o == HEXP || IS(HEXPL) || r.o == HEXPL || IS(ABLOCK) || r.o == ABLOCK; float w = laid ? .0030 + .0085 * n2 * n2 + .003 * n3 : .0020 + .0030 * n2, j = lip * clamp((w - r.d) / px + .5, 0., 1.) * min(1., 2. * w / px); alb *= 1. - .22 * exp(-r.d * 45.) * (.4 + n1); alb = mix(alb, DIRT * .75, j * .9); ao *= 1. - .35 * j; rough = min(1., rough + .1 * j);
        } else if (r.o >= 0 && abs(r.dz) < .045) {                                  // earth, leaf mould and clippings thrown on to it
            bool stone = IS(GRANITEM) || IS(PINKGRAN) || IS(E_JURA) || IS(KERB); float k = (stone ? .62 : 1.) * (r.o == LAWN ? .75 : r.o == LEAFBED || r.o == LITTERM ? 1.15 : 1.) * (.35 + 1.3 * n0), d = exp(-r.d * (stone ? 24. : 15.) / (.5 + n1)) * k;
            float gr = .45 * vnoise(mat2(.80, .60, -.60, .80) * p * 27.) + .33 * vnoise(mat2(.36, .93, -.93, .36) * p * 67.) + .22 * vnoise(mat2(.93, -.36, .36, .93) * p * 157.);      // turned three ways: on one grid the thin film read as rows of small squares (flag 4)
            alb = mix(alb, soil * (stone ? 1.2 : 1.5), min(sat(d * (.30 + .5 * low) * (stone ? 1.5 * smoothstep(.38, .74, gr) : .4 + 1.2 * gr)), stone ? .42 : 1.)); alb = mix(alb, soil * (.8 + .7 * n3), crumbs(p, sat(d * (stone ? .45 : .85)), px));      /* on stone a thin film: its grain stays in sight, a closed one read as a blurred brown strip */ float j = lip * clamp((.004 + .006 * n2 - r.d) / px + .5, 0., 1.) * min(1., .012 / px); alb = mix(alb, DIRT * .6, j * .8); ao *= 1. - .3 * j; rough = mix(rough, .95, sat(d));
        }
        if (f.d < .40 && f.h > .03) {                                               // in the angle under a kerb, step or wall
            float tall = smoothstep(.05, .5, f.h), fan = .018 + (.04 + .07 * tall) * smoothstep(.35, .9, n1 * .65 + n2 * .35) + (road ? .04 + .22 * n0 * n1 : 0.), d = smoothstep(fan * 1.6, fan * .15, f.d + .012 * (n3 - .5)), w = .003 + .008 * n2, j = clamp((w - f.d) / px + .5, 0., 1.) * min(1., w / px);
            alb *= 1. - (.10 + .10 * tall) * exp(-f.d * 11.); bool brick = IS(HERRING) || IS(PAVERM) || IS(DECKBRICK) || IS(TANPAVER); if (road && p.x > -118. && p.x < 148. && p.y > -262. && p.y < 222.) { road = false; d *= .45; }      /* blacktop inside the campus is swept: no pale grit of the gutters round every post (sept 186) */ alb = mix(alb, road ? mix(GRIT, soil, .15 + .45 * n2) : soil * 1.25, d * (.30 + .30 * low + .20 * n3) * (brick ? .55 : 1.)); alb = mix(alb, (road ? mix(GRIT, soil, step(.5, hash12(floor(p * 90.)))) : soil) * (.7 + .8 * n3), crumbs(p, sat(d * .55 + (road ? .22 : .02) * exp(-f.d * 6.)), px));
            float q = (road ? .05 + .42 * f.fall * n1 * (.4 + n0) : .02 + .11 * f.fall * n1) * (.7 + .5 * n2), m = smoothstep(q * 1.25, q * .35, f.d + .02 * (n3 - .5)) * min(1., f.fall * (road ? 2.4 : .9) * (.4 + n1)) * (.45 + .75 * vnoise(p * 71.)) * (brick ? .10 + .75 * smoothstep(.45, .75, vnoise(p * 31.) * .6 + n1 * .4) : 1.) /* crumbs and small heaps on brick: a closed film there read as a strip of stone along the kerb (flag 12) */; alb = mix(alb, mix(vec3(.128, .084, .052), vec3(.060, .042, .030), n2) * (.55 + 1.0 * vnoise(p * 113.)), min(m, .92)); rough = mix(rough, .95, min(m, 1.));      // leaf mould and torn leaves trodden into the angle (tour 18 s, foot of the median)
            float mo = smoothstep(.52, .70, n0 * .55 + n1 * .30 + .15 * tall) * (road ? .3 : 1.) * smoothstep(.09, .01, f.d) * smoothstep(.35, .65, n3 * .5 + n2 * .5); alb = mix(alb, MOSS * (.6 + .9 * n3), mo * (.35 + .5 * low)); alb = mix(alb, DIRT * .45, j * .92); ao *= (1. - .45 * j) * (1. - .22 * exp(-f.d * 26.)); rough = mix(rough, .93, sat(d + mo)); N = normalize(N - vec3(f.n, 0.) * .12 * (1. - smoothstep(.0, .016, f.d)) * step(px, .008));      /* barely a fillet: turned further away from the wall it caught the open sky and drew a pale line along every foot (flags 60, 62) */
        }
    } else {
        if (r.o >= 0 && creep(r.o) != kind && r.dz < .045 && kind < 4) { float d = exp(-r.d * 28.); alb *= 1. - .30 * d; }
        if (f.d < .3) { ao *= 1. - .35 * exp(-f.d * 20.); alb *= 1. - .30 * exp(-f.d * 30.); }
    }
}
