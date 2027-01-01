// What a pane at P mirrors of the campus: the ray R is followed through the 1 m map of mirror.cpp (roof heights, wall colours, bare crowns). hit: it meets a building; sky: what stands behind everything
#include "boughs.glsl"
uniform sampler2D uHgt, uWall, uRoof; uniform vec4 uMap;
// The pictures of src/pictures.cpp: what stands round the great glass fronts, drawn once from a point before each. uPicC: that point and where it looks, uPicR: its part of the sheet, uPicT: the part that holds the trees by themselves (z 0: none; w below 0: something large stands close before this front)
#if TIER > 1      // the pictures take 120 MB, which only a strong graphics card has to spare
uniform sampler2D uPic, uPicD; uniform int uPicN; uniform vec4 uPicC[11], uPicR[11], uPicT[11];
#endif
vec3 gJ = vec3(0);      // three random numbers of this pixel and frame, -.5 to .5: the grain of map and pictures is spread by them and settles into soft edges (taa.frag)
bool gStill = false;      // a leaf that has turned out of its wall (glass.frag, uLeaf): no two pixels may look different ways, for in its own porch half of them ended on the jamb, and it stood full of dots for as long as it moved
float gWide = 0.;      // how far the looks of one pixel are spread (car paint): what is finer melts together
bool gLeafy, gSeen, gPlain = false;      // trees come from a picture; a picture was used; keep to the map alone
// The lamps on posts nearest to the eye (Renderer::mirrorMaps): the middle of the globe, and how much larger than life size the model stands
uniform int uGlobes; uniform vec4 uGlobe[16];
// The street lamps nearest to the eye, w: lumens. They hang nine metres up and shine downward (lampThrow in lamps.glsl)
uniform int uStreets; uniform vec4 uStreet[16];
// What all these lamps throw on a front, or on the ground, that a pane mirrors at X: without it a dark window across a lit street mirrored nothing and was a black hole
vec3 lampsOn(vec3 X, vec3 n) {
    if (LAMPS <= 0. || uHour.w < .5) return vec3(0); float a = 0., b = 0.;
    for (int i = 0; i < 16; i++) {
        if (i < uStreets) { vec3 d = uStreet[i].xyz - X; float q = dot(d, d), l = sqrt(q), w = sat(1. - q * q / 1.7e6); a += uStreet[i].w * w * w * sat(dot(n, d) / l) * smoothstep(-.06, .48, d.z / l) / (q + 1.); }
        if (i < uGlobes) { vec3 d = uGlobe[i].xyz - X; float q = dot(d, d), w = sat(1. - q * q / 2.6e5); b += w * w * sat(dot(n, d) / sqrt(q)) / (q + 1.); }
    }
    return (vec3(1., .90, .74) * a * 1.65 + vec3(1., .80, .55) * b * 2100.) * (LAMPS / PI);
}
// They stand in the panes too: a bright globe and its thin dark post, too small for the map and the pictures. far: how far off (on the plan) the thing stands that the pane mirrors at R
vec3 lampsIn(vec3 col, vec3 P, vec3 R, float far, float dist) {
    if (LAMPS <= 0. || uGlobes + uStreets == 0) return col; float rh = max(length(R.xy), 1e-3), s = R.z / rh; vec2 e = R.xy / rh;
    for (int i = 0; i < 16; i++) {
        if (i >= uGlobes) break; vec3 d = uGlobe[i].xyz - P; float q = d.x * e.y - d.y * e.x, t = dot(d.xy, e); if (abs(q) > .9 || t < .5 || t > far) continue; float z = s * t - d.z, w = (dist + t) * 1.1 / PIXH, r = length(vec2(q / .150, z / .215)), g = sat((1. - r) * .19 / w + .5) * min(1., .19 / w);
        col = mix(col, col * .12, sat((.045 - abs(q)) / w + .5) * min(1., .09 / w) * step(z, -.2) * step(-3.6, z)); col = mix(col, vec3(1., .74, .34) * LAMPS * 1500., g) + vec3(1., .70, .34) * LAMPS * 22. * exp(-2.2 * r);
    }
    if (uHour.w > .5) for (int i = 0; i < 16; i++) {      // the flat heads of the street lamps: points with a small glow
        if (i >= uStreets) break; vec3 d = uStreet[i].xyz - P; float q = d.x * e.y - d.y * e.x, t = dot(d.xy, e); if (abs(q) > 1.5 || t < .5 || t > far) continue; float z = s * t - d.z, w = (dist + t) * 1.1 / PIXH, r = length(vec2(q / .26, z / .10)); if (d.z < 0.) continue;
        col = mix(col, vec3(1., .90, .74) * LAMPS * 5000., sat((1. - r) * .12 / w + .5) * min(1., .08 / w)) + vec3(1., .88, .70) * LAMPS * 16. * exp(-1.6 * length(vec2(q, z)) / .22);
    }
    return col;
}
// The south front of Schapiro (src/b_cepsr.cpp), which the round reading room of Uris mirrors from ten metres: columns, tall windows between level joints. u from the middle, z; share of light that comes back
float schapiro(float u, float z, float px) {
    float w = max(px, .01), i = floor(u / 3.573 + .5), x = u - i * 3.573, k = 1.; if (z < 53.11) return abs(u) > 14.3 ? 1. : mix(.48, 1., sat((.49 - abs(abs(x) - 1.7865)) / w + .5)); float f = floor((z - 55.587) / 4.6465), y = z - 55.587 - f * 4.6465, a = 1.;
    vec4 j = abs(vec4(y - .55, y - 1.12, y - 1.67, y - 2.22)); float l = min(min(min(j.x, j.y), min(j.z, j.w)), min(min(abs(y - 2.78), abs(y - 3.3)), min(abs(y - 4.), min(y, 4.6465 - y)))); a -= .5 * sat((.016 - l) / w + .5) * min(1., .032 / w); a -= .4 * sat((.012 - abs(abs(x) - 1.06)) / w + .5) * min(1., .024 / w);
    if (f < 0. || f > 4.) return a; bool mid = abs(i) < 4.5; float in_ = mid ? sat((.888 - abs(x)) / w + .5) * sat((min(y, 3.3 - y)) / w + .5) : sat((.868 - abs(abs(u) - 17.67)) / w + .5) * sat(min(y, 1.56 - y) / w + .5);
    k = !mid ? .16 : mix(mix(.13, .42, smoothstep(1.28 - w, 1.28 + w, y)), 1.05, max(smoothstep(.66 - w, .66 + w, abs(x)), smoothstep(2.62 - w, 2.62 + w, y))); return mix(a, k, in_);
}
#if TIER > 1
// Where the direction d lies on the sheet; false: beyond the edge of the picture
bool picAt(int k, vec4 r, vec3 d, out vec2 uv) { float y = uPicC[k].w; vec2 f = vec2(cos(y), sin(y)); vec2 q = vec2(atan(f.x * d.y - f.y * d.x, dot(f, d.xy)) / PI + .5, (asin(clamp(d.z / length(d), -1., 1.)) + .4363323) / 1.5707963); uv = r.xy + q * r.zw; return min(q.x, q.y - .05 * gJ.z) > .026 && max(q.x, q.y) < .999; }      // its lower border is spread, for the map goes on from there
// The picture taken nearest to the pane at P that faces the same way; not one taken from behind the pane's own building (the north front of Dodge lies 45 m before the point of Journalism)
int picOf(vec3 P, vec3 N) { int b = -1; float m = 46.; for (int k = 0; k < 11; k++) { if (k >= uPicN) break; float y = uPicC[k].w; vec3 d = P - uPicC[k].xyz; float r = length(vec3(d.xy, d.z * 1.3)); vec2 f = vec2(cos(y), sin(y)); if (r < m && dot(N.xy, f) > .55 && dot(d.xy, f) < 9.) { m = r; b = k; } } return b; }
// Colour and slope of what the picture shows at uv. pane: a window
vec3 picCol(vec2 uv, float lod, out vec3 n, out bool pane) {
    vec2 z = vec2(textureSize(uPic, 0)), q = uv * z - .5, i = floor(q), f = q - i; float w = 0.; n = vec3(0); for (int k = 0; k < 4; k++) { vec2 o = vec2(k & 1, k >> 1), g = mix(1. - f, f, o); float c = floor(texelFetch(uPic, clamp(ivec2(i + o), ivec2(0), ivec2(z) - 1), 0).a * 255. + .5) - 1.; if (c < 0.) w += g.x * g.y; else n += g.x * g.y * octDec(vec2(floor(c / 17.), mod(c, 17.)) / vec2(14., 16.)); }
    pane = w > .5; n = normalize(n + vec3(0., 0., 1e-4)); vec3 a = textureLod(uPic, uv, lod).rgb; return a * a; }
