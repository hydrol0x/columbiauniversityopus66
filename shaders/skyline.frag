// The city beyond the detailed blocks: walls with their windows as shares of a pixel, so that nothing flickers and a front keeps its tone at any distance; roofs, land and water.
in vec3 vP; flat in vec3 vN; in vec2 vUV; flat in vec4 vC; in float vA; flat in vec3 vE; layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
uniform sampler2D uHgt; uniform vec4 uHgtR;
vec3 skyOn(vec3 n) { return max(vec3(0), uSkySH[0].rgb + uSkySH[1].rgb * n.y + uSkySH[2].rgb * n.z + uSkySH[3].rgb * n.x + uSkySH[4].rgb * (n.x * n.y) + uSkySH[5].rgb * (n.y * n.z) + uSkySH[6].rgb * (3. * n.z * n.z - 1.) + uSkySH[7].rgb * (n.x * n.z) + uSkySH[8].rgb * (n.x * n.x - n.y * n.y)); }
float upto(float t, float a, float b) { return floor(t) * (b - a) + clamp(fract(t) - a, 0., b - a); }
float share(float x, float a, float b, float w) { return (upto(x + w * .5, a, b) - upto(x - w * .5, a, b)) / w; }      // how much of a pixel w wide lies between a and b of every unit
float sunAt(vec3 p, vec3 n) {      // the sun followed over a map of the heights of all buildings, 8 m to a cell
    if (uSunCol.w <= 0. || dot(n, uSunDir.xyz) <= 0.) return uSunCol.w > 0. ? 0. : 1.; float h = length(uSunDir.xy); vec2 d = uSunDir.xy / max(h, .05); float k = uSunDir.z / max(h, .05), lit = 1., t = 5.; vec2 q = p.xy + n.xy * 7.;
    for (int i = 0; i < 12; i++) { vec2 u = (q + d * t - uHgtR.xy) * uHgtR.z; if (any(greaterThan(abs(u - .5), vec2(.499)))) break; float z = textureLod(uHgt, u, 0.).r * 255.; lit = min(lit, sat(.5 + (p.z + t * k - z) / (2. + t * .04))); if (lit <= 0.) break; t = t * 1.35 + 3.; } return lit;
}
#include "river.glsl"
void main() {
    int id = int(vC.a * 255. + .5), what = id & 7; vec3 N = normalize(vN), V = uCam.xyz - vP; float dist = length(V); V /= dist; vec3 col = vC.rgb * vC.rgb, emit = vec3(0); float rough = .85, ao = vA, seed = floor(vE.x * 255. + .5), cl = 0.;
    float px = dist / (uProj[1][1] * PIXH * .5);
    if (what == 0) {
        int kind = id >> 3 & 7; bool party = (id & 64) != 0; vec2 fw = max(fwidth(vUV), vec2(1e-4)), m = vUV * vE.yz; float lod = sat(max(fw.x, fw.y) * 1.6 - .35);
        float nigh = 1. - smoothstep(350., 1000., dist), big = vnoise(m * vec2(.07, .05) + seed) * .6 + (nigh > 0. ? mix(vnoise(vec2(m.x * .7, m.y * .05) + seed), vnoise(vec2(m.x * .37, m.y * .09) + seed) * .35 + vnoise(m * vec2(.31, .43) + seed * 3.) * .35 + vnoise(m * vec2(1.7, 2.9) + seed) * .30, nigh) : vnoise(vec2(m.x * .7, m.y * .05) + seed)) * .4; col = col * (.76 + .40 * big);      // soot, repairs, runs
        // share of a bay that is glass, where it stands in its storey, its frame
        vec4 w = kind == 0 ? vec4(.27, .73, .24, .80) : kind == 1 ? vec4(.24, .76, .20, .78) : kind == 2 ? vec4(.22, .78, .30, .82) : kind == 3 ? vec4(.14, .86, .28, .84) : kind == 4 ? vec4(.05, .95, .10, .94) : kind == 5 ? vec4(.24, .76, .14, .84) : kind == 6 ? vec4(.15, .85, .35, .80) : vec4(.30, .70, .28, .76);
        float j1 = hash11(seed * 1.31 + 2.), j2 = hash11(seed * 2.77 + 5.); if (kind != 4) { w.xy = .5 + (w.xy - .5) * mix(.62, 1.08, j1); w.z += .10 * j2; }      // houses differ in the width and height of their windows
        float along = vUV.x; if (kind != 4 && j2 > .4) along += (j2 > .7 ? .14 : -.14) * sin(PI * (vUV.x + j1)) * (1. - lod);      // and in how these stand in groups along the front
        float y = 1. - fract(vUV.y), gx = share(along, w.x, w.y, fw.x), gy = share(-vUV.y, w.z, w.w, fw.y), row = floor(vUV.y), bay = floor(along), use = party ? (hash11(seed + .5) < .5 ? 0. : step(.72, hash11(floor(bay / 2.) + seed)) * .8) : 1.;
        use *= sat((vUV.y - 1.) / fw.y + .5);      // the parapet
        if (kind == 2) use *= mix(step(.2, hash11(bay * 1.7 + seed)), .8, sat(fw.x * 2. - .5)); if (kind == 6) use *= .75;
        float h = mix(hash12(vec2(bay * 1.3 + seed, row)), .5, lod), h2 = mix(hash12(vec2(bay + seed * 3.1, row * 1.7 + 9.)), .5, lod), glass = gx * gy * use;
        if (kind == 5) col *= mix(1., mix(.55, 1., 1. - gx), use * .8); if (kind == 3) col *= 1. - .22 * share(-vUV.y, .0, .12, fw.y) * use;      // dark panels under the windows; the edges of the floors
        if (kind < 2) { float sill = share(-vUV.y, w.z - .07, w.z, fw.y) * gx * use; col = mix(col, vec3(.34, .31, .27), sill * .6); float head = share(-vUV.y, w.w, w.w + .06, fw.y) * gx * use; col = mix(col, vec3(.34, .31, .27), head * .4); }
        if (kind < 2 && vUV.y < 1.) col = mix(col, vec3(.30, .27, .23), .55 * step(vUV.y, .55) * step(.3, hash11(seed + 7.)));      // cornice
        float shut = kind == 4 ? .08 : mix(.08, .62, j2 * j1 + .35 * step(.7, j1)), bl = mix(step(1. - shut, h2), shut, lod); vec3 R = reflect(-V, N); float nv = sat(dot(N, V)), F = (kind == 4 ? .16 : .07) + .9 * pow(1. - nv, 4.);
        vec3 tilt = kind == 4 ? vec3(h - .5, h2 - .5, h * h2 - .25) * .05 : vec3(0); vec3 Rr = normalize(R + tilt); vec3 sky = skyOn(normalize(vec3(Rr.xy, max(Rr.z, .05) + .12))); if (Rr.z < .1) sky *= mix(.35, 1., ao * ao); if (kind != 4) sky *= .5;
        vec3 inside = vec3(.035, .036, .038) * INTERIOR * (.4 + h), pane = kind == 4 ? mix(vec3(1), normalize(vC.rgb * vC.rgb + .02) * 1.73, .7) : vec3(1);
        vec3 gcol = mix(vec3(.02), vec3(.30, .29, .27), bl * (1. - F)); vec3 ge = sky * F * pane * (1. - .6 * bl) + inside * (1. - bl);
        if (uSunCol.w > 0.) { float a = mix(.022, .05, lod), q = sat(dot(Rr, uSunDir.xyz)); ge += uSunCol.rgb * F * min(40., exp((q - 1.) / (a * a)) / (PI * 2. * a * a)) * .12; }
        float on = LITFRAC * (kind == 4 || kind == 5 ? .8 : mix(.24, .48, j1)); if (kind == 4 || kind == 5) { float fh = mix(hash11(row * 1.31 + seed), .5, sat(fw.y * 1.5 - .4)); on *= .4 + 1.3 * fh; } vec2 k = exp2(ceil(log2(max(fw * 1.2, vec2(1.))))); float a = hash12(floor(vUV / k) * vec2(1.3, 1.7) + seed * 1.9), many = k.x * k.y, lit = many < 1.5 ? step(1. - on, a) : on * mix(step(.6, a) * 2.5, .08 + 6.4 * pow(a, 6.), sat((many - 2.) / 8.));      // far off a pixel holds many windows: blocks of them, a pixel large, are lit or dark, so that towers sparkle instead of glowing evenly
        vec3 warm = mix(kind == 4 || kind == 5 ? vec3(.95, .92, .80) : vec3(1., .66, .33), vec3(1., .82, .56), h2); if (kind != 4 && kind != 5 && a * 61. - floor(a * 61.) > .84) warm = vec3(.72, .82, 1.);
        ge += warm * ROOMS * (1. - .5 * uHour.w * sat(LAMPS * 20.)) * (LAMPS > .1 ? 1. : .15) * lit * (kind == 4 || kind == 5 ? .008 : .013) * mix(1., .75, lod) * (.16 + 2.2 * h2 * h2);
        col = mix(col, gcol, glass); emit = ge * glass; if (lod > 0. && !party) { float relief = 1. + lod * ((share(vUV.x * .25 + j1, 0., .5, fw.x * .25) - .5) * mix(.10, .62, j2) - .30 * share(vUV.y / 13., 0., .10, fw.y / 13.)); col *= relief; emit *= relief; }      /* too far for single windows a tower still shows its shafts, balconies and the dark storeys of its machines */ rough = mix(.85, .5, glass * .5);
    } else if (what == 1) {      // roofs: black tar, silver paint, gravel, white sheets, copper, shingle
        int k = id >> 3 & 7; float a = vnoise(vP.xy * .12 + seed), b = vnoise(vP.xy * .9 + seed), t = hash11(seed * 1.7 + 3.); vec3 tone = k == 0 ? vec3(.052, .051, .055) : k == 1 ? vec3(.178, .175, .182) : k == 2 ? vec3(.150, .137, .124) : k == 3 ? vec3(.255, .250, .256) : k == 4 ? vec3(.16, .30, .25) : vec3(.10, .095, .09);
        col = tone * (.7 + .6 * t) * (.72 + .4 * a + .16 * b); float pt = smoothstep(.62, .72, vnoise(vP.xy * .23 + seed * 1.9)); if (k == 1 || k == 3) col *= 1. - .45 * pt;
        vec2 c = floor(vP.xy / 5.), f = vP.xy - c * 5.; float r = hash12(c + seed); if (r > .80 && k != 5) { vec2 o = vec2(hash12(c + 3.1), hash12(c + 7.7)) * 2.6 + .5, s = .5 + 1.2 * vec2(hash12(c + 1.3), hash12(c + 5.2)); vec2 q = abs(f - o - s * .5) - s * .5; float e = max(q.x, q.y); vec2 q2 = abs(f - o - s * .5 - vec2(.5, -.6)) - s * .5; float sh = sat(.5 - max(q2.x, q2.y) / max(px, .1)); col *= 1. - .55 * sh; col = mix(col, vec3(.30) * (.5 + r), sat(.5 - e / max(px, .1))); }      // machines, hatches, their shade
    } else if (what == 2) {      // land
        int k = id >> 3 & 7; float a = vnoise(vP.xy * .02), b = vnoise(vP.xy * .11 + 7.), c = vnoise(vP.xy * .5); col *= .7 + .35 * a + .25 * b + .15 * c; ao = vA;
        if (k == 1) { float sum = SEASON; col = mix(col, mix(vec3(.040, .034, .027), mix(vec3(.030, .055, .014), mix(vec3(.115, .080, .018), vec3(.105, .042, .014), smoothstep(.35, .65, vnoise(vP.xy * .035 + 11.))), sat(uYear.z * 1.4 - .3 * b)), sum) * (.6 + .9 * b), .85);
            float st = smoothstep(.93, .80, N.z) * step(vP.x, -1500.); vec2 n2 = normalize(N.xy + 1e-4); float al = dot(vP.xy, vec2(-n2.y, n2.x)), post = vnoise(vec2(al * .30, vP.z * .02)) * .6 + vnoise(vec2(al * .09, 3.)) * .4, bare = st * smoothstep(.42, .66, vnoise(vec2(al * .012, vP.z * .035 + 5.)) * .7 + .35 * st); col = mix(col, mix(vec3(.045, .038, .034), vec3(.155, .132, .115), post) * (.75 + .5 * c), bare); }      // woods, and the basalt of the Palisades in posts where they are steep
        if (k == 2) col = mix(vec3(.080, .070, .044), vec3(.075, .115, .025), SEASON) * (.75 + .5 * b);                                       // lawns
        if (k == 0) { vec2 g = vP.xy / vec2(27., 34.), q = floor(g); float h = hash12(q); col = mix(col, h < .35 ? vec3(.05) : h < .6 ? vec3(.20) : h < .8 ? vec3(.13, .095, .08) : mix(vec3(.06, .058, .045), vec3(.03, .055, .015), SEASON), smoothstep(2500., 5000., dist)); float yard = smoothstep(.52, .62, vnoise(vP.xy * .045 + 3.)); col = mix(col * vec3(.62), mix(vec3(.040, .036, .028), vec3(.035, .060, .016), SEASON), yard * .7 * (1. - smoothstep(2500., 5000., dist))); emit = vec3(1., .80, .55) * col * LAMPS * 3.2 * (1. - yard) * (vP.x < -1400. ? .35 * smoothstep(.75, .95, N.z) : 1.); }      // under street lamps some 25 lux      // far off, the low town that is not modelled: roofs, trees, yards
        rough = .95;
    } else if (what == 3) {      // the rivers
        hudson(vP.xy, V, dist, px / sqrt(max(sat(V.z), .004)), col, N, rough); ao = 1.; cl = 1.;      // river.glsl
    }
    else if (what == 5) {      // streets: s the way from the crossing, a the way from the middle
        float s = vUV.x, a = vUV.y - 32., hw = vC.r * 255. * .25, wc = vC.g * 255. * .25, aa = abs(a); int f = int(vC.b * 255. + .5), lanes = f & 15, sort = id >> 4 & 3; bool node = (id & 8) != 0, green = (id & (a > 0. ? 64 : 128)) != 0; float w = max(px, .02), wg = min(w / max(.12, abs(dot(V, N))), 6.); float big = vnoise(vP.xy * .045), mid = vnoise(vP.xy * .6);
        col = (sort == 2 ? vec3(.115, .113, .108) : vec3(.074, .074, .076)) * (.72 + .5 * big + .2 * mid); rough = .9; bool mouth = node && s < wc; float par = sort == 2 ? 0. : 2.3, white = 0., yellow = 0.;
        #define LINE(x, h) (sat((h) * 2. / w) * (1. - smoothstep(max(h, w * .5), max(h, w * .5) + w * .5, abs(x))))
        if (aa < hw && !mouth) {
            if (node && wc > 0.) { white = max(white, share((a + hw) / 1.22, .25, .75, w / 1.22) * smoothstep(.6, .6 + wg, s - wc) * (1. - smoothstep(3.8, 3.8 + wg, s - wc))); white = max(white, LINE(s - wc - 5.6, .22)); }
            float go = node ? smoothstep(6., 6.2, s - wc) : 1., n = float(max(lanes, 1)), lw = 2. * (hw - par) / n, q = (a + hw - par) / lw, k = floor(q + .5); if (k > .5 && k < n - .5) { bool m = (f & 16) != 0 && abs(k - n * .5) < .26; float l = LINE((q - k) * lw, .07); if (m) yellow = l * 1.6; else white = max(white, l * share(s / 12., 0., .3, wg / 12.)); }
            if (par > 0. && (f & 32) == 0 && go > .5 && !green) { float b = hw - aa; vec2 c = vec2(s / 6., a > 0. ? 1. : 0.); float h = hash12(floor(c) + seed * 3.7 + 17. * c.y), x = (fract(c.x) - .5) * 6.; if (h < .82 && b < 2.2 && dist > 60.) { float body = smoothstep(60., 140., dist) * (1. - smoothstep(2.15, 2.15 + wg, abs(x))) * smoothstep(.15, .15 + w, b) * (1. - smoothstep(2.05, 2.05 + w, b)); float t = fract(h * 37.7); vec3 paint = t < .3 ? vec3(.02) : t < .5 ? vec3(.09) : t < .72 ? vec3(.50) : t < .88 ? vec3(.30) : t < .94 ? vec3(.03, .05, .12) : vec3(.18, .02, .02); float glass = smoothstep(.75, .75 + w, abs(x + .2)) * (1. - smoothstep(1.45, 1.45 + w, abs(x + .2))); col = mix(col * .55, mix(paint, vec3(.03), glass * .85), body); } }
            if (dist > 900. && !node) { float ln = floor(q), h = hash12(vec2(floor(s / 13.), ln + seed * 5.)); if (h < .16 && aa < hw - par) { float body = (1. - smoothstep(2.2, 2.2 + wg, abs((fract(s / 13.) - .5) * 13.))) * (1. - smoothstep(.9, .9 + w, abs(fract(q) - .5) * lw)); col = mix(col, h < .045 ? vec3(.45, .28, .02) : h < .1 ? vec3(.42) : vec3(.04), body); } }
            col = mix(mix(col, vec3(.42), white * .75), vec3(.40, .26, .04), sat(yellow) * .7);
        } else if (aa >= hw && !mouth) {
            if (green) { col = mix(vec3(.050, .044, .032), mix(vec3(.060, .062, .030), vec3(.035, .062, .016), SEASON), smoothstep(.3, .7, vnoise(vP.xy * .35))) * (.8 + .4 * mid); rough = .95; } else { float t = hash12(floor(vP.xy / 1.55)); col = (sort == 2 ? vec3(.20) : vec3(.235, .228, .212)) * (.80 + .3 * big + .12 * (t - .5) * (1. - smoothstep(.3, 1.5, w))); }
            col = mix(col, vec3(.30, .295, .28), LINE(aa - hw - .08, .08) * .8); }
        ao = vA * (1. - .35 * smoothstep(500., 1800., dist)); emit = vec3(1., .80, .55) * col * LAMPS * 9. * mix(.35 + 1.1 * exp(-pow((fract(vUV.x / 28.) - .5) * 4.2, 2.)), .81, sat(px * .1));      // pools under the lamps
    }
    else if (what == 6) { vec2 q = vUV - 1.; float a = exp(-3.5 * dot(q, q)); if (col.r > col.g * 3.) a *= smoothstep(.05, .12, LAMPS);      /* the red ones go on when it is dark, not on a grey afternoon */ if (LAMPS <= 0. || a < .06) discard; emit = col * LAMPS * a * 260.; col = vec3(.02); }
    if (what != 3) { float far = smoothstep(1700., 5000., dist), grey = 1. - smoothstep(.00004, .00012, uFog.x), L = dot(col, vec3(.25, .65, .1)); vec3 dull = mix(col, L * vec3(.90, 1., 1.14), .8 * far) * (1. - .38 * smoothstep(600., 2000., dist) * (1. - .4 * smoothstep(4000., 7500., dist)) * (vP.x < -1500. ? 1.4 : 1.));
        col = mix(mix(col, L * vec3(1.10, 1., .76), .5 * smoothstep(300., 1800., dist)), dull, grey); if (what == 2) { float veil = .7 * grey * smoothstep(6000., 15000., dist); col *= 1. - veil; emit += skyOn(normalize(vec3(-V.xy, .06))) * .68 * veil; }
        if ((what < 2 || what == 4) && vP.x > -1500.) emit += skyOn(normalize(vec3(-V.xy, .06))) * grey * mix(.15, 1., max(smoothstep(-.1, .6, V.y), smoothstep(.2, .8, -V.y))) * (.055 * smoothstep(900., 3000., dist) + .070 * smoothstep(3000., 7500., dist)); }      // smoke and breath of the town between the towers: 1199 far houses on 36 pictures of the overcast films, clear over the river, thin to the east      // the tones of the overcast drone films; on a clear day the air itself lays its blue over them, and red brick under it would turn violet      // through kilometres of air the drone films keep dark from light, hardly red from grey
    float sun = sunAt(vP, N);
    if (what == 1 || what == 2 || what == 5) N = normalize(N + V * (.45 * sat(1. - dot(N, V) * 4.) * sat(dist / 900.)));      // parapets, gables, hedges: seen flat, a town shows its sides and does not gleam
    o0 = vec4(sqrt(sat3(col)), ao); o1 = vec4(octEnc(N), clamp(rough, .03, 1.), cl); o2 = vec4(emit, max(sun, .0));
#ifdef MATID
    o0 = vec4(34. / 255., N * .5 + .5);
#endif
}
