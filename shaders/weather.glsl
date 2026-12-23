// What a hundred winters leave on stone, brick and cast walls, driven by the shape (measured on the 4K films; score in tools/... of the author, places in brackets):
//   patches of 5 to 60 cm drift between green, pink and warm grey, stretched downwards on walls (feb21:344, feb21:440, tour 1350)
//   soot under every ledge, black in the angle itself, thin runs leaving it (feb21:760, tour 1504, 1800); green and black drips over the front of a ledge from its top (tour 876)
//   splash and green film where a face stands on a ledge or on the ground (tour 334), dirt in inner corners and hollows, leaks at open joints (feb21:240)
//   arrises rubbed pale where hands and rain reach them (tour 216), tops of ledges and benches mottled blue-grey and green (tour 400)
// Everything slower than a metre and the tone of single stones is drift.glsl's and the mean colour is kMat's: patches here are centred on nought.
// gIn: metres to what stands out at the sides of this face (+T, -T, +B, -B; 99: nothing), from src/weather.cpp. The marks are read from the metal masks (layer 11: r mottling,
// g runs, a a second mottling), so that they blur by themselves with distance.
#ifndef DMIN
#define DMIN 0
#endif
vec4 gIn = vec4(99.);
bool weathered(int m) { return m <= PINKGRAN || paleMat(m) || m == PALEGR || m == CONCR || m == PRECAST || m == QUARRY || m == CHAPELB || m == WINGB || m == ECBRICK || m == STACKB || m == PALEBR || m == SCHISTM || m == RUBBLE || m == BLUEST || m == STEPM || m == STEPPINK; }      // walls, trim and bases; paving and metals have their own
float heightAbove(vec3 gN, float dist) { vec2 gu = (vP.xy + gN.xy * .7 - uGzR.xy) * uGzR.zw; return dist < 160. && all(greaterThan(gu, vec2(0.))) && all(lessThan(gu, vec2(1.))) ? max(vP.z - textureLod(uGz, gu, 0.).r, -.2) : 99.; }
struct Wx { vec3 pat; float soot, run, wash, spk, edge, gain; };      // patches (lightness, pink against green, warm against blue), strength of soot, of runs, of green films, of specks, of pale arrises; gain keeps the mean colour
Wx wxOf(int mat, bool brick, bool pale) {
    if (brick) return Wx(vec3(.22, .03, .05), .45, .45, .20, 0., 0., 1.03);
    if (pale) return Wx(vec3(.26, .045, .13), .85, .22, .45, 0., .6, 1.04);
    if (mat == STEPM || mat == STEPPINK) return Wx(vec3(.22, .06, .10), .75, .12, .5, .7, .3, 1.05);      // risers show dark flecks and dirt under the nosing, no runs (tour 240); stonework.cpp gives each block its tone
    if (mat == PRECAST) return Wx(vec3(.15, .025, .06), .45, .26, .30, .3, .25, 1.04);      // smooth panels cast in the works stay far cleaner: faint marks under the sills (drone1:282, tour 1112)
    if (mat == CONCR) return Wx(vec3(.42, .045, .12), .9, .9, .8, .5, .3, 1.07);
    if (mat == PINKGRAN) return Wx(vec3(.40, .09, .16), .9, 1.25, .7, .6, .8, 1.09);
    return Wx(vec3(.42, .055, .16), .9, 1.15, .8, .7, .8, 1.08);      // grey and pale granite, steps, schist
}
// the two pictures at one place: a: clouds, nothing finer than 1 cm in them. b: on a wall the same mottling drawn out downwards, streaks of 4 to 20 cm, and in g runs a few mm wide; on tops finer clouds
void wxRead(vec2 q, vec2 dx, vec2 dy, vec2 k, bool warp, out vec4 a, out vec4 b, out vec2 m) {      // m: the clouds without what is larger than about 70 cm, which belongs to drift.glsl
    vec2 p = q * k + .17; if (warp) p += vec2(.26 * sin(q.x * .9) + .11 * sin(q.x * 2.1), .6 * sin(q.x * .77 + 1.));      // no two metres of a wall alike
    float sz = float(textureSize(uAlb, 0).x), full = log2(sz); vec3 at = vec3(q * .19 + .31, 11.); a = textureLod(uAlb, at, max(full - 8.7, log2(max(length(dx), length(dy)) * .19 * sz))); a = vec4(sqrt(a.rg), a.ba); vec4 a0 = textureLod(uAlb, at, full - 3.); m = vec2(a.r - sqrt(a0.r), a.a - a0.a);
#if DMIN < 90
    b = textureGrad(uAlb, vec3(p, 11.), dx * k * 2., dy * k * 2.); b = vec4(sqrt(b.rg), b.ba);
#else
    b = vec4(.572, .330, .285, .320);      // streaks are far below a pixel there: their mean (chosen so that no tone changes at 90 m)
#endif
}
void weather(int mat, bool brick, bool pale, vec3 gN, float dist, float hz, float jx, float occ, inout vec3 alb, inout float rough) {
    Wx W = wxOf(mat, brick, pale); bool wall = abs(gN.z) < .5, top = gN.z > .7; vec2 q = abs(gN.z) > .72 ? vP.xy : abs(gN.x) > abs(gN.y) ? vP.yz : vP.xz; float px = dist / (uProj[1][1] * uRes.y * .5), near = clamp(1.5 - px * 220., 0., 1.);
#ifdef INST
    q += vec2(vI.z * 37., vI.z * 11.);
#endif
    bool washed = pale && vE.w > 0. && vE.w < .02, clean = washed;      // Butler, marked by the height of its courses
#ifndef INST
    vec4 rim = min(gEd, gIn); float tall = rim.z + rim.w; if (pale && wall && tall > .24 && tall < .85) clean = true;      // a band or one rusticated block: its upper edge is a joint, no ledge that water runs from
#endif
    if (clean) W = Wx(vec3(.26, .125, .11), .5, 0., .35, 0., W.edge, 1.02);      // Butler: washed walls, soft pink and grey clouds with the bedding of the stone in them, tan at the foot (tour 1350, 1884)
    vec3 Px = dFdx(vP), Py = dFdy(vP); vec2 k = !wall ? vec2(.61) : clean ? vec2(.13, .62) : vec2(.74, .085); bool warp = wall && !clean; vec4 a, b; vec2 md; float turn = abs(gN.x) - abs(gN.y);      // seen along x or y; round shafts pass from one to the other
    if (abs(gN.z) > .72) wxRead(q, Px.xy, Py.xy, k, warp, a, b, md); else if (turn > 0.) wxRead(q, Px.yz, Py.yz, k, warp, a, b, md); else wxRead(q, Px.xz, Py.xz, k, warp, a, b, md);
#if DMIN < 45
    if (wall && abs(turn) < .14) { vec4 a2, b2; vec2 md2, o = q - (turn > 0. ? vP.yz : vP.xz); float t = .5 - .5 * abs(turn) / .14; if (turn > 0.) wxRead(vP.xz + o, Px.xz, Py.xz, k, warp, a2, b2, md2); else wxRead(vP.yz + o, Px.yz, Py.yz, k, warp, a2, b2, md2); a = mix(a, a2, t); b = mix(b, b2, t); md = mix(md, md2, t); }
#endif
    float m1 = md.x, m2 = md.y, n1 = b.r - .52, n2 = b.a - .31;
    if (wall && pale && !clean) n1 *= .4;
    vec3 d = vec3(m1 * .7 - m2 * .5 + n1 * .5, m1 * 1.1 - m2 * 1.5, m2 * 1.5 - m1 * .2) * W.pat; d.y = (d.y > 0. ? 1.3 * d.y : .4 * d.y) - .10 * W.pat.y;      // pink against grey, hardly green
    alb *= max(vec3(1. + d.x) + d.y * vec3(.8, -.24, .10) + d.z * vec3(.12, .06, -.9), .4);
    float s = 0., r = 0., g = 0., h = 0., moss = 0., rub = 0., up = gIn.z, foot = min(gIn.w, hz), side = min(gIn.x, gIn.y), old = smoothstep(.16, .52, a.a);      // soot, runs, green film, tan of the splash on pale stone; old: where dirt has gathered
    if (wall) {
        float st = smoothstep(.46, .82, b.r + .3 * m1 + .25 * m2), th = smoothstep(.16, .55, b.g), far_ = .25 + 1.5 * b.a + .8 * old, fall = up;      // broad streaks, thin runs, how far they reach
#ifndef INST
        if (gEd.z < fall) fall = gEd.z + 2. * smoothstep(.45, .12, hz);      // over the front of a ledge, from its edge
#endif
#ifdef INST
        fall = brick ? 9. : pale ? 1.2 * far_ : .45 * far_;      // things set up by themselves (pedestals, urns): their ledges are not known
#endif
        float w = fall < 4. ? exp(-fall / far_) * smoothstep(4., 3., fall) : 0.; r = st * (.12 + .70 * w) + th * smoothstep(.40, .66, b.r) * w * .7;
#ifndef INST
        float dl = vE.x * 255. / 127. * 8.; if (pale && dl < 7.9) s += .62 * smoothstep(.20, .46, a.a + .35 * m1 + .2 * n2) * exp(-dl * 1.1) * (.55 + .6 * b.r);      // grey-black clouds under the cornices that are never washed (John Jay, tour 1504)
#endif
        if (up < 4.) s += .75 * smoothstep(.022 + .05 * old, .0, up + .02 * n1) + .42 * exp(-up * 11.) * (.35 + old);
        if (foot < 1.2) { float f = foot + .16 * n1 - .06 * old; s += .55 * smoothstep(.018, .0, gIn.w + .012 * n2) * near + (pale ? .08 : .24) * smoothstep(.50, .0, f); float t = (.18 + .6 * old) * smoothstep(.20, .0, f); g += clean ? .08 * t : pale ? .3 * t : t; h = pale ? (.36 + .36 * smoothstep(.36, .66, a.r)) * smoothstep(.75, .05, f) : 0.; if (washed) h = (.70 + .45 * smoothstep(.36, .66, a.r)) * smoothstep(1.05, .45, f); }
#ifndef INST
        if (!brick && !clean && up > 4. && tall < .6 && hz > 2.4) { float c = smoothstep(.36, .60, a.a * .5 + b.r * .55 + .12 * (gN.y > .5 ? 1. : 0.)) * exp(-gEd.z * 5. * (1. - .5 * b.a)); moss += c * (.3 + .7 * smoothstep(2.4, 6., hz)); }      // the front of a cornice or hood nobody reaches: green and black from its top edge (feb21:760, tour 876)
#endif
        g += .55 * w * st * smoothstep(.45, .65, a.r) * (gN.y > .5 ? 1.5 : 1.);      // rain keeps the north side green
        if (jx < .25) r += .65 * exp(-jx * 24.) * smoothstep(.30, .62, a.a + .35 * th) * near;      // a joint that leaks
    } else if (top) { if (hz > .25) { float c = smoothstep(.40, .70, a.r * .6 + b.a * .8); g += .38 * c; r += .22 * smoothstep(.50, .75, b.r) * (.3 + old); } else r += .3 * smoothstep(.50, .75, b.r) * old; }
#ifdef INST
    if (pale && int(vE.y * 255. + .5) == 254 && hz > 2.4 && gN.z < .8) { float c = smoothstep(.25, .48, a.a * .5 + b.r * .55 + .12 * (gN.y > .5 ? 1. : 0.)) * exp(-vE.x * 255. / 250. * 5. * (1. - .5 * b.a)); moss += c; }      // the same on the hoods over windows and doors; vE.x: depth below their upper edge (ledge() in hall1896.h)
#endif
    if (gN.z > -.95 && gN.z < .95) { float lean = smoothstep(.10, .55, gN.z) * smoothstep(.84, .66, gN.z), under = smoothstep(-.12, -.6, gN.z); r += lean * .55 * smoothstep(.34, .66, b.r) * (.4 + old); g += lean * .65 * smoothstep(.42, .66, a.r + .3 * n2); s += under * .34 * (.3 + old); }      // mouldings: algae where rain lies, crust below
    if (gN.z < -.9 && !brick) { float l = smoothstep(.50, .62, a.r + .45 * n1); s += (pale ? .25 : .55) * smoothstep(.26, .50, a.a + .3 * n2) * (1. - .8 * l); alb *= 1. + (pale ? .08 : .38) * l; }      // soffits: soot in clouds, and ragged pale patches where lime has come through (tour 1100)
    s += .42 * exp(-side * 38.) + .9 * smoothstep(.70, .22, occ) * smoothstep(-.2, .5, .6 + n1);
#if !defined(INST) && DMIN < 45
    float e = min(min(gEd.x, gEd.y), min(gEd.z, gEd.w)); if (e < .04 && near > 0.) rub = W.edge * near * smoothstep(.022, .004, e + .025 * n1) * smoothstep(3.2, 1.6, hz);
#endif
    s = min(s * W.soot, 1.); r = min(r * W.run, 1.) * (1. - rub * .7); g = min(g * W.wash, 1.) * (1. - .6 * s);
    alb *= W.gain * mix(vec3(1.), vec3(.30, .285, .255), s * .85) * mix(vec3(1.), mix(vec3(.50, .52, .45), vec3(.55, .48, .39), smoothstep(.40, .64, a.r + .5 * n2)), r * .85) * mix(vec3(1.), vec3(.66, .73, .55), g * .8) * mix(vec3(1.), washed ? vec3(.965, .805, .70) : vec3(1.08, .94, .85), h) * mix(vec3(1.), vec3(.33, .36, .21), min(moss, 1.) * (pale ? .85 : .45)) * (1. + vec3(.17, .16, .14) * rub); rough = min(1., rough + .08 * (s + r + g));
#if DMIN < 45
    if ((mat == STEPM || mat == STEPPINK) && wall && px < .006) alb *= 1. - .5 * spots(q * vec2(.85, 1.15) + 1.7, .021, .0011, .0052, .62, px);      // the flecks of the risers, up to 1 cm
    if (W.spk > 0. && px < .004 && hz < 3.5) alb *= 1. - (wall ? 1. : .4) * W.spk * .6 * spots(q * vec2(.8, 1.3), .075, .0012, .0050, .40, px) - W.spk * .45 * spots(q * vec2(.7, 1.4) + 3.3, .21, .003, .011, .30, px);
#endif
}
