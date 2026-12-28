// The boarded plaza before Pupin and Schapiro. Films (kid 916 to 954, tour 498 to 522, 264 pixels to the metre at best): boards of 14 cm at 14.6 cm from middle to middle, 3.66 m long, their gaps
// 5 mm in the field and nearly shut on the slopes; one even khaki brown with a sandy skin, no grain, no screws in sight; pale crumbs and gum; along some joints the edge has broken away and was
// filled dark. At the foot of the slopes grey ribbed plates, 55 cm wide (85 at the ramp to College Walk), 3.05 m long, scuffed pale along the ribs and stained dark.
// k: 0 boards running uptown, 1 boards across, 2 plates across, 3 plates running uptown (world.cpp)
void deckAt(vec2 p, int k, out vec2 id, out vec2 f, out vec2 b) {
    bool ew = k == 1 || k == 2; float a = p.x > 100. ? p.x : k == 0 ? -36.81 - p.x : k == 1 ? p.y - (p.y < 150. ? 128.05 : p.y < 174. ? 171.45 : 175.70) : k == 2 ? (p.y < 150. ? p.y - 127.2 : p.y > 175. ? 177.4 - p.y : 173.4 - p.y) : p.x > -50. ? -36.26 - p.x : p.x > -60. ? p.x + 58.2 : p.x > -75. ? -67.15 - p.x : p.x > -90. ? p.x + 88.42 : p.x + 94.55, x = ew ? p.x : p.y;
    float w = k == 1 ? (p.y < 150. ? .15083 : p.y < 174. ? .15 : .14375) /* whole boards between the plates and the field: a sliver was left (owner's flag 43) */ : k < 2 ? .1457 : k == 2 && p.y < 150. ? .85 : .55, l = k < 2 ? 3.66 : 3.05, v = a / w, r = floor(v); x = x / l + (k < 2 ? floor(hash11(r * 3.1 + 1.7) * 9.) / 9. : .37); float n = floor(x), c = (v - r) * 2. - 1.;      // the ends meet on the joists, 41 cm apart
    id = vec2(n, r + 700. * float(k)); f = vec2((x - n) * 2. - 1., ew ? c : -c); b = vec2(l, w) * .5;
}
void deckSkin(vec2 p, int k, vec2 id, vec2 sf, vec2 sb, vec3 gN, inout vec3 alb, inout vec3 N, inout float rough, inout float ao) {
    bool ew = k == 1 || k == 2; vec2 fw = vec2(fwidth(p.x), fwidth(p.y)) + 1e-4, lp = ew ? p.yx : p, fl = ew ? fw.yx : fw, d = ((1. - abs(sf)) * sb).yx; float h1 = hash12(id + 5.), h2 = hash12(id * 1.7 + 31.), px = max(fw.x, fw.y), seen = clamp(1.4 - max(fl.x / sb.y * .5, fl.y / 1.5) * 2., 0., 1.), j; vec2 g = vec2(0.); vec3 A;
    float soft = vnoise(p * .37 + 3.) * .5 + vnoise(p * 1.13 + 17.) * .3 + vnoise(p * 3.1) * .2;
    if (k < 2) {
        float shut = k == 1 ? 1. : smoothstep(-38.0, -37.4, p.x) * step(p.x, -30.), jn = id.y + (sf.y > 0. ? .0 : 1.), ho = hash12(vec2(jn, floor(lp.y * .27 + hash11(jn) * 7.))), g0 = mix(.0011 + .0008 * ho, .0005 + .0006 * ho, shut);
        A = vec3(.0525, .0440, .0355) * mix(1., .95 + .10 * h1, seen) * mix(vec3(1.), mix(vec3(.99, 1., 1.012), vec3(1.012, 1., .985), h2), seen) * (.86 + .28 * soft);
        A = mix(A, A * vec3(.80, .82, .87), smoothstep(.57, .72, vnoise(p * .21 + 41.) * .7 + vnoise(p * 1.9 + 5.) * .3) * .7);                                   // greyer, dirtier stretches where people walk and tables stand
        if (p.x < -36.) A *= mix(vec3(1.), vec3(.47, .49, .60), smoothstep(172.2, 173.6, p.y + 1.6 * (vnoise(p * .8 + 13.) - .5)));      // from the planters to Pupin's wall they are nearly black (drone1 186, feb21 586)
        float fine = clamp(1.5 - px * 260., 0., 1.); A *= 1. + fine * (.24 * (vnoise(p * 390.) - .5) + .16 * (vnoise(p * 170. + 9.) - .5)) + clamp(1.5 - px * 60., 0., 1.) * .10 * (vnoise(p * 47. + 3.) - .5) + .05 * (vnoise(vec2(lp.x * 21. + h1 * 30., lp.y * 1.3)) - .5) * seen;
        A *= 1. - .34 * spots(p, .47, .005, .013, .34, px) - .30 * spots(p + 7.7, 1.7, .012, .034, .30, px); A = mix(A, vec3(.17, .16, .145), .75 * spots(p + 3.1, .31, .0014, .0042, .50, px));      // gum trodden black, crumbs of gum and paint still pale
        float old = smoothstep(.60, .80, vnoise(p * .16 + 9.) * .75 + .25 * vnoise(p * .9)) + .25, run = smoothstep(.80 - .16 * old, .92, vnoise(vec2(lp.y * 2.7 + jn * 3.3, jn * 7.7))) * step(shut, .9), rag = run * (.003 + .017 * vnoise(vec2(lp.y * 13., jn)) * (.4 + .6 * vnoise(p * 71.)));      // broken edges
        float e = clamp((rag - d.x) / px + .5, 0., 1.) * min(1., 2. * rag / px); A = mix(A, vec3(.019, .0175, .017) * (.7 + .6 * vnoise(p * 230.)), e * .85);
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
