// The stones under Alma Mater (src/area_statues.cpp): a block of coarse salt-and-pepper granite in three pieces on a wide base, and a slab of dark red breccia
// in a net of white and mint-green veins. Everything is drawn at true scale from the 4K film (seconds 240 and 254).
// L: metres in the model (x east, y uptown, z up from the foot of the base), n: the face, px: size of a pixel in metres, code: 0 stone, 1 stone of the far model,
// 2 vein, 3 green vein, 4 letters cut in the slab; v: metres along and across a vein, hw its half width.
const vec3 PED = vec3(.4515, 1.2749, 1.5896);              // top of the base, of the block and of the slab
vec3 cellsAt(vec2 p, float seed) {                          // Voronoi cells: distance to the nearest border, and two numbers for the cell
    vec2 i = floor(p), f = p - i, mr = vec2(0.), mi = vec2(0.); float md = 9.; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 o = vec2(x, y), r = o + hash22(i + o + seed) - f; float d = dot(r, r); if (d < md) { md = d; mr = r; mi = o; } }
    md = 9.; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 o = mi + vec2(x, y), r = o + hash22(i + o + seed) - f, d = r - mr; if (dot(d, d) > 1e-5) md = min(md, dot(.5 * (mr + r), normalize(d))); }
    return vec3(md, hash22(i + mi + seed + 91.));
}
float mica(vec2 q, float c, vec2 len, float share, float px) {      // dark crystals lying every way: at most one in each field of c metres
    q += (vec2(vnoise(q * 620.), vnoise(q * 620. + 47.)) - .5) * .0026; vec2 g = q / c, i = floor(g); float k = 0.;
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 o = i + vec2(x, y), h = hash22(o), e = hash22(o + 37.7); if (e.x > share) continue;
        vec2 d = (o + .1 + .8 * h - g) * c; float a = 6.2831853 * e.y, l = mix(len.x, len.y, pow(e.x / share, 2.2)) * .5, w = l * mix(.30, .62, fract(h.x * 7.7 + e.y * 3.1)); d = vec2(d.x * cos(a) + d.y * sin(a), d.y * cos(a) - d.x * sin(a)); float s = (length(d / vec2(l, w)) - 1.) * w; k = max(k, clamp(.5 - s / px, 0., 1.) * min(1., 2. * w / px)); }
    return k;
}
float arris(float d, float r) { return clamp(1. - d / r, 0., 1.); }
void almaGranite(vec3 L, vec2 q, vec3 n, float px, bool base, out vec3 alb, inout vec3 N, inout float rough, inout float ao) {
    float near = clamp(1.7 - px * 300., 0., 1.), mid = clamp(1.7 - px * 70., 0., 1.), hz = base ? L.z : L.z - PED.x, H = base ? PED.x : PED.y - PED.x, ax = abs(L.x), side = base ? 0. : step(.668, ax), top = step(.7, n.z);
    vec2 s = q + side * sign(L.x) * vec2(3.7, 1.3) + (base ? vec2(11., 5.) : vec2(0.)); float n1 = vnoise(s * 2.3), n2 = vnoise(s * 7.1 + 3.), n3 = mix(.5, vnoise(s * 26. + 9.), mid), n4 = mix(.5, vnoise(s * 83.), mid), n5 = mix(.5, vnoise(s * 210. + 5.), near);
    vec3 g = cellsAt(s / .0062, 3.), ground = g.y < .34 ? vec3(.50, .475, .455) : g.y < .66 ? vec3(.37, .325, .325) : g.y < .80 ? vec3(.42, .345, .325) : vec3(.27, .265, .285); ground = mix(vec3(.395, .362, .360), ground, near * .75); ground *= .84 + .32 * mix(.5, n4 * .55 + n5 * .45, mid); ground *= mix(1., .80 + .28 * smoothstep(.02, .14, g.x), near);
    float dark = max(mica(s, .0098, vec2(.0034, .0112), .72, px), max(mica(s + 5.3, .0062, vec2(.0018, .0048), .55, px) * .85, mica(s * vec2(1., .93) + 9.1, .029, vec2(.007, .015), .42, px))); vec3 bio = mix(vec3(.030, .027, .029), vec3(.105, .072, .056), smoothstep(.45, .85, n4 * .5 + hash12(floor(s / .011)) * .5));
    dark *= mix(.75, 1., smoothstep(.25, .6, n3)); if (base) dark *= top > .5 ? .8 : .62; alb = mix(ground, bio, dark * .74); alb *= base ? vec3(.97, .955, .915) : mix(vec3(.945, .975, .965), L.x < 0. ? vec3(.875, .895, .895) : vec3(.945, .965, .95), side);
    alb *= 1. + .26 * (n1 - .5) + .20 * (n2 - .5) + .10 * (n3 - .5); float run = vnoise(vec2(s.x * 23., s.y * 1.5)) * .55 + vnoise(vec2(s.x * 61., s.y * 3.1) + 7.) * .45, e = 9.;
    if (top < .5) {
        float t = hz / H, up = H - hz;
        if (!base) {
            float tide = t - .36 - .16 * (n1 - .5) - .09 * (n2 - .5) - .05 * (n3 - .5); alb *= mix(vec3(.91, .90, .875), vec3(1.), smoothstep(-.015, .02, tide)); alb *= 1. + .13 * exp(-tide * tide * 900.) * smoothstep(.35, .7, n2);      // rain dries from the top: a browner foot with a pale rim
            alb *= 1. - .22 * smoothstep(.46, .80, run + .22 * exp(-up * 9.)) * exp(-up * 9.) * (.4 + n1); alb *= mix(vec3(1.), vec3(.74, .70, .66), exp(-up * 46.) * (.35 + .8 * n2)); alb = mix(alb, vec3(.50, .54, .49), .50 * smoothstep(.0085, .0035, up + .004 * (n3 - .5)) * smoothstep(.25, .55, n2));
            if (n.y < -.5) {                                // the two joints weep green from the bronze above; what the letters shed
                float d = abs(abs(L.x) - .668), w = L.x < 0. ? 1. : .55, j = (.0040 + .0026 * vnoise(vec2(L.z * 19., L.x)) + .0010 * n4) * w, soft = mix(.009, .024, vnoise(vec2(L.z * 6.5, L.x * 3.))) , k = L.x < 0. ? .78 + .4 * vnoise(vec2(L.z * 9., 3.)) : .18 + .30 * vnoise(vec2(L.z * 7., 8.));
                alb = mix(alb, alb * vec3(.80, 1.04, .90), sat(k * 1.1) * exp(-pow(d / soft, 1.4)) * .8); alb = mix(alb, mix(vec3(.17, .175, .14), vec3(.33, .52, .43), sat(k)) * (.80 + .4 * n4), clamp((j - d) / px + .5, 0., 1.) * min(1., 2. * j / px)); ao *= 1. - .15 * smoothstep(.006, .0, d);
                float lx = L.x < 0. ? abs(L.x + .353) - .273 : abs(L.x - .331) - .297, below = .823 - L.z; alb *= mix(vec3(1.), vec3(.80, .70, .60), .55 * smoothstep(.03, -.01, lx) * smoothstep(-.10, .004, below) * exp(-max(below, 0.) * 15.) * smoothstep(.30, .72, run));
            } else if (abs(n.x) > .5) { float d = min(abs(L.y + .27), abs(L.y - .43)); alb = mix(alb, vec3(.15, .16, .135), .8 * clamp((.003 - d) / px + .5, 0., 1.) * min(1., .006 / px)); alb *= 1. - .2 * exp(-d * 60.); }
            alb *= mix(vec3(1.), vec3(.50, .47, .42), exp(-hz * 60.) * (.5 + .7 * n2)); alb = mix(alb, vec3(.060, .062, .050), .85 * smoothstep(.0065 + px * .5, .001, hz + .004 * (n3 - .5))); if (n.y < -.5) alb = mix(alb, vec3(.27, .39, .32), .55 * exp(-hz * 55.) * smoothstep(.30, -.62, L.x) * smoothstep(.38, .62, n2));
        } else { alb *= mix(vec3(.74, .72, .67), vec3(1.), smoothstep(.0, .75, t + .35 * (n2 - .5) + .2 * (n1 - .5))); alb *= 1. - .20 * smoothstep(.54, .80, run) * smoothstep(.0, .22, t) * (.4 + n1); alb *= mix(vec3(1.), vec3(1.08, .97, .93), exp(-up * 16.)); }
        float ex = abs(n.y) > .5 ? (base ? 1.3479 : .9807) - ax : min(abs(L.y + (base ? 1.2948 : .9304)), abs(L.y - (base ? 1.2948 : 1.0903))); vec2 to = vec2(abs(n.y) > .5 ? ex : 9., up); float wear = .0045 + .0075 * vnoise(vec2(q.y * 21. + q.x * 17., 4.)) + .012 * smoothstep(.70, .92, vnoise(vec2(q.y * 9. + q.x * 8., 12.)));
        float ax1 = arris(ex, wear), az = arris(up, wear); vec3 out1 = abs(n.y) > .5 ? vec3(sign(L.x), 0., 0.) : vec3(0., sign(L.y - .07), 0.); N = normalize(N + (vYaw.x * out1 + vYaw.y * vec3(-out1.y, out1.x, 0.)) * ax1 * ax1 * .9 + vec3(0., 0., 1.) * az * az * .9); e = min(ex, up);
    } else {                                                // the top of the base: dirty grey-pink, dark puddle stains, moss and grit where the block stands on it
        float d = max(ax - .9807, max(-.9304 - L.y, L.y - 1.0903)); vec2 p = L.xy; alb = mix(alb, base ? vec3(.270, .247, .232) : vec3(.335, .285, .270), base ? .62 : .3); alb *= mix(vec3(.80, .765, .73), vec3(1.05, 1.03, 1.00), smoothstep(.34, .66, n1 * .22 + n2 * .28 + n3 * .30 + n4 * .20));
        if (base) { alb *= 1. - .30 * smoothstep(.58, .74, vnoise(p * vec2(5.3, 8.1) + 3.) * .7 + n3 * .3); alb *= 1. - .45 * spots(p, .19, .006, .026, .40, px) - .30 * spots(p + 3.3, .07, .002, .007, .35, px); alb *= mix(vec3(1.), vec3(.46, .45, .40), exp(-max(d, 0.) * 42.) * (.45 + .8 * n2)); alb = mix(alb, vec3(.060, .066, .046), .8 * smoothstep(.012, .002, d + .012 * (n3 - .5)) * step(0., d)); }
        else alb *= vec3(.95, 1.0, .95);
        e = base ? min(1.3479 - ax, 1.2948 - abs(L.y)) : min(.9807 - ax, min(L.y + .9304, 1.0903 - L.y)); vec2 o = base ? vec2(1.3479 - ax < 1.2948 - abs(L.y) ? sign(L.x) : 0., 1.3479 - ax < 1.2948 - abs(L.y) ? 0. : sign(L.y)) : vec2(0.); float a = arris(e, .012); N = normalize(N + vec3(o.x * vYaw.x - o.y * vYaw.y, o.x * vYaw.y + o.y * vYaw.x, 0.) * a * a * .7);
    }
    alb *= 1. + .16 * smoothstep(.012, .002, e) * (n3 + .2) - .55 * smoothstep(.66, .84, vnoise(q * 31. + 40.) * .7 + n4 * .3) * smoothstep(.016, .004, e);
    // tooled skin: grains stand proud of the softer mica, long shallow waves of the point chisel
    float hgt = .0011 * n5 + .0016 * n4 + .0020 * n3 - .0013 * dark; vec2 gh = vec2(dFdx(hgt), dFdy(hgt)); vec3 dx = dFdx(vP), dy = dFdy(vP), r1 = cross(dy, N), r2 = cross(N, dx); float det = dot(dx, r1); N = normalize(abs(det) * N - sign(det) * (gh.x * r1 + gh.y * r2) * mid);
    rough = .86 - .20 * dark * near + .08 * (n4 - .5); ao *= 1. - .10 * (1. - n3) * mid;
}
void almaBreccia(vec3 L, vec2 q, vec3 n, float px, int code, vec2 v, float hw, out vec3 alb, inout vec3 N, inout float rough, inout float ao) {
    float near = clamp(1.7 - px * 330., 0., 1.), mid = clamp(1.7 - px * 80., 0., 1.), h = L.z - PED.y, H = PED.z - PED.y; bool front = n.y < -.5;
    float a1 = vnoise(q * 9.), n2 = vnoise(q * 23. + 7.), n3 = mix(.5, vnoise(q * 64. + 3.), mid), n4 = mix(.5, vnoise(q * 170.), mid), n5 = mix(.5, vnoise(q * 410. + 9.), near);
    vec2 w = q + .050 * (vec2(a1, vnoise(q * 9. + 31.)) - .5) + .016 * (vec2(n2, vnoise(q * 23. + 57.)) - .5) + .004 * (vec2(n3, n4) - .5); mat2 R = mat2(.866, .5, -.5, .866); vec2 p = R * w * vec2(1., 1.); vec3 c1 = cellsAt(p * vec2(6.2, 9.5), 11.), c2 = cellsAt(R * p * vec2(17., 25.), 5.);
    // the lumps: maroon, brown, green-black, each sharply bounded and finely mottled
    vec3 a = c1.y < .42 ? vec3(.066, .034, .038) : c1.y < .74 ? vec3(.034, .034, .028) : c1.y < .90 ? vec3(.056, .040, .034) : vec3(.074, .058, .064); a = mix(a, vec3(.052, .037, .038), .45); a = mix(a, c2.y < .5 ? vec3(.030, .027, .026) : vec3(.070, .046, .048), .40 * step(.45, c2.z)); a *= .52 + .50 * n3 + .46 * n4; a = mix(a, vec3(.165, .145, .150), .75 * smoothstep(.56, .78, n4 * .45 + n5 * .55) * smoothstep(.22, .60, n2));
    float crush = smoothstep(.60, .74, vnoise(q * 3.1 + 21.) * .65 + a1 * .35); if (front) { vec3 z = vec3(length((q - vec2(-.812, .238)) / vec2(.12, .040)), length((q - vec2(.455, .272)) / vec2(.13, .036)), length((q - vec2(.868, .200)) / vec2(.048, .110))); crush = smoothstep(1.35, .55, min(z.x, min(z.y, z.z)) + 1.2 * (n2 - .5) + .5 * (n3 - .5)); }
    a = mix(a, mix(vec3(.105, .086, .100), vec3(.31, .295, .310), smoothstep(.38, .70, n4 * .45 + n5 * .55)), .62 * crush);      // crushed to grey-lilac meal
    float pink = 9.; if (front) { vec2 t = w - vec2(.012, .0); pink = min(min(length((t - vec2(-.657, .085)) / vec2(.034, .041)), length((t - vec2(-.700, .111)) / vec2(.026, .015))), min(length((t - vec2(-.119, .026)) / vec2(.032, .024)), length((t - vec2(.030, .024)) / vec2(.066, .026)))); float dull = min(length((t - vec2(.403, .224)) / vec2(.066, .018)), min(length((t - vec2(.308, .143)) / vec2(.030, .013)), length((t - vec2(-.558, .268)) / vec2(.034, .016)))); a = mix(a, vec3(.150, .058, .066) * (.75 + .5 * n4), .8 * smoothstep(1.08, .94, dull + .25 * (n4 - .5))); } else if (c1.y > .915) pink = 1.10 - c1.x * 4.;
    a = mix(a, mix(vec3(.265, .130, .142), vec3(.40, .29, .29), smoothstep(.55, .85, n3 * .5 + n5 * .5)) * (.78 + .44 * n4), .92 * smoothstep(1.06, .97, pink + .18 * (n4 - .5)));
    // hair veins along the edges of the lumps and inside them, coming and going
    float e1 = c1.x / 7.8, e2 = c2.x / 21., t1 = .0014 * smoothstep(.36, .75, n2) + .00035, t2 = .0010 * smoothstep(.36, .70, vnoise(q * 14. + 77.)); vec3 c3 = cellsAt(p.yx * vec2(39., 27.) + 3., 23.); float e3 = c3.x / 33., t3 = .00075 * smoothstep(.50, .74, vnoise(q * 11. + 19.)), f3 = clamp((t3 - e3) / px + .5, 0., 1.) * min(1., 2. * t3 / px); a = mix(a, vec3(.25, .245, .245), .55 * f3); float f1 = clamp((t1 - e1) / px + .5, 0., 1.) * min(1., 2. * t1 / px), f2 = clamp((t2 - e2) / px + .5, 0., 1.) * min(1., 2. * t2 / px); a = mix(a, vec3(.36, .37, .36), .66 * f1); a = mix(a, vec3(.29, .29, .285), .60 * f2);
    if (code == 2 || code == 3) {                           // a vein: ragged edges, dark islands and a second strand in the broad ones, thin ones fade out and set in again
        float s = v.x, m1 = vnoise(vec2(s * 23., 1.)), m2 = vnoise(vec2(s * 71., 5.)), m3 = vnoise(vec2(s * 190., v.y * 260.)), wd = hw * (.45 + .75 * m1 + .45 * m2), y = v.y + hw * .7 * (vnoise(vec2(s * 37., 9.)) - .5) + .0016 * (n4 - .5), broad = smoothstep(.0025, .0060, hw), k = clamp((wd - abs(y)) / px + .5, 0., 1.) * min(1., 2. * wd / px);
        float gap = smoothstep(.45, .62, vnoise(vec2(s * 17., 21.))) * broad, o = abs(y + wd * .25 * (m2 - .5)) / max(wd, 1e-4); k *= 1. - .85 * gap * smoothstep(.36, .20, o); k *= 1. - .85 * smoothstep(.48, .68, n4 * .4 + m3 * .35 + n5 * .25) * (.55 + .45 * broad); k *= mix(smoothstep(.18, .36, m1), 1., smoothstep(.0012, .0030, hw)); k = max(k, .55 * smoothstep(2., .9, abs(v.y) / max(hw, 1e-4)) * smoothstep(.46, .66, n4 * .5 + n5 * .5));
        vec3 vc = mix(vec3(.50, .51, .50), code == 3 ? vec3(.40, .53, .465) : vec3(.42, .46, .435), .35 + .65 * n2) * (.70 + .42 * n3 + .18 * n4); a = mix(a, vc, k * mix(.66, .95, smoothstep(.0008, .0040, hw))); rough += .08 * k;
    } else if (code == 1) a = mix(a, vec3(.34, .36, .35), .20);
    if (code == 4) a *= .82;
    float run = vnoise(vec2(q.x * 27., h * 2.)); if (n.z < .7) { a *= 1. - .32 * exp(-(H - h) * 30.) * (.4 + run); a = mix(a, vec3(.155, .165, .145), .42 * exp(-h * 38.) * smoothstep(.25, .7, n2) + .30 * smoothstep(.09, .0, .9076 - abs(L.x)) * smoothstep(.12, .0, h) * n2); } else a = mix(a, vec3(.10, .115, .10), .45);
    alb = a; rough = .44 + .22 * n3 + (code > 1 ? .06 : 0.); float e = n.z > .7 ? 9. : min(H - h, abs(n.y) > .5 ? .9076 - abs(L.x) : 9.); alb *= 1. + .25 * smoothstep(.005, .001, e);
}
void almaStone(vec3 L, vec3 n, float px, int code, vec2 v, float hw, inout vec3 alb, inout vec3 N, inout float rough, inout float ao) {
    vec3 a = abs(n); vec2 q = a.z > .7 ? L.xy : a.y > a.x ? vec2(n.y < 0. ? L.x : 5. - L.x, L.z) : vec2(n.x > 0. ? L.y + 9. : 14. - L.y, L.z);
    if (L.z > PED.y + .0004 || code > 1) almaBreccia(L, q - (a.z > .7 ? vec2(0.) : vec2(0., PED.y)), n, px, code, v, hw, alb, N, rough, ao); else almaGranite(L, q, n, px, L.z < PED.x + .0004 && (n.z > .7 || L.z < PED.x), alb, N, rough, ao);
}
