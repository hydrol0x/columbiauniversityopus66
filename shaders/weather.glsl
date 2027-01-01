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
bool weathered(int m) { return m <= PINKGRAN || paleMat(m) || ISM(PALEGR) || ISM(CONCR) || ISM(PRECAST) || ISM(QUARRY) || ISM(CHAPELB) || ISM(WINGB) || ISM(PRESSB) || ISM(ECBRICK) || ISM(STACKB) || ISM(PALEBR) || ISM(SCHISTM) || ISM(RUBBLE) || ISM(ROCKM) || ISM(BLUEST) || ISM(STEPM) || ISM(STEPPINK); }      // walls, trim and bases; paving and metals have their own
float heightAbove(vec3 gN, float dist) {      // the map holds the topmost ground: beside a drop (the edge of a deck, a street under it) it climbs from one level to the other within a texel, and the foot of the wall would climb with it; what lies below a deck is not buried. An edge bends the ground or lifts it by far more than a slope does (.6 for one of forty in a hundred)
    vec2 gu = (vP.xy + gN.xy * .7 - uGzR.xy) * uGzR.zw, t = vec2(-gN.y, gN.x) * 1.6 * uGzR.zw; if (dist >= 160. || any(lessThanEqual(gu, vec2(0.))) || any(greaterThanEqual(gu, vec2(1.)))) return 99.;
    float g = textureLod(uGz, gu, 0.).r, a = textureLod(uGz, gu + t, 0.).r, b = textureLod(uGz, gu - t, 0.).r, h = vP.z - g; return mix(max(h, -.2), max(h, 2.), max(smoothstep(.9, 1.5, max(abs(a + b - 2. * g), .5 * abs(a - b))), smoothstep(-.6, -1.4, h)));
}
struct Wx { vec3 pat; float soot, run, wash, spk, edge, gain; };      // patches (lightness, pink against green, warm against blue), strength of soot, of runs, of green films, of specks, of pale arrises; gain keeps the mean colour
Wx wxOf(int mat, bool brick, bool pale) {
    if (IS(QUARRY)) return Wx(vec3(.05, .008, .012), .20, .22, .06, 0., 0., 1.);      // smooth pressed tiles hold no clouds of dirt: across a whole panel the films show one red (feb21 698: spread .06, here it was .22)
    if (brick) return Wx(vec3(.22, .03, .05), .45, .45, .20, 0., 0., 1.03);
    if (pale) return Wx(vec3(.24, .022, .065), .85, .22, .45, 0., .6, 1.04);
    if (IS(STEPM) || IS(STEPPINK)) return Wx(vec3(.15, .05, .07), .75, .12, .5, .5, .3, 1.04);      // risers show dark flecks and dirt under the nosing, no runs (tour 240); stonework.cpp gives each block its tone
    if (IS(PRECAST)) return Wx(vec3(.15, .025, .06), .45, .26, .30, .3, .25, 1.04);      // smooth panels cast in the works stay far cleaner: faint marks under the sills (drone1:282, tour 1112)
    if (IS(CONCR)) return Wx(vec3(.42, .045, .12), .9, .9, .8, .5, .3, 1.07);
    if (IS(PINKGRAN)) return Wx(vec3(.40, .09, .16), .9, .85, .30, .6, .8, 1.06);      // the Lion: brown-grey runs from the roll, nothing green (tour 430, feb21:440)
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
    Wx W = wxOf(mat, brick, pale); bool wall = abs(gN.z) < .5, top = gN.z > .7; vec2 q = abs(gN.z) > .72 ? vP.xy : abs(gN.x) > abs(gN.y) ? vP.yz : vP.xz; float px = dist / (min(uProj[1][1], 1.664) * PIXH * .5), near = clamp(1.5 - px * 220., 0., 1.);
#ifdef INST
    q += vec2(vI.z * 37., vI.z * 11.);
#endif
    int cm = 0;      // 1 to 120: depth below the coping in steps of 2 cm on the stained walls of poured concrete, 129 to 248: the same, cast against boards (stained() in area_northplaza.cpp, b_uris_terrace.cpp)
#ifndef INST
    if (IS(CONCR) && wall && vE.w == 0.) cm = int(vE.y * 255. + .5);
#endif
    bool clean = pale && vE.w > 0. && vE.w < .02;
#ifndef INST
    vec4 rim = min(gEd, gIn); float tall = rim.z + rim.w; if (pale && wall && tall > .24 && tall < .85) clean = true;      // a band or one rusticated block: its upper edge is a joint, no ledge that water runs from
#endif
    if (clean) W = Wx(vec3(.22, .040, .045), .5, 0., .35, 0., W.edge, 1.02);      // Butler: washed walls, soft grey clouds with the bedding of the stone in them, hardly any pink or green (tour 1764: a third of what stood here), tan at the foot (tour 1350, 1884)
    vec3 Px = dFdx(vP), Py = dFdy(vP); vec2 k = !wall ? vec2(.61) : clean ? vec2(.13, .62) : vec2(.74, .085); bool warp = wall && !clean; vec4 a, b; vec2 md; float turn = abs(gN.x) - abs(gN.y);      // seen along x or y; round shafts pass from one to the other
#ifdef ONCE
    for (int j = 0; j < (DMIN < 45 && wall && abs(turn) < .14 ? 2 : 1); j++) {      // wxRead() at one place: Microsoft's compiler writes a function out anew for each that calls it
        bool yz = (turn > 0.) == (j == 0), lies = abs(gN.z) > .72; vec4 a2, b2; vec2 md2, at = q; if (j > 0) at = (yz ? vP.yz : vP.xz) + (q - (turn > 0. ? vP.yz : vP.xz));
        wxRead(at, lies ? Px.xy : yz ? Px.yz : Px.xz, lies ? Py.xy : yz ? Py.yz : Py.xz, k, warp, a2, b2, md2); if (j == 0) { a = a2; b = b2; md = md2; } else { float t = .5 - .5 * abs(turn) / .14; a = mix(a, a2, t); b = mix(b, b2, t); md = mix(md, md2, t); }
    }
#else
    if (abs(gN.z) > .72) wxRead(q, Px.xy, Py.xy, k, warp, a, b, md); else if (turn > 0.) wxRead(q, Px.yz, Py.yz, k, warp, a, b, md); else wxRead(q, Px.xz, Py.xz, k, warp, a, b, md);
#if DMIN < 45
    if (wall && abs(turn) < .14) { vec4 a2, b2; vec2 md2, o = q - (turn > 0. ? vP.yz : vP.xz); float t = .5 - .5 * abs(turn) / .14; if (turn > 0.) wxRead(vP.xz + o, Px.xz, Py.xz, k, warp, a2, b2, md2); else wxRead(vP.yz + o, Px.yz, Py.yz, k, warp, a2, b2, md2); a = mix(a, a2, t); b = mix(b, b2, t); md = mix(md, md2, t); }
#endif
#endif
    float m1 = md.x, m2 = md.y, n1 = b.r - .52, n2 = b.a - .31;
    if (wall && pale && !clean) n1 *= .4;
    vec3 d = vec3(m1 * .7 - m2 * .5 + n1 * .5, m1 * 1.1 - m2 * 1.5, m2 * 1.5 - m1 * .2) * W.pat; d.y = (d.y > 0. ? 1.3 * d.y : .4 * d.y) - .10 * W.pat.y;      // pink against grey, hardly green
    alb *= max(vec3(1. + d.x) + d.y * vec3(.8, -.24, .10) + d.z * vec3(.12, .06, -.9), .4);
    bool poured = cm > 0;
    float s = 0., r = 0., g = 0., h = 0., moss = 0., rub = 0., up = poured ? 9. : gIn.z, foot = min(gIn.w, hz), side = min(gIn.x, gIn.y), old = smoothstep(.16, .52, a.a);      // soot, runs, green film, tan of the splash on pale stone; old: where dirt has gathered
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
        bool butl = clean && vP.y < -209. && vP.y > -262. && abs(vP.x) < 33.;      // damp clouds up to a metre over the terrace (sept 266)
        if (foot < 1.2) { float f = foot + .16 * n1 - .06 * old; s += .55 * smoothstep(.018, .0, gIn.w + .012 * n2) * near + (pale ? .08 : .24) * smoothstep(.50, .0, f); float t = (.18 + .6 * old) * smoothstep(.20, .0, f); g += clean ? .08 * t : pale ? .3 * t : t; if (pale) h = (.45 + .65 * smoothstep(.36, .66, a.r)) * smoothstep(1.05, .35, hz + .16 * n1) * (clean ? butl ? .34 : .22 : 1.); if (butl) s += .55 * smoothstep(.50, .80, a.r + .5 * (b.r - .4)) * smoothstep(1.25, .25, hz + .5 * n1) + .9 * smoothstep(.26, .10, f + .30 * (a.a - .32)) * smoothstep(.22, .50, a.r); }      // splash from the ground: tan and a little darker (Pulitzer tour 1884, Butler 1350, Kent 1248)
#ifndef INST
        if (!brick && !clean && up > 4. && tall < .6 && hz > 2.4) { float c = smoothstep(.36, .60, a.a * .5 + b.r * .55 + .12 * (gN.y > .5 ? 1. : 0.)) * exp(-gEd.z * 5. * (1. - .5 * b.a)); moss += c * (.3 + .7 * smoothstep(2.4, 6., hz)); }      // the front of a cornice or hood nobody reaches: green and black from its top edge (feb21:760, tour 876)
#endif
        g += .55 * w * st * smoothstep(.45, .65, a.r) * (gN.y > .5 ? 1.5 : 1.);      // rain keeps the north side green
#if DMIN < 45
        if (poured) {      // black crust with a torn edge under the coping, narrow drips from it, lime between them (tour 466, 492); board marks every 15 cm
            float dp = float(cm > 128 ? cm - 128 : cm) * .02, cr = smoothstep(.10, -.05, dp - .02 - .30 * smoothstep(.40, .84, b.r + .25 * b.g)) * (.55 + .45 * smoothstep(.25, .6, b.r)), dr = smoothstep(.30, .62, b.g * .8 + .5 * (b.r - .5)) * exp(-dp / (.10 + .9 * b.a + .5 * old));
            s += .75 * cr + .55 * dr; alb *= 1. + .30 * smoothstep(.46, .34, b.r) * smoothstep(1.3, .1, dp) * (1. - cr);
            if (cm > 128 && near > 0.) { float bx = q.x / .15, k0 = floor(bx), f = (bx - k0) * .15, t = hash11(k0 * 1.31 + 7.), fin = (.5 + .5 * smoothstep(.35, .60, b.a + .4 * t)) * near; vec2 ln = smoothstep(vec2(.006 + px), vec2(.002), abs(vec2(f - .007, f - .018))); alb *= (1. + .24 * (t - .5)) * (1. + fin * (.30 * ln.x - .62 * ln.y)); }
        }
#endif
        if (jx < .25) r += .65 * exp(-jx * 24.) * smoothstep(.30, .62, a.a + .35 * th) * near;      // a joint that leaks
    } else if (top) { if (hz > .25) { float c = smoothstep(.40, .70, a.r * .6 + b.a * .8); g += .38 * c; r += .22 * smoothstep(.50, .75, b.r) * (.3 + old); } else r += .3 * smoothstep(.50, .75, b.r) * old; }