// Distance at uv; along a roof's edge the four texels round it vote, so that the edge runs smooth and not in steps; on one and the same wall the distance runs evenly between them
float picDist(vec2 uv) { vec2 z = vec2(textureSize(uPicD, 0)), q = uv * z - .5, i = floor(q), f = q - i; float sky = 0., m = -1., d = 3e4, lo = 1e9, hi = 0., v = 0.; for (int k = 0; k < 4; k++) { vec2 o = vec2(k & 1, k >> 1), g = mix(1. - f, f, o); float w = g.x * g.y, t = texelFetch(uPicD, clamp(ivec2(i + o), ivec2(0), ivec2(z) - 1), 0).r; if (t > 2e4) sky += w; else { lo = min(lo, t); hi = max(hi, t); v += w / t; if (w > m) { m = w; d = t; } } } return sky > .5 ? 3e4 : sky == 0. && hi < lo * 1.06 ? 1. / v : d; }
// The trees of picture k where a ray (P, R) meets their crowns, between a and b: cut into upright slices, each seen at its own distance. Colour, and in w how much they cover
vec4 picTree(int k, vec3 P, vec3 R, float a, float b, float px, out float at) {
    vec4 c = vec4(0); at = 0.; vec2 z = vec2(textureSize(uPicD, 0)); float g = pow(max(b / a, 1.), 1. / 6.), t = a * sqrt(g);
    for (int i = 0; i < 6; i++) {
        vec3 d = P + R * t - uPicC[k].xyz; float L = length(d), h = max(.62 * t * (g - 1.), 1.2); vec2 uv; t *= g; if (!picAt(k, vec4(uPicT[k].xyz, abs(uPicT[k].w)), d, uv)) continue; vec2 q = uv * z - .5, i0 = floor(q), f = q - i0; float w = 0.;
        for (int j = 0; j < 4; j++) { vec2 o = vec2(j & 1, j >> 1), m = mix(1. - f, f, o); if (abs(texelFetch(uPicD, ivec2(i0 + o), 0).r - L) < h) w += m.x * m.y; }
        if (w > 0.) { vec4 e = textureLod(uPic, uv, log2(max(1., px * uPicT[k].z * z.x / (PI * L)))); if (e.a > .01) { vec3 l = e.rgb / e.a; float v = min(1., e.a * sat(w * 1.6)) * (1. - c.a); c += vec4(l * l * v, v); if (at == 0.) at = t / g; } }
    }
    return c;
}
// Follows the ray step by step until it goes behind what the picture shows. uv, at: where on the sheet, how far along the ray; open: it ended in the sky
bool picMarch(int k, vec3 P, vec3 R, float off, float grow, out vec2 uv, out float at, out bool open) {
    float a = 0., b = 1.2; open = false; uv = vec2(0); at = b;
    for (int i = 0; i < 13; i++) {
        vec3 d = P + R * b - uPicC[k].xyz; vec2 u; if (!picAt(k, uPicR[k], d, u)) { a = b; b *= grow; continue; } uv = u; float s = textureLod(uPicD, u, 0.).r; open = s > 2e4;
        if (length(d) > s) {
            float lo = a, hi = b; for (int j = 0; j < 6; j++) { float m = .5 * (lo + hi); vec3 e = P + R * m - uPicC[k].xyz; vec2 v; if (picAt(k, uPicR[k], e, v) && length(e) > (j > 3 ? picDist(v) : textureLod(uPicD, v, 0.).r)) { hi = m; uv = v; } else lo = m; }
            s = picDist(uv); at = hi; if (s < 2e4 && hi * off > .9 && length(P + R * hi - uPicC[k].xyz) - s < .25 + .03 * s) return true;      // nearer ones are the ribs of the front itself
        }
        a = b; b *= grow;
    }
    return false;
}
#endif
float roofZ(vec2 p) { return textureLod(uHgt, (p - uMap.xy) * uMap.zw, 0.).r; }
bool sunny(vec3 p, vec3 n) { if (uSunCol.w <= 0.) return false; p.xy += gJ.xy * 1.3; vec2 se = uSunDir.xy / max(length(uSunDir.xy), .05); float ss = uSunDir.z / max(length(uSunDir.xy), .05), r = 1.5; for (int i = 0; i < (TIER < 1 ? 8 : 14); i++) { r *= TIER < 1 ? 1.85 : 1.42; if (p.z + ss * r <= roofZ(p.xy + n.xy * 1.5 + se * r)) return false; } return true; }
vec3 mirrorTrace(vec3 P, vec3 N, vec3 R, float dist, out bool hit, out vec3 sky, out float far) {
    gLeafy = gSeen = false; int own = -1;
#if TIER > 1
    own = picOf(P, N);
#endif
    if (gWide == 0.) { vec2 j = gl_FragCoord.xy + 5.588 * mod(FRAME, 64.); gJ = vec3(ign(j), ign(j + 31.7), ign(j + 73.1)) - .5; } if (gStill) gJ = vec3(0.); float js = gStill || (own >= 0 && dist > 9.) ? 0. : 1.;      // where a picture leads and the pane is not close, the way over the map stays the same from pixel to pixel: much quicker
    float rh = max(length(R.xy), 1e-3), s = R.z / rh; vec2 e = R.xy / rh; vec3 col; float st = 4. / max(4., abs(s)), t = .35 * st, tp = 0., tau = 0.; hit = false; bool lean = N.z > .3; vec2 q = P.xy + N.xy * (lean ? .1 : .7 + .8 * js * max(gJ.y, 0.)) + vec2(-N.y, N.x) * (lean ? 0. : js * gJ.x) + (lean && gWide < .001 ? gJ.xy * 1.1 : vec2(0)); bool out_ = lean || P.z >= roofZ(q); float z = P.z, tb = 0., cover = 0., ca = 0., cb = 0., pn = max(dot(e, N.xy), .02), near = .07, tn = -1.;      // cover: how far from the wall the ray is when it comes out from under a roof: a portico, an arcade
    for (int i = 0; i < (TIER < 1 ? 26 : 44); i++) {
        tp = t; t += (TIER < 1 ? max(1.1, t * .20) : max(.8, t * .115)) * st; vec2 h = q + e * t; vec2 uv = (h - uMap.xy) * uMap.zw; z = P.z + s * t; if (min(uv.x, uv.y) < 0. || max(uv.x, uv.y) > 1. || (s > 0. && z > 190.)) break;
        vec4 m = textureLod(uHgt, uv, 0.); if (z >= m.x) { out_ = true; float gap = (z - m.x) / (t + 8.); if (gap < near) { near = gap; tn = t; } } else if (out_) { hit = true; break; } else { cover = pn * t; if (cover > 14. || (cover > 3.4 && z > m.x - 2.4)) { cover = 99.; break; } } if (m.w > 0. && z < m.y + 7.) { if (ca == 0.) ca = tp; cb = t; } if (m.w > 0. && z < m.y && z > m.z) { tau += m.w * (t - tp); if (tb == 0.) tb = t; }
    }
    { vec3 u = vec3(R.xy, abs(R.z) + .01); sky = skyPane(skyL(u, 0.)); if (uHour.w > .5) { float blue = sat((sky.b / max(sky.r, 1e-5) - 1.5) * .7); sky *= pow(skyHeld(u), .3) * mix(vec3(1.), vec3(.75, 1.40, 1.65), blue); } }      // the sky itself is held back a good deal more (light.frag); a pane shows a tenth of it beside sunlit walls: as bright and blue as on the films of July (kid 940, 950, 1740)
    vec2 pu = vec2(0); bool got = false, lost = false;
#if TIER > 1
    if (own >= 0 && cover < 50.) {      // a point on the ray that the picture shows at its true distance: each look tells how far the next one must be taken
        // the map tells roughly where to look first: at its hit, or where the ray passes closest over a roof, and a little before and behind that; else far away
        { float a = max(PI / (uPicR[own].z * float(textureSize(uPic, 0).x)), .0011); vec3 A = normalize(vec3(-R.y, R.x, 1e-4)); R = normalize(R + (A * gJ.x + cross(R, A) * gJ.y) * a); }
        vec3 C = uPicC[own].xyz; float t0 = (hit ? t : tn) / rh, tt = t0 > 0. ? t0 : 3000.; bool open = false, seen = false; vec2 u2 = vec2(0); int more = hit ? 0 : t0 > 0. ? 3 : 0; gLeafy = uPicT[own].z > 0.;
        bool near1 = uPicT[own].w < 0.; if (near1) { got = picMarch(own, P, R, dot(R, N), 1.36, u2, tt, open); pu = u2; if (!got) { tt = t0 > 0. && !open ? t0 : 3000.; if (open) more = 0; } open = false; }      // something large stands close before this front
        for (int i = 0; i < 9 && !got; i++) {
            vec3 d = P + R * tt - C; if (!picAt(own, uPicR[own], d, u2)) break; float s2 = picDist(u2); seen = true;
            if (s2 > 2e4) { open = true; if (more == 0) break; more--; tt = more == 2 ? t0 * .95 : more == 1 ? t0 * 1.05 : 3000.; continue; }
            vec3 X = C + d * (s2 / length(d)); float t2 = max(dot(X - P, R), .5); if (length(X - P - R * t2) < .12 + .006 * s2) { got = true; pu = u2; tt = t2; break; } tt = t2;
        }
        if (!got && seen && !near1 && (hit || !open)) {      // near things make those looks jump to and fro
            got = picMarch(own, P, R, dot(R, N), 1.42, u2, tt, open); pu = u2;
            if (!got && !open) { got = lost = true; pu = u2; }      // behind a corner, seen from here: the nearest that the picture has
        }
        gSeen = seen; if (got) { hit = true; t = tt * rh; tp = t; } else if (open) hit = false;
    }
#endif
    if (cover > 50.) col = vec3(0); else if (hit) {
        if (!got) for (int i = 0; i < 6; i++) { float m = .5 * (t + tp); if (P.z + s * m < roofZ(q + e * m)) t = m; else tp = m; }
        vec2 h = q + e * t, sg = sign(e) * 1.2; z = P.z + s * t; float zx = roofZ(h - vec2(sg.x, 0.)), zy = roofZ(h - vec2(0., sg.y)), zt = max(roofZ(h + e * .8), max(roofZ(h + vec2(sg.x, 0.)), roofZ(h + vec2(0., sg.y)))); bool wall = min(zx, zy) < zt - 1.5 && z < zt - .3; vec3 n = !wall ? vec3(0, 0, 1) : zx < zy ? vec3(-sign(e.x), 0., 0.) : vec3(0., -sign(e.y), 0.);
        if (!got && wall) { float w = dot(e, n.xy), c = abs(w) > .08 ? dot(h - P.xy, n.xy) / w : -1.; if (c > .5) { h = P.xy + e * c; z = P.z + s * c; } }      // windows and joints keep their sharp place
#if TIER > 1
        if (!got && !gPlain) for (int k = 0; k < 11 && !got; k++) { if (k >= uPicN) break; vec3 d = vec3(h, z) - uPicC[k].xyz; if (picAt(k, uPicR[k], d, pu)) { float r = length(d); got = abs(textureLod(uPicD, pu, 0.).r - r) < (1.1 + .012 * r) * (1. + 1.2 * gJ.z); if (got) own = k; } }      // any other picture that shows this very spot
#endif
        vec2 uv = (h - n.xy - uMap.xy) * uMap.zw; float px = (dist + t / rh) * 1.4 / PIXH + gWide * t / rh; bool pane = false; vec3 al = wall ? textureLod(uWall, uv, 0.).rgb : textureLod(uRoof, uv, 0.).rgb; al *= al; 
#if TIER > 1
        if (got) al = picCol(pu, log2(max(1., px * uPicR[own].z * float(textureSize(uPic, 0).x) / (PI * length(vec3(h, z) - uPicC[own].xyz)))), n, pane); if (pane) { n = -vec3(abs(e.x) > abs(e.y) ? vec2(sign(e.x), 0.) : vec2(0., sign(e.y)), 0.); al = vec3(.02); } if (lost) { al = textureLod(uPic, pu, 4.5).rgb; al *= al * .45; n = normalize(vec3(-e, .3)); pane = false; } 
#endif
        GI g = giFetch(vec3(h, z) + n * 1.6);      // what the picture cannot know is only a blur of what stands next to it
        vec3 E = giE(g, n) + lampsOn(vec3(h, z), n);
        vec3 glow = vec3(0); if (wall && !got && n.y < -.5 && abs(h.y - 160.5) < 1.6 && abs(h.x - .35) < 20.1) al *= schapiro(h.x - .35, z, px);
        else if (wall && !got) {      // some front or other: windows, dark, with a pale shade, or lit
            float u = abs(n.x) > .5 ? h.y : h.x; vec2 c = vec2(u / 3.1, z / 3.95 + .3), id = floor(c); vec2 f = abs(fract(c) - vec2(.5, .55)) * vec2(3.1, 3.95); vec2 w = vec2(max(px, .04)); vec2 k = smoothstep(vec2(.58, 1.02) + w, vec2(.58, 1.02) - w, f); float h1 = hash12(id + 17.3), h2 = hash12(id + 71.9), lit = mix(step(h1, LITFRAC * .75), LITFRAC * .75, sat(px * .7)), in_ = mix(k.x * k.y, .19, sat(px * 1.2));
            float shut = smoothstep(-w.y, w.y, (fract(c.y) - .55) * 3.95 - (h2 * 2.6 - 1.2)); al = mix(al, mix(vec3(.030, .032, .035), vec3(.30, .30, .28), shut * step(.38, h2)) , in_); glow = in_ * lit * (1. - .5 * shut) * vec3(1., .80, .52) * ROOMS * (1. - .5 * uHour.w * sat(LAMPS * 20.)) * .040; }
        { float nl = dot(n, uSunDir.xyz); if (lost) E += uSunCol.rgb * .10; else if (nl > 0. && sunny(vec3(h, z), n)) E += uSunCol.rgb * nl / PI; }
        col = al * E + glow; if (pane) { vec3 r2 = reflect(R, n); float h2 = hash12(floor(vec2(abs(n.x) > .5 ? h.y : h.x, z) / 2.6) + 3.); col = skyPane(skyL(vec3(r2.xy, abs(r2.z) + .03), 3.)) * (.09 + .5 * pow(1. - abs(dot(R, n)), 4.)) * smoothstep(-.1, .45, r2.z) + (.012 + .03 * h2 * h2) * INTERIOR + (h2 < LITFRAC * .8 ? vec3(1., .80, .52) * ROOMS * (1. - .5 * uHour.w * sat(LAMPS * 20.)) * .035 : vec3(0)); } float od = uFog.x * t; col = mix(col, sky, 1. - exp(-od));
    } else col = sky * smoothstep(-.10, .02, R.z + .02);
#if TIER > 1
    if (gLeafy && ca + cb > 0. && cover < 50. && (!hit || ca < t)) {
        float at; vec4 c = picTree(own, P, R, max(ca, 1.) / rh, min(cb, hit ? t : cb) / rh + .5, (dist + ca / rh) * 1.4 / PIXH, at); if (c.a > .004) { vec3 X = P + R * at, n = -vec3(e, 0.); vec3 E = giE(giFetch(X), normalize(n + vec3(0, 0, .6))); float nl = .5 + .5 * dot(n, uSunDir.xyz); if (sunny(X, vec3(0))) E += uSunCol.rgb * nl * .5 / PI; col = col * (1. - c.a) + c.rgb * E; }
    }
#endif
    if (tau > 0. && !gLeafy) {      // the haze of a bare crown breaks up into boughs and twigs
        float c = 1. - exp(-tau * mix(1., 5., SEASON)), az = atan(e.y, e.x) * tb, el = s * tb; vec2 b = vec2(az, el * .8); vec2 wv = vec2(vnoise(b * .55), vnoise(b * .55 + 17.)) * 2.2; float px = (dist + tb) * 1.4 / PIXH + gWide * tb, D = exp2(.5 * floor(2. * log2(max(tb, 1.)))), br = boughs(vec2(atan(e.y, e.x), s) * D, D, px); br = mix(br, .42, sat(px * 4.)); { float gap = smoothstep(.30, .52, vnoise(b * 1.3 + wv + 5.) * .45 + vnoise(b * 4.1 + wv * 2.) * .33 + vnoise(b * 13. + 7.) * .22); br = mix(br, mix(gap, .62, sat(px * 2.)), SEASON * .85); }      /* a crown in leaf is clumps with sky and walls between them, not a green veil */
        vec3 X = P + R * (tb / rh), E = giE(giFetch(X), normalize(vec3(-e * .7, .7))); float fine = sat(px * 9.), spot = mix(smoothstep(.34, .70, vnoise(b * 2.4 + wv) * .40 + vnoise(b * 6.3 + 3.) * .32 + mix(vnoise(b * 19. + wv * 3.), .5, fine) * .28), .40, sat(px * 3.));      // what the sun does not reach in a crown and what it does stand in clear spots beside each other
        if (sunny(X, vec3(0))) E += uSunCol.rgb * mix(.35, .30 + .55 * sat(.5 - .5 * dot(e, uSunDir.xy)), SEASON) * spot * mix(1., .75, SEASON) / PI;      // in full leaf the crowns opposite are the brightest thing a shaded front mirrors (September film, 1440 to 1448)
        col = mix(col, mix(vec3(.085, .075, .07), mix(vec3(.062, .084, .030), vec3(.16, .09, .025), sat(uYear.z)), SEASON) * E, sat(c * 1.55 * br));
    }
    if (cover > 3.) col = mix(col, vec3(.16, .15, .14) * giE(giFetch(P + N * 1.2), N), cover > 50. ? 1. : .72 * smoothstep(3., 6., cover));      // ceiling and columns take most of the sky from the panes under a portico
    if (P.x > -64. && P.x < -46. && P.y > -202. && P.y < -195. && P.z < 45.5) col *= .42;      // Lerner's doors under their lintel give back less than half as much (sept 198)
    far = t; return col;
}
