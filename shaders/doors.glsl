// The skin of a door built by src/doorkit.h: paint or varnish over members that stand or lie (vE.w: 240 stands, 241 lies, 242 an arris). vL is the place on the door itself, its origin on the floor at the edge that opens,
// so the shader knows where hands reach (within a span of x = 0, at the height of a hand) and where shoes, mops and splashes do (the lowest hand's breadths).
vec3 doorAt(vec3 l) { return l + vec3(0., 0., vI.y); }      // the stretched door of the kit has its origin in its middle, the others on the floor
bool doorPart() { return vE.w > .9395 && vE.w < .9511; }
bool metalPart() { return vE.w > .908 && vE.w < .919; }      // src/metaldoor.cpp: 232 stands, 233 lies, 234 an edge
// p: place on the leaf, n: its normal there, both in the frame of the door. Leaves albedo, roughness, a tilt of the normal in that frame
struct Skin { vec2 q; float along, across, lie, arris, hand, foot, px; };
Skin skinOf(vec3 p, vec3 n) {
    Skin s; float c = floor(vE.w * 255. + .5); s.lie = c == 241. || c == 233. ? 1. : 0.; s.arris = c == 242. || c == 234. ? 1. : 0.; vec3 a = abs(n); s.q = a.z > .72 ? p.xy : a.x > a.y ? p.yz : p.xz; s.px = length(fwidth(vP)) * .6 + 1e-5;
    s.along = s.lie > 0. ? s.q.x : s.q.y; s.across = s.lie > 0. ? s.q.y : s.q.x; float hx = p.x / .15, hz = (p.z - 1.13) / .30; s.hand = exp(-hx * hx - hz * hz) * (.45 + .75 * vnoise(s.q * vec2(11., 7.) + 5.));
    float e = p.z + .16 * (vnoise(s.q * vec2(9., 4.) + 31.) - .5); s.foot = smoothstep(.36, .0, e) * smoothstep(.36, .0, e); return s;
}
vec3 skinTilt(vec3 n, vec2 t) { vec3 a = abs(n); return a.z > .72 ? vec3(t, 0.) : a.x > a.y ? vec3(0., t) : vec3(t.x, 0., t.y); }
vec3 doorTurn(vec3 v) { return vec3(v.x * vYaw.x - v.y * vYaw.y, v.x * vYaw.y + v.y * vYaw.x, v.z); }
// drops thrown up from the step and dried to small rings of dust, thickest just over the floor
float splashes(Skin s, float z) { float r = 0.; for (float k = 0.; k < 2.; k++) { float cell = k < .5 ? .011 : .026; vec2 c = floor(s.q / cell), h = hash22(c + 17.3 + k * 31.), g = hash22(c * 1.7 + 91.7); float R = cell * mix(.10, .30, h.y), d = length(s.q - (c + .5 + (g - .5) * .4) * cell); r = max(r, step(h.x, .62 * smoothstep(.34, .02, z)) * clamp((R - d) / max(s.px, .0004) + .5, 0., 1.) * min(1., R / s.px) * mix(.55, 1., smoothstep(R * .4, R, d))); } return r; }
void thinArris(Skin s, inout float rough, inout float ao) { float k = s.arris * sat(s.px * 900. - .3); rough = mix(rough, .70, k); ao *= 1. - .60 * k; }      // an edge narrower than a pixel would sparkle in single dots
void doorPaint(vec3 p, vec3 n, vec3 gN, vec3 tint, float dist, inout vec3 alb, inout float rough, inout vec3 N, inout float ao) {
    Skin s = skinOf(p, n); float lum = dot(tint, vec3(.3, .59, .11)), near = ramp(9., 3., dist), hol = 1. - vE.z;
    vec3 a = mix(tint, lum * vec3(1.03, 1., .955), .75 * ramp(.06, .015, lum)); a = max(a * mix(.68, 1., ramp(.02, .05, lum)), vec3(.0128, .0123, .0118)); float open = mix(.56, .56, ramp(.02, .05, lum)); a *= mix(1., 1.35, ramp(.02, .05, lum)); alb = a * (.95 + .10 * vnoise(s.q * 2.3 + 3.));      // black paint is never blue and never quite black
    // brushed on along the member: fine ridges the bristles left, faint sags across them, and under both the skin of an orange
    float f = sat(1.5 - s.px * 620.), g = sat(1.4 - s.px * 170.); vec2 b = vec2(s.across * 480., s.along * 5.), o = s.q * 210.; float r0 = vnoise(b), d1 = vnoise(b + vec2(.6, 0.)) - r0, w0 = vnoise(vec2(s.across * 95., s.along * 2.2) + 7.), d2 = vnoise(vec2(s.across * 95. + .6, s.along * 2.2) + 7.) - w0; vec2 t = vec2(d1 * .125 * f + d2 * .105 * g, 0.);
    if (s.lie > 0.) t = t.yx; t += (vec2(vnoise(o + vec2(.7, 0.)), vnoise(o + vec2(0., .7))) - vnoise(o)) * .024 * g; t += (vec2(vnoise(s.q * 7. + vec2(.5, 0.)), vnoise(s.q * 7. + vec2(0., .5))) - vnoise(s.q * 7.)) * .010;
    ao *= open; /* it stands in its reveal under a lintel and faces walls, not sky (feb21 1378: a fiftieth of the light on the stone beside it comes back) */ rough = .325 + .085 * (r0 - .5) * f + .070 * (w0 - .5) * g + .05 * (vnoise(s.q * vec2(5., 2.)) - .5) + .02 * s.lie; ao *= mix(1., .62, hol * hol);
    alb = mix(alb, vec3(.060, .055, .048), .40 * smoothstep(.12, .55, hol) * (.5 + .5 * vnoise(s.q * 40.)));      // dust in the quirks
    if (dist < 14.) {
        // hands: skin fat, duller and a little paler, smeared sideways; the paint is through to the grey coat where rings and keys have knocked
        float smear = vnoise(vec2(s.q.x * 30. + 4. * vnoise(s.q * 9.), s.q.y * 55.)); rough += near * s.hand * (.16 * smear - .02); alb += near * s.hand * smear * vec3(.0075, .0070, .0060);
        vec2 c = floor(s.q / .021), h = hash22(c + 71.3), k = hash22(c * 1.31 + 419.7); float low = smoothstep(.42, .05, p.z), many = .010 + .24 * s.hand * s.hand + .19 * low;
        if (k.x < many) { float R = mix(.0006, .0052, k.y * k.y * k.y), e = max(s.px, .0003); vec2 v = s.q - (c + mix(vec2(.25), vec2(.75), h)) * .021; v = vec2(v.x * (1. + 1.4 * h.x) + v.y * (h.y - .5), v.y); float d = length(v) + (vnoise(s.q * 330. + h * 9.) - .5) * 1.5 * R, chip = clamp((R - d) / e + .5, 0., 1.) * min(1., R / s.px); alb = mix(alb, h.y < .7 ? vec3(.054, .051, .047) : vec3(.046, .028, .020), chip * .75 * near); rough = mix(rough, .62, chip * near); }
        if (s.arris > 0.) { float w = vnoise(vec2(s.q.x + s.q.y, s.q.x - s.q.y) * vec2(31., 31.)) * .62 + vnoise(s.q * 190.) * .38, bare = smoothstep(.64 - .30 * s.hand - .22 * low, .80 - .24 * s.hand - .16 * low, w); alb = mix(alb, vec3(.092, .086, .078), bare * .66); rough = mix(rough, .42, bare); }
        c = floor(s.q / vec2(.09, .045)); h = hash22(c + 907.1); if (h.x < .10 + .30 * low + .25 * s.hand) { vec2 v = s.q - (c + .5) * vec2(.09, .045); float u = v.y - v.x * (h.y - .5) * .7 - .010 * (h.y - .5), w = .00022; alb += near * .035 * clamp((w + s.px * .5 - abs(u)) / s.px, 0., 1.) * min(1., 2. * w / s.px) * smoothstep(.042, .020, abs(v.x)); }      // scratches of keys, bags and trolleys
    }
    // the foot: grey dust from the mop and the walk, splashes, dull streaks; ledges keep what falls on them
    float dirt = s.foot * (.40 + .45 * vnoise(s.q * vec2(13., 14.))) * (.6 + .7 * vnoise(s.q * 6.)), sp = splashes(s, p.z) * step(p.z, .34) * sat(1.6 - s.px * 900.), run = smoothstep(.55, .85, vnoise(vec2(s.q.x * 47., s.q.y * 1.3 + 9.))) * step(abs(n.z), .5);
    alb = mix(alb, vec3(.112, .102, .088), sat(dirt * .42 + sp * .45 + run * .010 + sat(n.z * 1.6 - .5) * .35)); rough = clamp(rough + .34 * dirt + .22 * sp + .07 * run + .3 * sat(n.z), .2, .9);
    thinArris(s, rough, ao); N = normalize(gN + doorTurn(skinTilt(n, t)) * near);
}
void doorSteel(vec3 p, vec3 n, float dist, inout vec3 alb, inout float rough) {      // brushed plates and strips of stainless steel, dull from hands
    vec3 a = abs(n); vec2 q = a.x > a.y ? p.yz : p.xz; float px = length(fwidth(vP)) * .6 + 1e-5, b = vnoise(vec2(q.x * 26., q.y * 1900.)) * sat(1.4 - px * 1500.), s = vnoise(q * vec2(31., 47.)); alb = vec3(.335, .340, .342) * (.86 + .20 * b) * (.84 + .24 * s); rough = .43 + .10 * b + .12 * s;
}
void doorVarnish(vec3 p, vec3 n, float dist, inout vec3 alb, inout float rough, inout vec3 N, vec3 gN, inout float ao) {      // over the grain that the scan of the wood has drawn
    Skin s = skinOf(p, n); float near = ramp(10., 4., dist), hol = 1. - vE.z, low = smoothstep(.75, .0, p.z + .3 * (vnoise(s.q * vec2(7., 2.)) - .5)); N = normalize(mix(N, gN, .45));      // the pores lie under several coats
    vec2 pr = vec2(s.across * 60., s.along * 1.7); alb *= .86 + .28 * vnoise(pr) ; rough = mix(rough, .40 + .10 * (vnoise(s.q * vec2(6., 3.)) - .5), .72); ao *= mix(1., .55, hol * hol); alb *= mix(1., .42, smoothstep(.05, .60, hol));      // old varnish and wax gone dark in the hollows
    alb = mix(alb, alb * vec3(.50, .47, .46), .62 * low); rough += .20 * low * vnoise(s.q * vec2(33., 9.)); alb += low * (.35 + .5 * vnoise(s.q * 4.)) * vec3(.0060, .0052, .0044);      // at the foot rain has got under it: darker and dull, with an even bloom
    float sm = vnoise(vec2(s.q.x * 22., s.q.y * 40.)); alb *= mix(1., .66 + .25 * sm, sat(s.hand) * near); rough = mix(rough, .30 + .22 * sm, .7 * sat(s.hand) * near);
    if (s.arris > 0. && dist < 14.) { float w = vnoise(s.q * 27.) * .6 + vnoise(s.q * 170.) * .4, bare = smoothstep(.56 - .2 * s.hand, .74, w); alb = mix(alb, alb * 1.7 + vec3(.020, .013, .007), bare * near); rough = mix(rough, .55, bare * near); }
    float dirt = s.foot * (.45 + .4 * vnoise(s.q * vec2(9., 11.))), sp = splashes(s, p.z) * step(p.z, .34) * sat(1.6 - s.px * 900.); alb = mix(alb, vec3(.115, .103, .088), sat(dirt * .40 + sp * .40 + sat(n.z * 1.6 - .5) * .30)); rough = clamp(rough + .28 * dirt + .2 * sp + .3 * sat(n.z), .2, .92); thinArris(s, rough, ao);
}
// Extruded aluminium, anodised or powder coated, and painted steel sheet: smooth and satin, hardly any line of the die along the member, and everything that people and weather leave on it. Pale metal goes grey under hands, dark metal greasy.
void doorMetal(vec3 p, vec3 n, vec3 gN, vec3 tint, float dist, inout vec3 alb, inout float rough, inout float metal, inout vec3 N, inout float ao) {
    Skin s = skinOf(p, n); float lum = dot(tint, vec3(.3, .59, .11)), pale = ramp(.05, .22, lum), near = ramp(11., 4., dist), hol = 1. - vE.z, side = step(abs(n.z), .5); metal = 0.;
    vec2 w = floor(vP.xy * .5); float id = hash12(w + 5.); vec2 q = s.q + id * 7.; alb = tint * (.93 + .09 * vnoise(q * 1.3) + .05 * (vnoise(q * vec2(9., 3.)) - .5));
    float f = sat(1.5 - s.px * 700.), g = sat(1.5 - s.px * 120.); vec2 b = vec2(s.across * 640. + id * 40., s.along * 1.1); float r0 = vnoise(b), d1 = vnoise(b + vec2(.6, 0.)) - r0; vec2 t = vec2(d1 * .022 * f, 0.); if (s.lie > 0.) t = t.yx; t += (vec2(vnoise(q * 3.1 + vec2(.4, 0.)), vnoise(q * 3.1 + vec2(0., .4))) - vnoise(q * 3.1)) * .010;      // sheet and sections are never quite flat: what they mirror wavers
    rough = .37 + .05 * (r0 - .5) * f + .07 * (vnoise(q * vec2(5., 2.3)) - .5) + .03 * s.lie; ao *= mix(1., .50, hol * hol);
    // rain that ran down with the dust of the wall in it: narrow, long, paler or darker than the metal
    float run = smoothstep(.56, .86, vnoise(vec2(q.x * 41., q.y * .9))) * .6 + smoothstep(.62, .9, vnoise(vec2(q.x * 113., q.y * 1.7 + 3.))) * .4; run *= side * (.35 + .65 * vnoise(q * vec2(3., .8) + 11.)); alb = mix(alb, mix(alb + vec3(.020, .019, .017), alb * vec3(.80, .78, .74), pale), .42 * run * g); rough += .07 * run;
    alb = mix(alb, mix(vec3(.050, .046, .040), vec3(.12, .108, .090), pale), .55 * smoothstep(.10, .60, hol) * (.45 + .55 * vnoise(q * 60.)));      // black dirt in the grooves
    if (dist < 16.) {
        float smear = vnoise(vec2(q.x * 26. + 4. * vnoise(q * 9.), q.y * 38.)), hand = sat(s.hand * (.5 + .9 * smear)) * near; alb = mix(alb, mix(alb + vec3(.012, .011, .009), alb * vec3(.66, .63, .58), pale), .62 * hand); rough = mix(rough, .29 + .24 * smear, .7 * hand);
        // rubber of soles and wheels: short dark arcs, mostly within a foot of the floor
        float low = smoothstep(.52, .06, p.z); vec2 c = floor(q / vec2(.085, .040)), h = hash22(c + 13.7); if (h.x < .05 + .34 * low) { vec2 v = q - (c + .5) * vec2(.085, .040); float bend = (h.y - .5) * 9., u = v.y - v.x * (h.y - .5) * 1.1 + bend * v.x * v.x - .008 * (h.y - .5), wd = mix(.0004, .0030, h.y * h.y); float k = clamp((wd - abs(u)) / max(s.px, .0004) + .5, 0., 1.) * min(1., 2. * wd / s.px) * smoothstep(.040, .012, abs(v.x)) * (.35 + .65 * vnoise(q * vec2(140., 60.))); alb = mix(alb, vec3(.030, .029, .028), .62 * k * near * low); }
        c = floor(q / vec2(.11, .052)); h = hash22(c + 611.3); if (h.x < .07 + .18 * low + .20 * s.hand) { vec2 v = q - (c + .5) * vec2(.11, .052); float u = v.y - v.x * (h.y - .5) * 1.6, wd = .00018; alb += near * mix(.030, .10, pale) * clamp((wd + s.px * .5 - abs(u)) / s.px, 0., 1.) * min(1., 2. * wd / s.px) * smoothstep(.050, .018, abs(v.x)); }      // scratches
        if (s.arris > 0.) { float e = vnoise(vec2(q.x + q.y, q.x - q.y) * 37.) * .6 + vnoise(q * 210.) * .4, bare = smoothstep(.70 - .22 * s.hand - .20 * low, .84 - .20 * s.hand - .16 * low, e); alb = mix(alb, vec3(.38, .38, .37), bare * .7 * near); rough = mix(rough, .36, bare); }
        c = floor(q / .034); h = hash22(c + 301.7); vec2 k2 = hash22(c * 1.3 + 77.); if (h.x < .015 + .10 * low) { float R = mix(.0006, .0040, k2.y * k2.y), d = length(q - (c + mix(vec2(.2), vec2(.8), k2)) * .034) + (vnoise(q * 400.) - .5) * R; float chip = clamp((R - d) / max(s.px, .0003) + .5, 0., 1.) * min(1., R / s.px); alb = mix(alb, h.y < .6 ? vec3(.30, .30, .29) : vec3(.075, .070, .064), .7 * chip * near); }
    }
    float dirt = s.foot * (.35 + .55 * vnoise(q * vec2(12., 10.))) * (.6 + .7 * vnoise(q * 5.)), sp = splashes(s, p.z) * step(p.z, .34) * sat(1.6 - s.px * 900.); float mop = side * smoothstep(.16, .02, p.z + .05 * vnoise(q * vec2(17., 5.))) * (.35 + .65 * vnoise(q * vec2(23., 41.)));      /* the grey line that the mop leaves along the foot */
    alb = mix(alb, vec3(.135, .120, .100), sat(dirt * .80 + .34 * mop + sp * .42 + sat(n.z * 1.6 - .5) * .45)); rough = clamp(rough + .30 * dirt + .2 * mop + .15 * sp + .3 * sat(n.z), .2, .9);
    thinArris(s, rough, ao); N = normalize(gN + doorTurn(skinTilt(n, t)) * near);
}