#ifdef INST
    if (pale && int(vE.y * 255. + .5) == 254 && hz > 2.4 && gN.z < .8) { float c = smoothstep(.25, .48, a.a * .5 + b.r * .55 + .12 * (gN.y > .5 ? 1. : 0.)) * exp(-vE.x * 255. / 250. * 5. * (1. - .5 * b.a)); moss += c; }      // the same on the hoods over windows and doors; vE.x: depth below their upper edge (ledge() in hall1896.h)
#endif
    if (gN.z > -.95 && gN.z < .95) { float lean = smoothstep(.10, .55, gN.z) * smoothstep(.84, .66, gN.z), under = smoothstep(-.12, -.6, gN.z); r += lean * .55 * smoothstep(.34, .66, b.r) * (.4 + old); g += lean * .65 * smoothstep(.42, .66, a.r + .3 * n2); s += under * .34 * (.3 + old); }      // mouldings: algae where rain lies, crust below
    if (gN.z < -.9 && !brick) { bool pg = pale || IS(PALEGR); float l = smoothstep(.50, .62, a.r + .45 * n1); s += (pg ? .25 : .55) * smoothstep(.26, .50, a.a + .3 * n2) * (1. - .8 * l); alb *= 1. + (pg ? .08 : .38) * l; }      // soffits: soot in clouds, and ragged pale patches where lime has come through (tour 1100)
    s += .42 * exp(-side * 38.) + .9 * smoothstep(.70, .22, occ) * smoothstep(-.2, .5, .6 + n1);
