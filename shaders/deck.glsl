// The boarded plaza before Pupin and Schapiro. Films (kid 916 to 954, tour 498 to 522, 264 pixels to the metre at best): boards of 14 cm at 14.6 cm from middle to middle, 3.66 m long, their gaps
// 5 mm in the field and nearly shut on the slopes; one even khaki brown with a sandy skin, no grain, no screws in sight; pale crumbs and gum; along some joints the edge has broken away and was
// filled dark. At the foot of the slopes grey ribbed plates, 55 cm wide (85 at the ramp to College Walk), 3.05 m long, scuffed pale along the ribs and stained dark.
// k: 0 boards running uptown, 1 boards across, 2 plates across, 3 plates running uptown (world.cpp)
// Boards laid anew, as the owner's photographs of November 2026 show them: eight grey ones, one length of 3.66 m, across the slope at the head of the ramp, and a field of clean salmon ones north of them.
bool greyBoards(vec2 p, int k, float r) { return k == 1 && p.y < 150. && r > 3.5 && p.x > -53.16 && p.x < -49.5; }
void deckAt(vec2 p, int k, out vec2 id, out vec2 f, out vec2 b) {
    bool ew = k == 1 || k == 2; float a = p.x > 100. ? p.x : k == 0 ? -36.81 - p.x : k == 1 ? p.y - (p.y < 150. ? 128.05 : p.y < 174. ? 171.45 : 175.70) : k == 2 ? (p.y < 150. ? p.y - 127.2 : p.y > 175. ? 177.4 - p.y : 173.4 - p.y) : p.x > -50. ? -36.26 - p.x : p.x > -60. ? p.x + 58.2 : p.x > -75. ? -67.15 - p.x : p.x > -90. ? p.x + 88.42 : p.x + 94.55, x = ew ? p.x : p.y;
    float w = k == 1 ? (p.y < 150. ? .15083 : p.y < 174. ? .15 : .14375) /* whole boards between the plates and the field: a sliver was left (owner's flag 43) */ : k < 2 ? .1457 : k == 2 && p.y < 150. ? .85 : .55, l = k < 2 ? 3.66 : 3.05, v = a / w, r = floor(v); x = x / l + (k < 2 ? floor(hash11(r * 3.1 + 1.7) * 9.) / 9. : .37); if (greyBoards(p, k, r)) x = (p.x + 53.16) / 3.66; float n = floor(x), c = (v - r) * 2. - 1.;      // the ends meet on the joists, 41 cm apart
    id = vec2(n, r + 700. * float(k)); f = vec2((x - n) * 2. - 1., ew ? c : -c); b = vec2(l, w) * .5;
}
void deckSkin(vec2 p, int k, vec2 id, vec2 sf, vec2 sb, vec3 gN, inout vec3 alb, inout vec3 N, inout float rough, inout float ao) {
    bool ew = k == 1 || k == 2; vec2 fw = vec2(fwidth(p.x), fwidth(p.y)) + 1e-4, lp = ew ? p.yx : p, fl = ew ? fw.yx : fw, d = ((1. - abs(sf)) * sb).yx; float h1 = hash12(id + 5.), h2 = hash12(id * 1.7 + 31.), px = max(fw.x, fw.y), seen = clamp(1.4 - max(fl.x / sb.y * .5, fl.y / 1.5) * 2., 0., 1.), j; vec2 g = vec2(0.); vec3 A;
    float soft = vnoise(p * .37 + 3.) * .5 + vnoise(p * 1.13 + 17.) * .3 + vnoise(p * 3.1) * .2;
    if (k < 2) {
        float shut = k == 1 ? 1. : smoothstep(-38.0, -37.4, p.x) * step(p.x, -30.), jn = id.y + (sf.y > 0. ? .0 : 1.), ho = hash12(vec2(jn, floor(lp.y * .27 + hash11(jn) * 7.))), g0 = mix(.0021 + .0009 * ho, .0014 + .0008 * ho, shut);
        A = vec3(.0760, .0572, .0462) * mix(1., .95 + .10 * h1, seen) * mix(vec3(1.), mix(vec3(.99, 1., 1.012), vec3(1.012, 1., .985), h2), seen) * (.86 + .28 * soft);
        A = mix(A, A * vec3(.86, .88, .92), smoothstep(.57, .72, vnoise(p * .21 + 41.) * .7 + vnoise(p * 1.9 + 5.) * .3) * .7);                                   // greyer, dirtier stretches where people walk and tables stand
        if (p.x < -36.) A *= mix(vec3(1.), vec3(.88, .90, .93), smoothstep(172.2, 173.6, p.y + 1.6 * (vnoise(p * .8 + 13.) - .5)));      // from the planters to Pupin's wall they were nearly black (drone1 186, feb21 586); by 27 April 2026 they are as pale as the rest
        float fine = clamp(1.5 - px * 260., 0., 1.); A *= 1. + fine * (.24 * (vnoise(p * 390.) - .5) + .16 * (vnoise(p * 170. + 9.) - .5)) + clamp(1.5 - px * 60., 0., 1.) * .10 * (vnoise(p * 47. + 3.) - .5) + .05 * (vnoise(vec2(lp.x * 21. + h1 * 30., lp.y * 1.3)) - .5) * seen;
        A *= 1. - .34 * spots(p, .47, .005, .013, .34, px) - .30 * spots(p + 7.7, 1.7, .012, .034, .30, px); A = mix(A, vec3(.17, .16, .145), .75 * spots(p + 3.1, .31, .0014, .0042, .50, px));      // gum trodden black, crumbs of gum and paint still pale
        // Dark grey growth that sits in the middle of the boards and leaves their edges bare: blots from a hand to an arm long, grainy at the rim, each board its own; thick where nobody walks, thin on the ways (photographs of 1 November 2026)
        bool grey = greyBoards(p, k, id.y - 700.); float clean = k == 0 && p.x > -60. - 2. * h1 && p.x < -49.9 && p.y < 131.9 + 1.7 * h2 * h2 && p.y < 150. ? 1. : 0., row = id.y * 3.71;
        float much = smoothstep(.30, .72, vnoise(p * .23 + 61.) * .65 + vnoise(p * .71 + 29.) * .35);
        vec2 q = mat2(.80, .60, -.60, .80) * p; float n1 = clamp(1.6 - px * 40., 0., 1.), n2 = clamp(1.5 - px * 150., 0., 1.), bl = vnoise(vec2(lp.y * 2.7 + h1 * 40., row)) * .38 + vnoise(vec2(lp.y * 8.3, row + lp.x * 7.)) * .28 + mix(.5, vnoise(q * 23.), n1) * .15 + mix(.5, vnoise(q * 67. + 3.), n1) * .11 + mix(.5, vnoise(q * 210. + 7.), n2) * .08;
        float lim = mix(.68, .45, much), bs = .045 + .5 * px, blot = smoothstep(lim - bs, lim + bs, bl) * smoothstep(.003, .026, d.x + .014 * (vnoise(q * 45.) - .5)) * (1. - clean);
        A = mix(A, A * vec3(1.30, 1.12, 1.05), clean * .8); if (grey) { A = vec3(.104, .117, .121) * (.93 + .10 * h1) * (.95 + .10 * vnoise(p * 7.)); blot = 0.; } else A = mix(A, vec3(.040, .039, .040), (1. - clean) * (.55 - .45 * sat(WET * 1.2)) * smoothstep(lim - .15, lim, bl) * smoothstep(.004, .022, d.x) * mix(.5, smoothstep(.35, .65, vnoise(q * 160. + 5.)), n2));      // a grey bloom round the blots, in grains
        // soaked, the boards glow orange brown, the bloom vanishes and the growth turns to a brown stain that lets the board through (6 November 2026, in the rain)
        float soaked = grey ? 0. : sat(WET * 1.2); A *= mix(vec3(1.), vec3(1.55, 1.17, .92), soaked);
        A = mix(A, mix(vec3(.0225, .0225, .0238), vec3(.030, .0205, .0145), soaked) * (.85 + .3 * h2), blot * mix(.80, .62, soaked));
        float old = smoothstep(.60, .80, vnoise(p * .16 + 9.) * .75 + .25 * vnoise(p * .9)) + .25, run = smoothstep(.80 - .16 * old, .92, vnoise(vec2(lp.y * 2.7 + jn * 3.3, jn * 7.7))) * step(shut, .9), rag = run * (.003 + .017 * vnoise(vec2(lp.y * 13., jn)) * (.4 + .6 * vnoise(p * 71.)));      // broken edges
        float e = (grey ? 0. : 1.) * clamp((rag - d.x) / px + .5, 0., 1.) * min(1., 2. * rag / px); A = mix(A, vec3(.019, .0175, .017) * (.7 + .6 * vnoise(p * 230.)), e * .85);
        vec2 cv = clamp((vec2(g0, .0011) - d) / fl + .5, 0., 1.) * min(vec2(2. * g0, .0022) / fl, 1.); j = max(cv.x, cv.y * .85);
        g = vec2(sign(sf.y), sign(sf.x)) * smoothstep(.006, .0005, d) * step(fl, vec2(.005)) + (vec2(h1, h2) - .5) * vec2(.022, .006) * seen; g.y *= .5; A *= 1. - .12 * smoothstep(.014, .002, d.x) * seen;      /* thin soft lines: a period of the film is dark over 4 mm, 3 to 5 % of contrast at 5 to 9 m (kid 924, 944, 950, tour 522) */ rough = .93;
    } else {
        float w = sb.y * 2., at = (1. - sf.y * (ew ? -1. : 1.)) * .5, u = (ew ? 1. - at : at) * w, near = clamp(1.6 - fl.x * 150., 0., 1.), ph = 6.28318 * u / .0191, rib = .5 + .5 * cos(ph), str = vnoise(vec2(u * 26., lp.y * .55)) * .6 + vnoise(vec2(u * 61. + 9., lp.y * 1.7)) * .4, bl = vnoise(vec2(u * 7. + 40., lp.y * .8 + h1 * 9.));
        A = vec3(.062, .071, .081) * (.90 + .20 * h1) * (.72 + .56 * str) * mix(1., .72 + .46 * rib, near); A = mix(A, A * vec3(.46, .47, .50), smoothstep(.60, .80, bl * .7 + .3 * vnoise(p * 9.)) * .8); A = mix(A, vec3(.150, .158, .166), .42 * smoothstep(.58, .80, str) * mix(.6, rib, near));      // scuffed pale on the ribs, black dirt in between
        float half_ = abs(mod(u, w * .5 > .4 ? w / 3. : w * .5) - .0), seam = clamp((.0018 - min(half_, abs((w * .5 > .4 ? w / 3. : w * .5) - half_))) / fl.x + .5, 0., 1.) * min(1., .0036 / fl.x); A *= 1. - .30 * spots(p, .16, .003, .007, .25, px);
        vec2 cv = clamp((vec2(.0040, .0022) - d) / fl + .5, 0., 1.) * min(vec2(.0080, .0044) / fl, 1.); j = max(max(cv.x, cv.y), seam * .6); g.x = -sin(ph) * .42 * near; ao *= mix(.94, .80 + .20 * rib, near); rough = .72;
    }
    alb = mix(A, vec3(.004, .0037, .0034), j * .97); N = normalize(gN + vec3((ew ? g.yx : g) * .5, 0.)); ao *= 1. - .45 * j; rough = mix(rough, .97, j);
}
// Revson Plaza. The benches and copings there are of a coarse buff granite: crystals of black mica up to 12 mm long, pale and rosy feldspar between them, the upright faces darker for the dirt between the grains (sept 768)
float flecks(vec2 q, float c, vec2 len, float share, float px) {      // dark crystals lying every way, at most one in each field of c metres
    vec2 g = q / c, i = floor(g); float k = 0.;
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 o = i + vec2(x, y), h = hash22(o), e = hash22(o + 37.7); if (e.x > share) continue;
        vec2 d = (o + .1 + .8 * h - g) * c; float a = 6.2831853 * e.y, l = mix(len.x, len.y, e.x / share) * .5, w = l * mix(.36, .75, fract(h.x * 7.7 + e.y * 3.1)); d = vec2(d.x * cos(a) + d.y * sin(a), d.y * cos(a) - d.x * sin(a)); float s = (length(d / vec2(l, w)) - 1.) * w; k = max(k, clamp(.5 - s / px, 0., 1.) * min(1., 2. * w / px)); }
    return k;
}
void buffGranite(vec3 P, vec3 n, float px, inout vec3 alb, inout float rough) {
    vec3 a = abs(n); bool top = a.z > .7; vec2 q = top ? P.xy : vec2(a.x > a.y ? P.y + 3.1 : P.x, P.z); float near = clamp(1.6 - px * 260., 0., 1.), cl = vnoise(q * 2.1) * .5 + vnoise(q * 6.7 + 3.) * .5; vec2 qw = q + (vec2(vnoise(q * 190.), vnoise(q * 190. + 31.)) - .5) * .0062;
    float d = max(flecks(qw, .0165, vec2(.0070, .0190), .86, px), .94 * flecks(qw * vec2(1., .94) + 5.3, .0100, vec2(.0040, .0095), .70, px)), g = mix(.5, vnoise(q * 173.), near), g2 = mix(.5, vnoise(q * 97. + 7.), clamp(1.6 - px * 130., 0., 1.));
    vec3 field = alb * vec3(1.22, 1.11, 1.09) * mix(vec3(.86, .80, .74), vec3(1.14, 1.16, 1.18), smoothstep(.25, .75, g2)) * (.88 + .24 * g); alb = mix(field, vec3(.020, .014, .013) * (.7 + .6 * g), d * (top ? .90 : .92)); alb *= (top ? 1. : .84) * (.88 + .24 * cl); rough = mix(rough, .62, d * near * .4);
}
// The steps before International Affairs (b_sipa.cpp: eight risers of 15 cm, 28 cm deep, on three sides). Thirty winters have taken the mortar out behind the slabs: it lies there as a pale broken crust with a dark crack along it,
// runs white over the risers, and salt has crept over the brown bricks at the foot from their joints inwards; the slabs smooth, grey and clouded, single edges knocked off (sept 866 to 884)
float sipaIn(vec2 p) { return min(p.y - 17.1, min(p.x - 181.5, 197.6 - p.x)); }      // how far behind the lowest riser
void sipaSteps(vec3 P, vec3 n, float px, inout vec3 alb, inout vec3 N, inout float rough, inout float ao) {
    float s = sipaIn(P.xy), u = s > P.y - 17.1001 ? P.x : P.y + 31.7; if (s < -.05 || s > 6. || P.z < 48.36 || P.z > 49.63) return; bool top = n.z > .7; float fine = clamp(1.5 - px * 90., 0., 1.);
    float c1 = vnoise(vec2(u * .9, s * 2.3)) * .5 + vnoise(vec2(u * 3.1, s * 5.) + 9.) * .3 + vnoise(P.xy * 13. + P.z * 9.) * .2, g = mix(.5, vnoise(vec2(u, s + P.z) * 71.), fine), g2 = mix(.5, vnoise(vec2(u, s + P.z) * 23. + 5.), clamp(1.5 - px * 30., 0., 1.));
    alb = mix(alb, vec3(.285, .292, .296), .85) * mix(.76, 1.12, smoothstep(.28, .70, c1)) * (.95 + .10 * g);
    float k = floor((s + .001) / .28), kz = floor((P.z - 48.401) / .15); vec3 lime = vec3(.56, .555, .535) * (.82 + .30 * g);
    if (top) { if (k > 6.5) return; float nose = s - k * .28, back = .28 - nose, n1 = vnoise(vec2(u * 1.3, k * 7.3 + 2.)), n2 = vnoise(vec2(u * 6.1, k * 3.7)), n3 = vnoise(P.xy * 31.), w = .012 + .125 * smoothstep(.30, .68, n1 * .60 + n2 * .40), e = back + .026 * (n3 - .5) + .012 * (g2 - .5);
        float cr = smoothstep(w + px, w - .010 - px, e), rim = smoothstep(.008 + px, 0., abs(e - w)) * step(.024, w); alb = mix(alb, lime, cr * .85); alb *= 1. - .60 * rim * fine; ao *= 1. - .25 * rim * fine; rough = mix(rough, .95, cr); N = normalize(N + vec3(vnoise(P.xy * 47.) - .5, vnoise(P.xy * 47. + 9.) - .5, 0.) * (.8 * cr * fine));
        float cl = abs(back - .030 - .030 * vnoise(vec2(u * 3.3, k * 5.)) - .012 * n3), cw = .0045 + .009 * smoothstep(.45, .8, n2); alb *= 1. - .75 * smoothstep(.25, .45, n1 + .3 * (n2 - .5)) * clamp((cw - cl) / px + .5, 0., 1.) * min(1., 2. * cw / px); alb *= 1. - .55 * smoothstep(.012 + px, .002, back + .008 * (n3 - .5));      // the crack that runs along it, the open joint
        float chip = smoothstep(.72, .79, vnoise(vec2(u * 9., k * 5.1))) * smoothstep(.034, .010, nose + .022 * (g2 - .5)); alb *= mix(1., .55 + .3 * g, chip); alb *= 1. + .08 * smoothstep(.05, .015, nose) * (1. - chip); }
    else { float h = P.z - 48.4 - kz * .15, white = smoothstep(.42, .68, vnoise(vec2(u * 3.1, kz * 5.3)) * .6 + vnoise(vec2(u * 13., P.z * 5.)) * .4); alb = mix(alb, lime, .42 * white * smoothstep(.12, .0, h + .03 * (g2 - .5))); alb *= 1. - .45 * smoothstep(.02, .0, h) * (1. - white); }
}
// the bricks at their foot: salt over the joints and the edges of the bricks, single ones white all over, crumbs and black dirt against the lowest riser. e: the sheet's joints blurred to 3 cm, less their mean
void sipaFoot(vec2 p, float e, vec2 pr, float px, inout vec3 alb, inout float rough) {
    float s = -sipaIn(p); if (s < -.02 || s > 3.8) return; float n1 = vnoise(p * .9 + 4.), n2 = vnoise(p * 2.7), n3 = vnoise(p * 17.), n4 = vnoise(p * 61.), k = smoothstep(.30, .54, n1 * .60 + n2 * .40 + .20 * smoothstep(1.2, .1, s) - .50 * smoothstep(.9, 2.8, s));
    vec3 lime = vec3(.36, .358, .350) * (.80 + .36 * n4); float edge = smoothstep(-.03, -.20, e + .14 * (n3 - .5) - .05 * k), whole = smoothstep(.86, .95, pr.x + .25 * (n3 - .5)) * smoothstep(2.4, .5, s); alb = mix(alb, lime, k * clamp((.45 + .55 * smoothstep(.35, .65, n2)) * .80 * edge + .50 * whole + .04, 0., .92)); rough = mix(rough, .95, .5 * k);
    float d = smoothstep(.085, .03, s + .05 * (n3 - .5) + .02 * (n4 - .5)); alb = mix(alb, mix(vec3(.060, .050, .038), vec3(.24, .215, .18), smoothstep(.55, .75, n4)), .85 * d);
}
// Lime that rain has washed out of the bed under Revson Plaza, beside its stone bands: a grey smear over the bricks in the middle, white joints round it (film of 25 September, 730, 750, 764)
void deckLime(vec2 p, float e, vec2 pr, inout vec3 alb, inout float rough) {
    const vec4 AT[6] = vec4[6](vec4(127.15, -67.35, 1.10, 1.00), vec4(127.95, -65.60, .45, 1.90), vec4(141.10, -63.40, 1.05, .75), vec4(140.70, -65.30, 1.15, .70), vec4(142.75, -60.55, 1.45, .42), vec4(143.45, -62.25, .95, .60)); const float HOW[6] = float[6](1., .45, .95, .55, 1., .85);
    float f = -9., h = 0.; for (int i = 0; i < 6; i++) { float q = 1. - length((p - AT[i].xy) / AT[i].zw); if (q > f) f = q, h = HOW[i]; } if (f < -.9) return;
    float n1 = vnoise(p * vec2(3.6, 1.5) + 7.), n2 = vnoise(p * vec2(9.5, 4.2)), n3 = vnoise(p * 19.), n4 = vnoise(p * 57.), g = f + 1.25 * (n1 - .5) + .75 * (n2 - .5) + .30 * (n3 - .5);
    float core = smoothstep(.22, .55, g) * h, ring = smoothstep(-.45, .10, g), line = ring * smoothstep(.02, -.16, e + .10 * (n3 - .5)), one = ring * .55 * smoothstep(.80, .92, pr.x);
    float each = fract(pr.x * 7.31), bare = mix(.30, 1., smoothstep(.12, .55, each + .5 * (n2 - .5)));      // some bricks have been walked clean, others keep the whole of it
    float k = clamp(max(core * (.62 + .26 * n4) * (.6 + .6 * n3) * bare, max(line * .55, one * n2 * .8)), 0., .80); alb = mix(alb, vec3(.128, .106, .098) * (.84 + .32 * n4), k); rough = mix(rough, .95, k);
}
// The cast concrete of International Affairs up to its first windows (25 September, 864 to 884): paler green than warm, clouded, black where water leaves the lip under the windows and creeps down the deep beam, grey tongues below; the storeys above stay clean
void sipaCast(vec3 p, vec3 gN, inout vec3 alb, inout float rough) {
    if (abs(gN.z) > .6) return; float low = smoothstep(61., 55.5, p.z), u = abs(gN.x) > abs(gN.y) ? p.y : p.x; float n1 = vnoise(vec2(u * .42 + 3., p.z * .55)), n2 = vnoise(vec2(u * 1.7, p.z * 1.1 + 5.)), n3 = vnoise(vec2(u * 6.3, p.z * 3.7)), n4 = vnoise(vec2(u * 31., p.z * 23.)), run = vnoise(vec2(u * 4.1 + 9., p.z * .33)), thin = vnoise(vec2(u * 17., p.z * .8));
    alb *= mix(vec3(1.), vec3(.86, .925, .925), low) * (1. + low * (.34 * (n1 - .5) + .26 * (n2 - .5) + .14 * (n3 - .5))); alb = mix(alb, alb * vec3(.86, 1.02, .92), low * smoothstep(.52, .78, n2 * .6 + run * .4) * .7);
    float d = 54.72 - p.z, reach = .07 + .55 * run * run + .22 * (n2 - .3), wide = smoothstep(.26, .52, n1 * .55 + run * .45); float lip = d > -.35 ? smoothstep(reach, reach * .25, d) * smoothstep(-.35, -.02, d) * mix(.35, 1., wide) : 0.; lip *= .72 + .5 * (n3 - .5) + .5 * (n4 - .5);
    float tongue = d > 0. ? smoothstep(.55, .80, run * .7 + thin * .3) * smoothstep(1.9, .1, d) * .34 : 0.; float foot = smoothstep(.16, .0, abs(p.z - 52.69)) * (.30 + .5 * n3) * step(52.6, p.z);
    float k = clamp(max(lip * .86, max(tongue, foot * .5)), 0., .9); alb = mix(alb, vec3(.052, .055, .046), k); rough = mix(rough, .93, k);
}
