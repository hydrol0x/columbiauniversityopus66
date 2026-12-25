// Dressed pale stone: Indiana limestone, pale terracotta and precast, marble. Fitted to 4K footage: the stones are smooth and even and are told apart by their tone; joints
// are hairlines, except on the walls jointStyle() (world.cpp) names; dark runs start under mouldings, soot sits on ledges. vE.w: height of a course (1 = 2.55 m; below .02:
// a wall whose joints do not show, Butler), vE.y: where the courses start, its lowest bit: open joints, vE.x: metres below a ledge (127 = 8 m).
bool paleMat(int m) { return ISM(LIMEST) || ISM(TERRAC) || ISM(PALEST) || ISM(ASHLARM) || ISM(MARBLEM) || ISM(E_JURA); }
// stones laid end to end, no two quite the same length (x counted in mean lengths): number of the stone that holds x, and how far x is from its two ends
vec2 stoneIn(float x, float row, out vec2 e) {
    float c = floor(x), f = x - c, a = .42 * (hash12(vec2(c, row) + 3.7) - .5), b = 1. + .42 * (hash12(vec2(c + 1., row) + 3.7) - .5);
    if (f < a) { c -= 1.; f += 1.; b = a + 1.; a = .42 * (hash12(vec2(c, row) + 3.7) - .5); } else if (f > b) { c += 1.; f -= 1.; a = b - 1.; b = 1. + .42 * (hash12(vec2(c + 1., row) + 3.7) - .5); }
    e = vec2(f - a, b - f); return vec2(c, row);
}
struct Stone { vec2 jd, h, bo; float open; };      // signed distance to the nearest upright and bed joint, two random numbers, place on the sheet
// q: metres along the wall and up, ch: height of a course, ed: metres to the ends of the wall at +T and -T
Stone layStone(int mat, vec2 q, float ch, float phase, vec2 ed) {
    Stone s; float y = q.y / ch - phase, row = floor(y), f = y - row, L = IS(TERRAC) ? clamp(ch * 1.6, .42, .66) : clamp(ch * 2., min(1.05, ch * 3.), max(1.7, ch * 1.3)); vec2 e, id = stoneIn(q.x / L + .5 * mod(row, 2.) + .16 * hash11(row * 3.1), row, e); e *= L;
    if (ed.x + ed.y > L * .9) {      // no slivers at the end of a wall: a last piece shorter than a third is one with the stone before it
        float c = L * .34; if (ed.x < e.y) { if (ed.x + e.x < c) { id.x -= 1.; e.x = 9.; } } else if (ed.x - e.y < c) e.y = 9.;
        if (ed.y < e.x) { if (ed.y + e.y < c) { id.x += 1.; e.y = 9.; } } else if (ed.y - e.x < c) e.x = 9.;
    }
    s.jd = vec2(e.x < e.y ? -e.x : e.y, f < .5 ? -f * ch : (1. - f) * ch); s.open = mod(floor(phase * 255. + .5), 2.); s.h = hash22(id + 17.); s.bo = hash22(id + 5.); return s;
}
// A plain round shaft within reach was dressed with a drag from top to bottom: fine upright lines, 2 to 5 mm apart, broken off after a hand or two (north porch of Low, autumn film 1124). Known by its bend: radius 20 cm to 1 m; flat walls and flutes are left alone
void draggedShaft(vec3 gN, float dist, inout vec3 alb, inout vec3 N) {
#if TIER < 1
    return;
#endif
   if (dist > 4.5 || abs(gN.z) > .25) return; float px = length(fwidth(vP.xy)) * .7 + 1e-5, bend = length(fwidth(gN.xy)) / (length(fwidth(vP.xy)) + 1e-5), k = smoothstep(.8, 1.2, bend) * smoothstep(6., 4., bend) * sat(1.6 - px * 420.) * smoothstep(4.5, 3., dist); if (k <= 0.) return;
    float a = atan(gN.y, gN.x) * 118., z = vP.z * 2.7, b = vnoise(vec2(a, z)), c = vnoise(vec2(a * 2.3 + 9., z * 1.9)), d = vnoise(vec2(a + .3, z)), e = vnoise(vec2(a * 2.3 + 9.69, z * 1.9)), h = b * .6 + c * .4;
    alb *= 1. + k * (.17 * (h - .5) - .10 * smoothstep(.36, .18, h)); N = normalize(N + vec3(-gN.y, gN.x, 0.) * k * .55 * ((b - d) * .6 + (c - e) * .4));
}
// large marks: each stone its own faint clouds, rain, soot, splash; then the joints. mean: colour of the stone, foot: height above the ground (99: unknown)
void paleFace(int mat, bool ashlar, bool ledge, Stone s, vec2 q, vec3 gN, vec3 T, vec3 B, vec3 mean, float foot, inout vec3 alb, inout vec3 N, inout float rough, inout float ao) {
#if TIER < 1
    // a telephone: the scan evened out, runs under the ledges, splash at the foot, the joints. The rest is finer than its picture shows
    bool wall = abs(gN.z) < .5, clean = vE.w > 0. && vE.w < .02; float a = texture(uAlb, vec3(q * .043, 23.)).g + texture(uAlb, vec3(q * .0117 + .37, 23.)).g; alb *= clamp(1. + (a / .53 - 1.) * .15, .9, 1.1); if (vE.z < .002 && IS(MARBLEM)) return;
    if (wall) {
        float r1 = vnoise(vec2(q.x * 1.7, q.y * .06)), r2 = vnoise(vec2(q.x * 5.3, q.y * .13 + 7.)), runs = r1 * .6 + r2 * .4; if (clean) alb = mix(alb, mean, .35); alb *= mix((.925 + .07 * runs) * .985, 1., clean ? .6 : 0.);
#ifndef INST
        float dl = vE.x * 255. / 127. * 8.; if (dl < 7.9) alb *= 1. - vec3(.40, .395, .385) * (.55 + .5 * r1) * max(exp(-dl * 1.1) * .7, smoothstep(.34, .98, r2 * .85 + .08 + .25 * exp(-dl * .5)) * 1.15 * exp(-dl * .42));
        if (foot < 3.) alb *= mix(vec3(1.), vec3(.80, .805, .765), smoothstep(1., .05, foot + (runs - .5) * .7) * step(-1.5, foot) * .75);
#endif
    } else if (ledge && abs(gN.z) > .5) alb *= gN.z > 0. ? mix(vec3(.80, .80, .77), vec3(.62, .62, .57), sat(a * 1.9 - .5)) : vec3(.90, .89, .87);
    if (!ashlar) return; float k = clean ? .55 : 1.; vec2 jw = vec2(mix(.0018, .0038, s.open)), w = (vec2(fwidth(q.x), fwidth(q.y)) + 1e-4) * 1.4, d = abs(s.jd), cov = max(min(jw, d + .5 * w) - max(-jw, d - .5 * w), 0.) / w; float j = max(cov.x, cov.y);
    alb *= mix(vec3(1.), (1. + (s.h.x - .5) * .09) * mix(vec3(1.013, 1.008, .977), vec3(.983, 1.008, 1.026), s.h.y), clean ? .6 : 1.) * (1. - k * .69 * mix(d.y < jw.y + w.y ? .42 : .24, 1., s.open) * j) * (1. - k * .07 * exp(-min(d.x, d.y) * 60.)); ao *= 1. - .3 * j; rough = min(1., rough + .1 * j);
#else
    bool wall = abs(gN.z) < .5, clean = vE.w > 0. && vE.w < .02; vec2 qc = ashlar ? q * 1.6 + s.bo * 23. : q; float a = texture(uAlb, vec3(qc * .043, 23.)).g + texture(uAlb, vec3(q * .0117 + .37, 23.)).g;
    alb *= clamp(1. + (a / .53 - 1.) * .15, .9, 1.1) * (1. + .045 * (vnoise(qc * vec2(2.6, 3.4)) - .5) + .022 * (vnoise(qc * vec2(6.5, 11.) + 3.) - .5));
    if (IS(MARBLEM)) { vec2 g = qc + vec2(.3, .13) * vec2(vnoise(qc * 1.9), vnoise(qc * 1.9 + 7.)); g = vec2(g.x * .97 + g.y * .26, g.y * .97 - g.x * .26); float c = smoothstep(.38, .72, vnoise(qc * vec2(1.3, 2.3) + 9.)), v = smoothstep(.60, .92, vnoise(g * vec2(1.4, 21.)) * .7 + vnoise(g * vec2(4.7, 57.) + 3.) * .3), v2 = smoothstep(.62, .9, vnoise(g * vec2(7., 19.) + 11.) * .65 + vnoise(g * vec2(23., 41.)) * .35);
        alb *= 1.03 + .07 * (vnoise(qc * vec2(.9, 2.1) + 4.) - .5) - vec3(.30, .29, .25) * v * c - vec3(.24, .23, .20) * v2 * smoothstep(.5, .85, vnoise(qc * vec2(2.3, 3.) + 2.)); 
        if (abs(gN.z) > .9 && mean.b > .69 * mean.r) {      // the floor before the Goetze bench: a bluer kind, drawn through by slate-grey feathers that run one way; warm where leaves have lain
            vec2 e = q + .11 * vec2(vnoise(q * 2.3 + 1.), vnoise(q * 2.3 + 8.)); e = vec2(e.x * .80 + e.y * .60, e.y * .80 - e.x * .60); float n1 = vnoise(e * vec2(1.7, 13.) + 3.), n2 = vnoise(e * vec2(5.3, 47.) + 21.), n3 = vnoise(e * vec2(17., 120.)), f = n1 * .52 + n2 * .33 + n3 * .15;
            alb *= 1. - vec3(.52, .47, .38) * smoothstep(.56, .80, f) * (.25 + .75 * smoothstep(.30, .62, vnoise(e * vec2(.9, 2.6) + 5.))) - vec3(.10, .09, .07) * smoothstep(.40, .75, n2);
            alb *= mix(vec3(1.), vec3(.97, .88, .72), .75 * smoothstep(.50, .82, vnoise(q * 1.45 + 31.) * .7 + vnoise(q * 6.1) * .3)); }}
    if (vE.z < .002 && IS(MARBLEM)) return;      // the hall of Grant's Tomb: no rain in there
    if (wall) {
        float r1 = vnoise(vec2(q.x * 1.7, q.y * .06)), r2 = vnoise(vec2(q.x * 5.3, q.y * .13 + 7.)), r3 = vnoise(vec2(q.x * 15., q.y * .21 + 3.)), runs = r1 * .5 + r2 * .3 + r3 * .2, lay = vnoise(vec2(q.x * .11 + 9., q.y * .55));
        if (clean) alb = mix(alb, mean, .35); alb *= mix((.925 + .07 * runs) * (.97 + .06 * lay), 1., clean ? .6 : 0.);
#ifndef INST
        float dl = vE.x * 255. / 127. * 8.; if (dl < 7.9) {
            float under = exp(-dl * 1.1), drip = smoothstep(.34, .98, r2 * .5 + r3 * .3 + .2 * vnoise(vec2(q.x * 37., q.y * .9)) + .25 * exp(-dl * .5)) * 1.15 * exp(-dl * .42);
            alb *= 1. - vec3(.40, .395, .385) * (ashlar && s.open < .5 ? .62 : 1.) * (.30 + 1.0 * vnoise(vec2(q.x * 1.3, q.y * .7) + 5.) + .35 * vnoise(q * vec2(9., 1.6))) * max(under * .7, drip);
            if (vE.w == 0. && dl < .55) { float f = smoothstep(.44, .62, vnoise(vec2(q.x * 8.3, dl * .9)) * .62 + vnoise(vec2(q.x * 23., dl * 1.7 + 5.)) * .38) * (.30 + .9 * vnoise(vec2(q.x * 1.9, 4.))) * (1. - .8 * dl); alb *= (1. + .10 * under) * (1. - vec3(.50, .53, .49) * f); }      // string courses: broad dark runs from the moulding above
        }
        if (foot < 3.) { float w = smoothstep(1., .05, foot + (runs - .5) * .7 + (r3 - .5) * .15) * step(-1.5, foot); alb *= mix(vec3(1.), vec3(.80, .805, .765), w * .75) * (1. - .22 * smoothstep(.12, .0, foot) * step(-1.5, foot)); rough = min(1., rough + .06 * w); }
#endif
    } else if (ledge && abs(gN.z) > .5) alb *= gN.z > 0. ? mix(vec3(.80, .80, .77), vec3(.62, .62, .57), sat(a * 1.9 - .5)) : vec3(.90, .89, .87);      // soot settles on ledges and keeps under them
    if (!ashlar) return;
    // The joint is averaged over the pixel, so it thins out with distance without vanishing or crawling.
    float open = s.open, k = clean ? .55 : 1.; vec2 jw = vec2(mix(.0018, .0038, open)), fw = vec2(fwidth(q.x), fwidth(q.y)) + 1e-4, d = abs(s.jd); float px = max(fw.x, fw.y), near = clamp(1.4 - 220. * px, 0., 1.), chip = 0.;
    if (near > 0. && min(d.x, d.y) < .03) {      // arrises: not quite straight, a flake missing here and there on one side of the joint
        float side = dot(sign(s.jd), vec2(1., 3.)) * 7.; d = max(d - near * (vnoise(q * 90. + side) - .4) * .0008, 0.); chip = near * smoothstep(.0, .0025, .030 * (vnoise(q * 26. + side) * .7 + vnoise(q * 83. + side) * .3 - .62) - min(d.x - jw.x, d.y - jw.y));
    }
    vec2 w = fw * 1.4, cov = max(min(jw, d + .5 * w) - max(-jw, d - .5 * w), 0.) / w; float j = max(cov.x, cov.y), js = (.56 + .26 * vnoise(q * vec2(.7, 2.3) + 3.)) * mix(d.y < jw.y + fw.y ? .42 : .24, 1., open), odd = fract(s.h.x * 17.3);
    if (near > 0.) js = mix(js, .30 + .18 * vnoise(q * 260.) + .22 * smoothstep(jw.y * .2, jw.y * .7, -s.jd.y) * step(cov.x, cov.y), open < .5 ? clamp(1.6 - 900. * px, 0., 1.) : near);      // close up: mortar set back from the face, in the shade of the stone above it
    alb *= mix(vec3(1.), (1. + (s.h.x - .5) * mix(.085, .10, open)) * mix(vec3(1.013, 1.008, .977), vec3(.983, 1.008, 1.026), s.h.y) * (odd > .95 ? .92 : odd < .04 ? 1.06 : 1.), clean ? .6 : 1.);
    alb *= (1. - k * js * j) * (1. - .17 * chip * (1. - j)) * (1. - k * mix(.05, .11, open) * exp(-min(d.x, d.y) * 60.) * min(1., .02 / px) * (.3 + 1.4 * vnoise(q * 2.7))); ao *= 1. - .3 * j * near; rough = min(1., rough + .1 * j);
    vec2 nd = sign(s.jd) * smoothstep(jw + .0035, jw + .0004, d) * step(jw * .7, d) * clamp(.0035 / fw, 0., 1.); N = normalize(N + (T * nd.x + B * nd.y) * .45 * k + (T * (s.h.x - .5) + B * (s.h.y - .5)) * .014 * k);
#endif
}
// Cast walls (concrete that knows its height below a coping; tour 492): marks of the 10 cm boards, black crust in patches under the edge, thin tears, spots of lichen.
void castWall(vec2 q, float dl, vec3 mean, inout vec3 alb) {
    float low = exp(-max(dl - 2., 0.) * .9);      // far below the coping and out of the rain the face stays clean, light and a little warm (the gym's passage, kid 822)
    float bd = q.x * 10.3 + .25 * vnoise(vec2(q.x * 1.1, 8.)), bi = floor(bd), e = fwidth(q.x) * 10.3, w = .07 + .05 * hash11(bi + 9.), seam = smoothstep(.5 - max(w, e), .5, abs(fract(bd) - .5)) * min(1., w / e) * (.2 + .8 * hash11(bi + 3.)) * (.35 + .9 * vnoise(vec2(bi * 3.7, q.y * 2.3)));
    float tear = smoothstep(.56, .80, vnoise(vec2(q.x * 21., q.y * .8)) * .62 + vnoise(vec2(q.x * 57., q.y * 2.3)) * .38) * (.2 + vnoise(vec2(q.x * 2.1, 3.))) * exp(-dl * .9);
    float crust = smoothstep(.42, .62, vnoise(vec2(q.x * 5.3, dl * 1.6)) * .50 + vnoise(vec2(q.x * 17., dl * 5.)) * .30 + vnoise(q * vec2(43., 31.)) * .20 + .16 * exp(-dl * 7.)) * exp(-dl * dl * 9.);
    float spot = smoothstep(.70, .80, vnoise(q * vec2(33., 25.)) * .6 + vnoise(q * vec2(83., 97.)) * .4) * smoothstep(.40, .75, vnoise(q * 2.3 + 4.));
    alb = mix(alb, mean, .45) * mix(vec3(1.70, 1.64, 1.52), vec3(1.46, 1.49, 1.46), low) * (.94 + .12 * hash11(bi)) * (.93 + .14 * vnoise(q * vec2(1.3, 2.1))) * (1. - .52 * mix(.55, 1., low) * seam) * (1. - vec3(.50, .49, .50) * tear) * (1. - .70 * crust) * (1. - .45 * low * spot);
}