#if !defined(INST) && DMIN < 45
    float e = min(min(gEd.x, gEd.y), min(gEd.z, gEd.w)); if (e < .04 && near > 0.) rub = W.edge * near * smoothstep(.022, .004, e + .025 * n1) * smoothstep(3.2, 1.6, hz);
#endif
    if (IS(GRANITEM) || IS(PALEGR) || IS(PINKGRAN)) r *= .35;      // dense stone: few runs
    if (IS(E_JURA) && abs(vP.x) < 56. && abs(vP.y + 68.) < 23. && vP.z < 47.9) { r *= .25; s *= .30; }      // the terrace walls round Low Plaza: grey clouds at the joints, no black runs (photograph of 23 November 2026)
    s = min(s * W.soot, 1.); r = min(r * W.run, 1.) * (1. - rub * .7) * (clean ? .45 : 1.); g = min(g * W.wash, 1.) * (1. - .6 * s);
    vec3 film = clean ? vec3(.70, .70, .68) : vec3(.66, .73, .55), streak = clean ? vec3(.53, .52, .51) : vec3(.50, .52, .45);      // Butler is stained grey, not green (sept 240, 272)
    alb *= W.gain * mix(vec3(1.), vec3(.30, .285, .255), s * .85) * mix(vec3(1.), mix(IS(PINKGRAN) ? vec3(.56, .50, .47) : streak, clean ? streak : vec3(.55, .48, .39), smoothstep(.40, .64, a.r + .5 * n2)), r * .85) * mix(vec3(1.), film, g * .8) * mix(vec3(1.), vec3(.965, .815, .715), h) * mix(vec3(1.), vec3(.33, .36, .21), min(moss, 1.) * (pale ? .85 : .45)) * (1. + vec3(.17, .16, .14) * rub); rough = min(1., rough + .08 * (s + r + g));
#if DMIN < 45
    if ((IS(STEPM) || IS(STEPPINK)) && wall && px < .006) alb *= 1. - .42 * smoothstep(.30, .62, a.r) * spots(q * vec2(.85, 1.15) + 1.7, .021, .0010, .0048, .55, px);      // the flecks of the risers, up to 1 cm
    if (W.spk > 0. && px < .004 && hz < 3.5) alb *= 1. - (wall ? 1. : .4) * W.spk * .6 * spots(q * vec2(.8, 1.3), .075, .0012, .0050, .40, px) - W.spk * .45 * spots(q * vec2(.7, 1.4) + 3.3, .21, .003, .011, .30, px);
#endif
}
#ifndef INST
// Brick paving under feet and wheels: a mauve-grey film over patches of half a metre to two metres, between them the red of the brick (tour 728, 430); grey and olive bricks in groups (tour 346);
// trodden gum; curved scuffs of cart wheels. Swings about the mean. unit: two random numbers of the brick, near: 1 where single bricks can be told apart
void trodden(vec2 p, vec2 unit, float near, float px, float dist, inout vec3 alb) {
    float w = smoothstep(150., 70., dist); if (w <= 0.) return;
    float b = drift1(p * 1.7 + 9.), k = smoothstep(-.8, 1.1, drift1(p * .6 + 3.) * .6 + b * .6 + (UPTO(60.) ? drift1(p * 5.3 + 21.) * .45 : 0.)) - .44; alb *= 1. + w * k * vec3(-.14, .005, .03);
    if (near > 0.) { float odd = step(1. - .11 * smoothstep(.2, 1.7, b), fract(unit.x * 5.7 + unit.y * 2.3)) * near, L = dot(alb, vec3(.30, .58, .12)); alb = mix(alb, L * mix(vec3(1.16, 1., .82), vec3(1.14, .95, .98), unit.y), .34 * odd); alb *= 1. + near * ((unit.y - .5) * vec3(.05, -.02, -.02) + (unit.x - .5) * .05); }
#if DMIN < 45
    if (px < .02) alb *= 1. - .34 * spots(p + 4.1, .78, .008, .019, .5, px);
    vec2 c = floor(p / 7.), h = hash22(c + 31.7); if (h.x < .4) { vec2 f = p - c * 7.; float R = 3. + 7. * h.y, d = abs(length(f - 3.5 - (R - .6) * vec2(cos(h.x * 47.), sin(h.x * 47.))) - R), e = min(min(f.x, f.y), min(7. - f.x, 7. - f.y)); d = min(d, abs(d - .62)); alb *= 1. - .17 * smoothstep(.045 + px, .02, d) * smoothstep(.2, 1.6, e) * smoothstep(-.6, .9, b); }
#endif
}
#endif