// The hall of Grant's Tomb (b_grant_hall.cpp): vE.x is the light of the amber panes (at night that of the lamps behind the cornices), vE.y daylight from the open door. The marble is waxed: panes, door and dome stand mirrored in it.
// Rooms that can be looked into (M_SASH with light baked in): what is near a door or a low window must not be a plain box. Large faces (vE.w = 3): floors of foot-square tiles
// with a speckle, their joints and a worn path of polish; ceilings of two-foot panels in white bars; walls of rolled paint with scuffs. Furniture: brown tints get a grain, the rest a hand's worth of soiling.
void indoors(vec3 gN, float dist, float px, bool big, inout vec3 alb, inout float rough) {
    float f = clamp(1.5 - px * 220., 0., 1.), lo = vnoise(vP.xy * 1.7 + vP.z) * .6 + vnoise(vP.xy * 5.3 + vP.z * 5.) * .4;
    if (big && gN.z > .7) { vec2 q = vP.xy / .305, id = floor(q), e = .5 - abs(fract(q) - .5); float j = clamp((.0016 - min(e.x, e.y) * .305) / px + .5, 0., 1.) * min(1., .0032 / px), h = hash12(id + 5.);
        alb *= (.90 + .20 * h * clamp(1.6 - px * 12., 0., 1.)) * (.88 + .24 * lo) * (1. + f * .34 * (vnoise(vP.xy * 210.) - .5)); alb *= 1. - .55 * j; rough = .30 + .22 * lo + .3 * j; return; }
    if (big && gN.z < -.7) { vec2 q = vP.xy / .61, e = .5 - abs(fract(q) - .5); float d = min(e.x, e.y) * .61, b = clamp((.012 - d) / px + .5, 0., 1.) * min(1., .024 / px), g = clamp((.016 - d) / px + .5, 0., 1.) * min(1., .030 / px); alb *= .94 + .10 * hash12(floor(q)) - f * .30 * smoothstep(.62, .75, vnoise(vP.xy * 95.)); alb *= 1. - .45 * g; alb = mix(alb, vec3(max(alb.r, max(alb.g, alb.b))) * 1.35, b * .8); return; }
    vec2 w = abs(gN.z) > .7 ? vP.xy : vec2(dot(vP.xy, vec2(-gN.y, gN.x)), vP.z);
    if (big) { alb *= .93 + .14 * vnoise(w * vec2(1.1, .7)) + .05 * f * (vnoise(w * 160.) - .5); alb *= 1. - .16 * smoothstep(.66, .80, vnoise(w * vec2(3.1, 9.))) * f; return; }
    float br = smoothstep(1.25, 1.9, alb.r / max(alb.b, 1e-3)) * step(.01, alb.r); vec2 s = w * (abs(gN.z) > .7 ? vec2(2.5, 46.) : vec2(46., 2.5));      // boards of wood lie flat or stand on end
    float g = vnoise(s + vnoise(w * 3.) * 3.) * .6 + vnoise(s * 2.7) * .4; alb *= mix(1., .74 + .52 * g, br * clamp(1.6 - px * 60., 0., 1.)); alb *= .90 + .20 * vnoise(w * 7.) ; rough = mix(rough, .42, .5);
}
void tombHall(int mat, vec3 alb, vec3 N, vec3 V, float dayIn, inout vec3 emit) {
    vec3 h = vP - vec3(-370.55, 459.1, 42.92); if (dot(h.xy, h.xy) > 185. || h.z > 34. || h.z < -6.) return;
    const vec3 AMB = vec3(1.17, .80, .42); vec3 night = vec3(1., .80, .54) * LAMPS * 190.; float K = 1.75 * dayIn;
    emit = alb * (vE.x * vE.x * (AMB * K * 1.9 + night) + dayIn * .9 * vE.y * vE.y * vec3(.95, 1., 1.05));
    if (!IS(MARBLEM) && !IS(PINKGRAN)) return;
    const vec2 cs = vec2(cos(.13614), sin(.13614)); vec3 p = vec3(h.x * cs.x + h.y * cs.y, -h.x * cs.y + h.y * cs.x, h.z), R = reflect(-V, N); R = vec3(R.x * cs.x + R.y * cs.y, -R.x * cs.y + R.y * cs.x, R.z);
    float nv = clamp(dot(N, V), 0., 1.), F = .045 + .80 * pow(1. - nv, 5.); vec3 env = vec3(0);
    float up = clamp(R.z, 0., 1.); env += (AMB * K * .24 + night * .04) * mix(.42, 1., up) * alb;      // walls and vaults
    if (p.z > -.8 && p.z < 9.4) {      // which end of the cross does the ray meet
        vec2 a = abs(R.xy) + 1e-4, sg = sign(R.xy), t2 = (vec2(11.5, 9.04) - sg * p.xy) / a; bool ex = t2.x < t2.y; float t = ex ? t2.x : t2.y; vec3 q = p + R * t; float s = ex ? q.y : q.x, b = .03 + (abs(N.z) > .7 ? .030 : .075) * t; bool south = !ex && R.y < 0.;
        float z = smoothstep(5.4 - b, 5.4 + b, q.z) * smoothstep(6.96 + b, 6.96 - b, q.z), k = 0.; for (int i = -1; i <= 1; i++) if (!(south && i == 0)) { float e = abs(s - 3.62 * float(i)); k += smoothstep(.78 + b, .78 - b, e); }
        env += AMB * dayIn * .62 * z * k; if (south) env += vec3(.95, 1., 1.06) * dayIn * 1.15 * smoothstep(1.15 + b, 1.15 - b, abs(s)) * smoothstep(5.4 + b, 5.4 - b, q.z);
        if (R.z > .55) { vec2 u = p.xy + R.xy * (21.3 - p.z) / R.z; float r = length(u); env += AMB * dayIn * .5 * smoothstep(5.4, 6.4, r) * smoothstep(8.6, 7.4, r) * smoothstep(-.2, .5, cos(12. * atan(u.y, u.x) + 3.14159)); }
    }
    emit += F * env;
}
