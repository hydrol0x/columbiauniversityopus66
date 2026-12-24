// Rooms behind glass (interior mapping) and distant procedural facades.
vec4 nrm(vec3 c) { vec4 t = texture(uNrm, c); return vec4(t.a, t.g, t.r, 1.); }   // stored as (rough, ny, rough, nx)
vec4 nrmL(vec3 c, float l) { vec4 t = textureLod(uNrm, c, l); return vec4(t.a, t.g, t.r, 1.); }
vec4 nrmG(vec3 c, vec2 gx, vec2 gy) { vec4 t = textureGrad(uNrm, c, gx, gy); return vec4(t.a, t.g, t.r, 1.); }
// The brick of the bond under st: column (two to a pair), course.
vec2 brickId(vec2 st, vec2 bond) { float kd = floor(bond.y * .01), r = floor(st.y * (bond.y - kd * 100.)), x = st.x * bond.x - .5 * mod(r, 2.), c = floor(x); return vec2(c * 2. + (kd < 1.5 ? step(.6667, x - c) : kd > 2.5 && mod(r, 6.) > 4.5 ? step(.5, x - c) : 0.), r); }
// How a brick was set: back from the line of the wall (0 to 1), and leaning a little about both axes (-.5 to .5)
vec3 brickSet(vec2 id) { return vec3(hash12(id + 43.1), hash22(id + 19.7) - .5); }
// Relief of brickwork, all as shares of the depth of the joint or in radians
const float BK_DEPTH = 1., BK_BACK = .30, BK_TILT = .035, BK_SKY = 1.;
// Height of the sheet at q; single bricks lie back from the line of the wall. bw: the bond, and how far this pixel's face was moved on the sheet
float relief(vec2 q, float layer, float lod, vec4 bw) { float h = textureLod(uAlb, vec3(q, layer), lod).a; return bw.x > 0. && BK_BACK > 0. ? h * (1. - BK_BACK * brickSet(brickId(q - bw.zw, bw.xy)).x) : h; }
// How much of an overcast sky a point in a joint still sees. The brick above hides the high sky, which is the brightest: mortar is dark along its upper edge and light along the lower one.
// deep: metres from the mortar to the face, inv: sheet per metre
float jointSky(vec2 q, float h, float layer, float lod, vec4 bw, float deep, float inv) {
    const vec4 y = vec4(.0012, .003, .006, .010); float u = 0., d = 0., side = 0.; for (int i = 0; i < 4; i++) u = max(u, (relief(q + vec2(0., y[i] * inv), layer, lod, bw) - h) * deep / y[i]);
    for (int i = 1; i < 3; i++) d = max(d, (relief(q - vec2(0., y[i] * inv), layer, lod, bw) - h) * deep / y[i]);
    for (int k = -1; k < 2; k += 2) { float s = max(relief(q + vec2(float(k) * .0025 * inv, 0.), layer, lod, bw) - h, (relief(q + vec2(float(k) * .006 * inv, 0.), layer, lod, bw) - h) * .417) * deep / .0025; side += .5 / sqrt(1. + max(s, 0.) * max(s, 0.)); }
    float cu = u / sqrt(1. + u * u), cd = d / sqrt(1. + d * d); return ((atan(1., u) * .5 + cu * sqrt(1. - cu * cu) * .5 + .6667 * (1. - cu * cu * cu)) / 1.4521 * .8 + (atan(1., d) + cd * sqrt(1. - cd * cd)) / 1.5708 * .2) * side;
}
// Brickwork (kBond in world.cpp): every brick of a wall takes its face from some other brick of the sheet that sits the same way in the bond.
vec2 brickPick(vec2 st, vec2 gx, vec2 gy, vec2 bond, out float tone, out vec2 id) {
    tone = 0.; id = vec2(0.); if (bond.x <= 0.) return vec2(0.); float kd = floor(bond.y * .01), C = bond.y - kd * 100., r = floor(st.y * C), x = st.x * bond.x - .5 * mod(r, 2.), c = floor(x), f = x - c, part = kd < 1.5 ? step(.6667, f) : kd > 2.5 && mod(r, 6.) > 4.5 ? step(.5, f) : 0.;
    id = vec2(c * 2. + part, r); vec2 h = hash22(id + 31.7); float dr = kd > 2.5 ? floor(h.y * C / 6.) * 6. : floor(h.y * C); tone = (hash12(id + 7.3) - .5) * smoothstep(1.2, 3., 1. / (C * max(length(gx), length(gy)) + 1e-6));
    return vec2((floor(h.x * bond.x) + .5 * mod(dr, 2.)) / bond.x, dr / C);
}
// Two bricks inside one quad of pixels come from far parts of the sheet. llvmpipe measures anisotropy from that jump, whatever gradients it is handed, and returns the mean
// of the sheet: dark dashes down the middle of the joints. Such quads read one plain level, both here and on real hardware. -1: no seam.
float seamLod(vec2 id, vec2 gx, vec2 gy) { return fwidth(id.x) + fwidth(id.y) > 0. ? max(0., .25 * log2(max(dot(gx, gx) * dot(gy, gy), 1e-24)) + log2(float(textureSize(uAlb, 0).x))) : -1.; }
// What no sheet can hold: bricks of one firing lie in loose clusters, darker and greyer or lighter; here and there a mended patch in newer brick; faint white
// blooms where lime comes out of the joints and spreads over the brick below. q: metres on the wall, id: the brick, gloss: roughness of the sheet (mortar is the roughest), amt: how mixed the firing is
void brickWear(vec2 q, vec2 id, float tone, float gloss, float amt, float dist, inout vec3 alb) {
    float z = vnoise(id * vec2(.05, .13) + 3.) * .6 + vnoise(id * vec2(.17, .41) + 11.) * .4, face = 1. - smoothstep(.82, .92, gloss), k = smoothstep(.56, .80, z + tone * .45) * amt * face; alb = mix(alb, vec3(dot(alb, vec3(.35, .5, .15))) * vec3(1.0, .74, .80), k * .40); alb *= 1. + tone * .18 - (z - .48) * .24 * amt;
    float nf = smoothstep(90., 55., dist); if (nf > 0.) {
        const vec2 cs = vec2(34., 19.); vec2 rc = floor(id / cs), h = hash22(rc + 57.), g = hash22(rc + 91.); if (h.x < .07) { vec2 d = abs(id + .5 - (rc + mix(vec2(.3), vec2(.7), g)) * cs) - vec2(3. + 6. * g.y, 1.5 + 3. * h.y); if (max(d.x, d.y) < 0.) alb *= mix(vec3(1.), h.y < .6 ? mix(vec3(1.), vec3(1.20, 1.10, 1.02), face) : vec3(.86, .87, .89), nf); }
        float w = smoothstep(.45, .85, vnoise(q * vec2(7., 4.) + 5.) * .45 + vnoise(q * vec2(23., 13.)) * .35 + vnoise(q * vec2(71., 47.)) * .2) * smoothstep(.62, .92, vnoise(q * vec2(.33, .55) + 17.)); alb = mix(alb, vec3(.40, .375, .36), w * mix(.20, .10, face) * nf);
    }
}
// The schist sheet (rubble in tools/cook_walls.py) is four strips that close on all sides: every row of a wall is shifted by its own amount and strings them together in another order.
vec2 rubblePick(vec2 st) { float r = floor(st.y * 4.); vec2 h = hash22(vec2(r, 7.)); float b = mod(floor(h.y * 4.) + floor(st.x + h.x) * (fract(h.y * 37.) < .5 ? 1. : 3.), 4.); return vec2(h.x, (b - r) * .25); }
vec3 lampTint(float s) { return s < .55 ? vec3(1., .79, .48) : s < .85 ? vec3(1., .89, .66) : vec3(.90, .96, .92); }
vec3 dayTint() { return mix(vec3(.60, .87, 1.22), vec3(.95, 1., 1.05), smoothstep(1.1, 1.6, INTERIOR)); }      // little daylight left: blue hour
// how much of a stripe |x| < w a pixel of width e sees
float cov(float x, float w, float e) { return clamp((w - abs(x)) / e + .5, 0., 1.) * min(1., 2. * w / e); }
bool gHome = false;      // the window belongs to a flat or a student's room: no tubes and no ceiling grid, one small warm lamp
// A room behind glass, followed along the ray (interior mapping). o: where the ray enters, x along the wall and z above the floor; d: its direction, y into the room; S: width, depth, height.
// kind 0: office or classroom; 1: library, stacks under one long strip of light; 2: studio or lounge under a dark open ceiling, windows on its far side; 3: bright lobby.
// 4: plain seminar room, yellow plaster, thin strips of light in the ceiling (Philosophy Hall, 936-976)
// sill: height of the sill, things stand on it (negative: none); lamp: light of the lamps; dist: how far the pane is
vec3 roomBehind(vec3 o, vec3 d, vec3 S, float seed, int kind, float sill, vec3 lamp, float dist) {
    o = clamp(o, vec3(.02, 0., .02), S - .02); d.y = max(d.y, .02); vec3 ad = max(abs(d), vec3(1e-4)); float tx = (d.x > 0. ? S.x - o.x : o.x) / ad.x, ty = S.y / d.y, tz = (d.z > 0. ? S.z - o.z : o.z) / ad.z, t = min(ty, min(tx, tz)), px = 1.1 / PIXH; int side = ty <= min(tx, tz) ? 0 : tz <= tx ? 1 : 2;      // which wall the ray meets (comparing t itself is not safe: the same sum may round twice)
    float r1 = hash11(seed * 3.7), r2 = hash11(seed * 5.9), r3 = hash11(seed * 9.1), r4 = hash11(seed * 2.9), r5 = hash11(seed * 7.7), L = .8, e; bool swap = kind == 2 || (kind == 0 && r4 > .8), hang = kind == 1 || kind == 2 || (kind == 0 && r5 > .5 && !gHome), hit = false; vec3 c = vec3(0), glow = vec3(0), h; bool law = kind == 3 && abs(seed - 6.) < .01;      // the lounge of the Law School: gold walls, red chairs, no desks
    for (int k = dist < 150. ? 0 : 3; k < 3; k++) {                                         // what stands in the room, cut out of three planes: things on the sill, then two rows of desks with screens, chairs, cabinets, plants
        if (k == 0 && sill < 0.) continue; float y = k == 0 ? .16 : k == 1 ? 1.1 + .7 * r2 : S.y * (.5 + .2 * r4), s = y / d.y; if (s >= t) break; float z = o.z + d.z * s; if (z > (kind == 1 ? 2.8 : 1.95) || z < 0.) continue;
        float x = o.x + d.x * s, w = k == 0 ? .31 : k == 1 ? .82 : 1.05, i = floor(x / w), f = x - (i + .5) * w, r = hash12(vec2(i * 1.7 + float(k) * 31., seed)), g = hash12(vec2(i + 7., seed * 1.3)), a = 0.; e = px * (dist + s); vec3 q = vec3(0);
        if (k == 0) { if (r < .62) continue; z -= sill; a = step(z, .08 + .26 * g * g) * step(abs(f), .06 + .10 * hash12(vec2(i, seed + 2.))); q = g < .5 ? vec3(.05, .045, .04) : g < .75 ? vec3(.30, .28, .24) : vec3(.16, .10, .07); }
        else if (r < .24 || (gHome && r < .52 && (k == 1 || g < .5)) || (kind == 4 && r < .70)) continue;
        else if (kind == 3 && r < .55) { if (r > .36) continue; a = step(z, 1.72) * max(step(abs(f), .02), step(.02, abs(f)) * step(1.38, z) * step(abs(f), .19 - .22 * (z - 1.38))); q = vec3(.05, .04, .03); if (a > .5 && z > 1.38) glow = lamp * .30; }      // standard lamps in a lobby
        else if (kind == 1) { if (r > .32) continue; a = step(abs(f), .39) * step(z, 2.0 + .2 * g); q = vec3(.34, .22, .10); }      // carrels of pale oak in the law library (1080)
        else if (r < .52 && !law) { a = step(z, .75); q = z > .70 ? vec3(.42, .31, .19) : mix(vec3(.035), vec3(.12, .10, .08), step(.45, g) * step(.3, abs(f))); float x1 = f - .1 * (g - .5); if (cov(x1, .25, e) * cov(z - 1.02, .17, e) > .5) { a = 1.; q = vec3(.03); if (g > .6) glow = (lamp * .05 + .010 * INTERIOR) * vec3(.5, .75, 1.1) * cov(x1, .22, e) * cov(z - 1.02, .14, e); } }
        else if (r < .76) { vec2 c2 = vec2(f / .23, (z - .72) / .26); c2 *= c2; a = max(step(dot(c2, c2), 1.), step(z, .47) * step(abs(abs(f) - .19), .02)); q = law ? vec3(.26, .022, .045) : g < .62 ? vec3(.06, .055, .055) : g < .74 ? vec3(.17, .045, .035) : g < .84 ? vec3(.05, .10, .065) : vec3(.08, .10, .15); q *= .65 + .7 * sat((z - .45) * 2.2); }
        else if (r < .92) { a = step(z, .9 + .9 * g) * step(abs(f), w * .46); q = mix(vec3(.24, .17, .11), vec3(.22, .22, .21), step(.5, g)) * (.6 + .4 * step(.05, fract(z / .38))); }
        else { vec2 c2 = vec2(f, z - .66); float an = atan(c2.x, c2.y + .12), l1 = abs(sin(an * 7.5 + g * 9. + c2.y * c2.x * 3.)), l2 = abs(sin(an * 12.7 + g * 23.)), rr = length(c2 * vec2(2.1, 1.)) / (.60 + .35 * g); a = step(.55, z) * max(step(rr, .15 + .85 * l1) * step(rr * .8 + .1, l1), step(rr, .10 + .65 * l2) * step(rr * .9, l2)); q = vec3(.040, .068, .026) * (.25 + 1.2 * max(l1 * l1, l2 * l2) * (.4 + rr)); if (z < .62 && abs(f) < .13 + .06 * z) { a = 1.; q = vec3(.20, .15, .12) * (1. - 3. * abs(f)); } }
        if (a > .5) { hit = true; c = q * (1. - .5 * abs(f) / w); t = s; L = k == 0 ? .35 : .30 + .45 * z; break; }
    }
    h = vec3(o.x, 0., o.z) + d * t; e = px * (dist + t); vec2 gp = swap ? vec2(2.7, 2.4) : vec2(3.0, 2.3); float zl = S.z - (kind == 1 ? .25 : .55);      // gp: spacing of the lamps along and into the room, zl: how high they hang
    if (!hit) {
        float ez = min(h.z, S.z - h.z), ex = min(h.x, S.x - h.x), ey = S.y - h.y, dk = 1. - .30 * exp(-ez * 3.); vec3 wall = kind == 4 ? vec3(.68, .60, .30) : kind == 2 ? vec3(.34, .29, .20) : law ? vec3(.62, .44, .20) : kind == 3 ? vec3(.74, .62, .44) : mix(mix(vec3(.60, .54, .43), vec3(.66, .65, .60), r1), vec3(.38, .26, .17), step(.8, r2));
        if (side == 0) {                                                  // back wall: shelves, a door, a board; windows on the far side of the studio
            c = wall; float u = h.x; L = (.50 + .62 * smoothstep(.15, .8, h.z / S.z)) * (dk - .30 * exp(-ex * 2.5));
            if (kind == 1 || (kind == 0 && r3 < (gHome ? .18 : .45))) {                   // shelves: boards, uprights, books of uneven height
                float zt = kind == 1 ? 2.25 : 2.1, sh = zt / 6., row = floor(h.z / sh), fz = h.z - row * sh, bay = floor(u / .92), near = sat(1.6 - e * 30.); vec2 bk = vec2(floor(u / .034), row + seed); float bh = hash12(bk);
                if (h.z < zt) { vec3 book = mix(vec3(.20, .13, .09), mix(vec3(.10, .07, .06), bh > .8 ? vec3(.44, .36, .26) : bh > .6 ? vec3(.12, .15, .17) : vec3(.34, .17, .10), hash12(bk + 3.)), near); float top = sh * mix(.72, .62 + .24 * bh, near); c = mix(vec3(.045, .032, .024), book, cov(fz - top * .5, top * .5, e) * step(hash12(vec2(bay, row * 3.1 + seed)), .88)); c = mix(c, vec3(.26, .17, .10), max(cov(fz, .02, e), cov(u - bay * .92, .025, e))); L *= kind == 1 ? 1.25 : .72; if (kind == 1) c = mix(vec3(dot(c, vec3(.4, .4, .2))), c, .6) * vec3(1.9, 1.75, 1.45); }
                else if (kind == 1) { float w = smoothstep(2.3, 2.45, h.z); c = mix(c, vec3(.74, .62, .36), w); L += w * 3.6 * exp(-abs(h.z - 2.95) * 2.) * (.55 + .9 * vnoise(vec2(u * .23 + seed, 3.))); }      // the wall over the stacks is washed by a strip
            } else if (kind == 0 && r3 < .7) { float x = u - S.x * (.2 + .5 * r1); c = mix(c, vec3(.20, .12, .07), cov(x, .48, e) * step(h.z, 2.1)); c = mix(c, vec3(.45, .42, .34), cov(x - .15, .12, e) * cov(h.z - 1.5, .4, e)); }
            else if (gHome) c = mix(c, mix(vec3(.10, .13, .20), vec3(.45, .30, .14), r5), cov(u - S.x * .5, .28 + .3 * r1, e) * cov(h.z - 1.6, .36, e));
            else if (kind == 0) c = mix(c, r2 < .4 ? vec3(.74, .75, .73) : vec3(.05, .09, .07), cov(u - S.x * .5, S.x * .28, e) * cov(h.z - 1.55, .6, e));
            else if (kind == 2) { float k = floor(u / 2.6), x = u - (k + .5) * 2.6, w = cov(x, .78, e) * cov(h.z - 1.95, .85, e) * step(.35, hash12(vec2(k, seed))); w *= 1. - .8 * max(cov(h.z - 1.7, .04, e), cov(x, .04, e)); glow += INTERIOR * w * vec3(.20, .26, .26); c = mix(c, vec3(.10, .085, .065), step(h.z, 1.05)); }
            else if (kind == 4) { L *= .75 + .5 * vnoise(vec2(u * .45, h.z * .5)); c = mix(c, vec3(.045, .038, .032), cov(fract(u / 5.3 + .35) * 5.3 - 2.6, .55, e) * step(h.z, 1.15)); }
            else { c = mix(c, vec3(.13, .08, .05), max(cov(fract(u / 2.35 + r1) * 2.35 - 1.1, .52, e) * step(h.z, 2.5), .75 * step(h.z, .95))); L *= 1.5; }      // openings and dark panelling between lit pieces of wall
        } else if (side == 1 && d.z < 0.) { c = kind == 2 ? vec3(.30, .23, .11) : kind == 3 ? vec3(.30, .26, .21) : mix(vec3(.115, .085, .062), vec3(.20, .18, .155), r4); L = .95 * (1. - .4 * exp(-ex * 2.) - .4 * exp(-ey * 2.)); vec2 w2 = h.yy - vec2(1.1 + .7 * r2, S.y * (.5 + .2 * r4)); w2 = exp(-w2 * w2 * 5.); float tl = max(cov(fract(h.x / .6) * .6 - .3, .004, e), cov(fract(h.y / .6) * .6 - .3, .004, e)); L *= (1. - .5 * (w2.x + w2.y) * (.6 + .6 * vnoise(h.xy * 1.6 + seed))) * (.86 + .28 * vnoise(h.xy * 2.7)) * (1. - .22 * tl); }      // floor: tiles, worn, darker round the furniture
        else if (side == 1) {                                             // ceiling: panels of light set into it, or lit from the tubes hung under it
            c = kind == 4 ? vec3(.62, .57, .31) : kind == 2 ? vec3(.27, .22, .14) : kind == 1 ? vec3(.60, .52, .36) : vec3(.72, .70, .64); vec2 q = (fract(h.xy / gp + vec2(r1, .35)) - .5) * gp; L = (hang ? .75 : .42) * (1. - .3 * exp(-ex * 2.) - .3 * exp(-ey * 2.));
            if (hang) { float g = swap ? q.x : q.y; L *= .62 + .75 * exp(-g * g * 5.); } else if (kind == 3) { vec2 k3 = (fract(h.xy / 1.5) - .5) * 1.5; glow += lamp * cov(length(k3), .08, e) * .9; L = .8; }
            else if (kind == 4) { L = .62 * (1. - .2 * exp(-ey * 2.)); glow += lamp * cov(q.x, .045, e) * cov(q.y, .85, e) * 1.6; }
            else if (!gHome) { glow += lamp * cov(q.x, .60, e) * cov(q.y, .30, e) * .62; c *= 1. - .22 * max(cov(fract(h.x / .6) * .6 - .3, .008, e), cov(fract(h.y / .6) * .6 - .3, .008, e)); }
            if (kind == 2) { float y = fract(h.y / 3.7) * 3.7 - 1.85; c *= mix(1., .55 + .9 * smoothstep(-.35, .35, y), cov(y, .33, e)) * (1. - .5 * cov(fract(h.x / 2.7 + .4) * 2.7 - 1.35, .06, e)); }      // ducts and pipes
        } else { c = wall * .92; L = (.90 + .2 * vnoise(h.yz * 1.1 + seed)) * (.50 + .55 * smoothstep(.1, .85, h.z / S.z)) * (dk - .30 * exp(-ey * 2.5)); if (kind == 0 && r3 > .3) c = mix(c, mix(vec3(.10, .13, .20), vec3(.45, .30, .14), r5), cov(h.y - 1.9, .32, e) * cov(h.z - 1.6, .42, e)); }
    }
    if (gHome) {      // under the ceiling in the middle of the room, or a standard lamp in a far corner
        vec3 lp = r5 < .55 ? vec3(S.x * (.4 + .2 * r1), S.y * .5, S.z - .32) : vec3(S.x * (r1 < .5 ? .14 : .86), S.y * .82, 1.45), v = lp - o; float s = dot(v, d) / dot(d, d), q2 = dot(h - lp, h - lp); L *= .22 + 1.9 / (1. + q2 * .9); if (s > 0. && s < t + .1) { float r = length(o + d * s - lp); glow += lamp * (cov(r, .15, px * (dist + s)) * .85 + .012 * exp(-r * 2.5)); }
    }
    if (kind == 3) L *= .45 + 1.1 * vnoise(vec2(h.x * .33 + seed, h.y * .4 + h.z * .15));      // pools of light
    if (hang && d.z * (zl - o.z) > 0.) { float s = (zl - o.z) / d.z; if (s < t) {      // broken rows of tubes hung below the ceiling
        vec2 g = (vec2(o.x, 0.) + d.xy * s) / gp + vec2(r1, .35), k = floor(g), q = (g - k - .5) * gp; if (swap) q = q.yx; float on = step(hash12(k + seed), .86); if (kind == 1) { q.x = 0.; on = 1.; } if (kind == 2) on *= .7; float ew = px * (dist + s) * max(1., length(d.xy) / ad.z * .5); glow += lamp * cov(q.x, swap ? .62 : 1.15, ew) * cov(q.y, .055, ew) * on * (kind == 1 ? .42 : 1.25); } }
    vec3 day = INTERIOR * (.042 * exp(-h.y * .6) * (h.z > S.z - .02 ? .5 : 1.) + .030) * (kind == 0 ? .35 + 1.3 * hash11(seed * 12.3) : 1.) * dayTint(); return c * (day + lamp * .024 * L) + glow;
}
#ifdef INST
// Shops (src/shops.cpp). what: 0 goods on shelves, 1 food, 2 tables and a bar, 3 empty, 4 a counter under a board of prices, 5 clothes, 6 bank, 7 books, 8 bottles, 9 pharmacy, 10 hardware, 11 flowers. o, d, S as in roomBehind
vec3 wares(vec2 c, int what) {
    float h = hash12(c), g = hash12(c + 17.3); if (what == 5) return h < .4 ? vec3(.07, .08, .10) : h < .6 ? vec3(.62, .62, .60) : h < .8 ? vec3(.12, .20, .36) : vec3(.40, .10, .12);
    if (what == 8) return mix(h < .5 ? vec3(.035, .06, .03) : h < .8 ? vec3(.07, .03, .025) : vec3(.34, .30, .16), vec3(.05), g * .4);
    if (what == 9) return (h < .55 ? vec3(.66, .67, .66) : h < .70 ? vec3(.36, .48, .60) : h < .82 ? vec3(.62, .42, .44) : h < .92 ? vec3(.40, .56, .48) : vec3(.60, .52, .30)) * (.7 + .4 * g);
    if (what == 10) return (h < .35 ? vec3(.24, .24, .25) : h < .60 ? vec3(.44, .43, .40) : h < .72 ? vec3(.48, .36, .08) : h < .82 ? vec3(.36, .07, .05) : h < .90 ? vec3(.09, .17, .32) : vec3(.30, .20, .12)) * (.6 + .6 * g);
    if (what == 11) return (h < .62 ? vec3(.10, .22, .07) : h < .76 ? vec3(.62, .30, .38) : h < .88 ? vec3(.66, .64, .56) : vec3(.60, .44, .08)) * (.5 + .7 * g);
    if (what == 7) { vec3 b = h < .30 ? vec3(.10, .10, .12) : h < .50 ? vec3(.58, .55, .48) : h < .64 ? vec3(.30, .09, .07) : h < .78 ? vec3(.10, .16, .26) : h < .88 ? vec3(.13, .20, .13) : vec3(.46, .32, .16); return b * (.6 + .7 * g); }
    vec3 q = h < .40 ? vec3(.62, .60, .55) : h < .50 ? vec3(.44, .09, .07) : h < .62 ? vec3(.58, .43, .16) : h < .72 ? vec3(.12, .22, .40) : h < .84 ? vec3(.16, .30, .15) : vec3(.34, .24, .16); return q * (.65 + .6 * g);
}
vec3 shopRoom(vec3 o, vec3 d, vec3 S, float seed, int what, vec3 lamp, float dist) {
    o = clamp(o, vec3(.02, 0., .02), S - .02); d.y = max(d.y, .02); vec3 ad = max(abs(d), vec3(1e-4)); float tx = (d.x > 0. ? S.x - o.x : o.x) / ad.x, ty = S.y / d.y, tz = (d.z > 0. ? S.z - o.z : o.z) / ad.z, t = min(ty, min(tx, tz)), px = 1.1 / PIXH, L = .8, e; int side = ty <= min(tx, tz) ? 0 : tz <= tx ? 1 : 2; bool hit = false; vec3 c = vec3(0), glow = vec3(0);
    for (int k = dist < 160. && what != 3 ? 0 : 3; k < 3; k++) {      // the display behind the pane, then two rows of racks, or tables
        float y = k == 0 ? .42 : k == 1 ? S.y * .30 : S.y * .62, s = y / d.y; if (s >= t) break; float z = o.z + d.z * s, x = o.x + d.x * s; if (z < 0. || z > 2.6) continue;
        float w = k == 0 ? .52 : what == 2 ? 1.45 : 2.2, i = floor(x / w), f = x - (i + .5) * w, r = hash12(vec2(i * 1.7 + float(k) * 31., seed * 91.)), g = hash12(vec2(i + 7., seed * 53.)), a = 0.; vec3 q = vec3(0); e = px * (dist + s);
        if (what == 2) {      // lamps on cords, tables with chairs
            vec2 b = vec2(f, z - 2.15); float rr = length(b); if (r > .35) glow += lamp * (smoothstep(.085, .06, rr) * .55 + .010 * exp(-rr * 5.));
            a = max(step(abs(z - .74), .03) * step(abs(f), .42), max(step(abs(f), .03) * step(z, .74), step(abs(abs(f) - .52), .16) * step(z, .92) * step(.1, abs(z - .62)))); if (k == 0 && g < .3) a = 0.; q = mix(vec3(.10, .055, .03), vec3(.03), step(.44, abs(f))); }
        else if (k == 0) { if (r < (what == 4 || what == 6 ? .72 : .18)) continue; float top = what == 5 ? (g < .55 ? 1.72 : .8) : .34 + .95 * r * g + .1; if (what == 5 && g < .55) { float zz = z - .25, sh = zz < .75 ? .10 : zz < 1.25 ? .19 - .10 * abs(zz - 1.1) : zz < 1.32 ? .05 : .085; a = step(abs(f), sh) * step(.0, zz) * step(z, top); q = zz > 1.25 ? vec3(.55, .52, .48) : wares(vec2(i, zz < .75 ? 1. : 2.) + seed, 5); } else { a = step(z, top) * step(abs(f), .23); q = z < .24 ? vec3(.50, .49, .46) : wares(vec2(i, floor(z / (.16 + .1 * g))) + seed, what); } }
        else if (what == 4 || what == 6) { if (k == 1 && r < .55) continue; a = k == 1 ? max(step(abs(z - .74), .03) * step(abs(f), .36), step(abs(abs(f) - .5), .15) * step(z, .88)) : step(z, 1.08); q = k == 1 ? vec3(.14, .09, .06) : mix(vec3(.22, .15, .10), vec3(.55, .54, .50), step(1.02, z)); }
        else { if (r < .16) continue; a = step(abs(f), .92) * step(z, 1.42); float row = floor(z / .34), fz = z - row * .34, near = sat(1.6 - e * 14.); q = mix(vec3(.30, .24, .18), mix(wares(vec2(floor(f / .29) + i * 40., row + seed * 9.), what), vec3(.34, .31, .27), .30) * (.8 + .4 * hash12(vec2(floor(f / .097), row))), near); q = mix(q, vec3(.10), max(step(.16 + .14 * hash12(vec2(floor(f / .29) + i * 9., row)), fz), step(.45, abs(fract(f / .097) - .5)) * .6) * near * .85); q = mix(q, vec3(.60), step(abs(fz - .32), .02) * near); }
        if (a > .5) { hit = true; c = q; t = s; L = .42 + .30 * z + (k == 0 ? .1 : 0.); break; }
    }
    vec3 h = vec3(o.x, 0., o.z) + d * t; e = px * (dist + t); bool shelf = what < 2 || what == 5 || what > 6;
    if (!hit) {
        vec3 wall = what == 2 ? mix(vec3(.16, .09, .06), vec3(.20, .19, .17), hash11(seed * 31.)) : what == 3 ? vec3(.42) : mix(mix(vec3(.66, .65, .60), vec3(.60, .52, .42), hash11(seed * 23.)), vec3(.50, .55, .55), step(.7, hash11(seed * 47.)) * .7);
        if (side != 1) { float u = side == 0 ? h.x : h.y; c = wall; L = .55 + .5 * smoothstep(.2, .85, h.z / S.z); L *= 1. - .35 * exp(-min(S.y - h.y + (side == 0 ? 9. : 0.), min(h.z, S.z - h.z)) * 3.);
            if (shelf && h.z < 2.15) { float row = floor(h.z / .36), fz = h.z - row * .36, near = sat(1.6 - e * 13.); float ww = what == 7 ? .05 : what == 8 ? .085 : mix(.075, .16, hash12(vec2(row, seed * 77.))), id = floor(u / ww), run = what == 7 ? id : floor(id / (2. + floor(3. * hash12(vec2(row, seed * 41.))))), hg = what == 8 ? .29 : .15 + .15 * hash12(vec2(run, row * 3. + seed)); vec3 q = mix(vec3(.38, .35, .30), mix(wares(vec2(run, row + seed * 7. + float(side)), what), vec3(.36, .33, .28), what > 6 && what < 9 ? .06 : .30) * (.8 + .4 * hash12(vec2(id, row))), near); if (what == 8) q = mix(q, vec3(.52, .48, .38), step(abs(fz - .13), .045) * near * step(.3, hash12(vec2(run, row + 5.))));      /* facings: the same thing several times over */ q = mix(q, vec3(.16, .145, .13), max(step(hg, fz), step(.45, abs(fract(u / ww) - .5)) * .7) * near * .85); c = mix(q, vec3(.58), step(fz, .025) * near); c *= .55 + .45 * step(.05, abs(fract(u / 1.2) - .5)); }
            else if (side == 0 && what == 4) { float b = step(abs(h.z - 2.35), .36) * step(.05, abs(fract(u / 1.25) - .5)); float ln = step(.45, fract((h.z - 2.) * 9.)) * step(hash12(vec2(floor(u / .18), floor(h.z * 9.))), .7) * sat(1.6 - e * 20.); glow += b * lamp * .016 * mix(vec3(.9, .85, .72), vec3(.10), ln * .7); c = mix(c, vec3(.06), b); }
            else if (side == 0 && what == 2) { float sh = step(h.z, 2.1) * step(1.1, h.z), n = hash12(vec2(floor(u / .09), floor(h.z / .4) + seed)); c = mix(c, mix(vec3(.30, .20, .09), vec3(.08, .16, .10), n) * step(fract(h.z / .4), .4 + .4 * n), sh * sat(1.5 - e * 12.) * .8); L *= 1. + sh; c = mix(c, vec3(.08, .045, .03), step(h.z, 1.05)); }
            else if (side == 0) c = mix(c, vec3(.20, .16, .12), step(abs(u - S.x * .7), .45) * step(h.z, 2.05)); }
        else if (d.z > 0.) { c = what == 2 ? vec3(.10, .09, .085) : vec3(.60, .60, .58); L = .62; if (what != 2 && what != 3) { vec2 q = vec2(abs(fract(h.x / 2.4 + .25) - .5) * 2.4, abs(fract(h.y / 2.0) - .5) * 2.0); float on = cov(q.x, .10, e) * cov(q.y, .62, e); glow += lamp * .11 * on; c *= .8 + .2 * step(.02, abs(fract(h.x / .6) - .5)); } }
        else { c = what == 2 ? vec3(.14, .09, .06) : mix(vec3(.40, .38, .34), vec3(.34, .33, .30), step(.5, fract(floor(h.x / .3) * .5 + floor(h.y / .3) * .5)) * sat(1.5 - e * 5.)); L = .60 - .35 * exp(-h.y * 1.2); }
    }
    return c * (INTERIOR * dayTint() * (.075 * exp(-h.y * .8) + .016) + lamp * .030 * L) + glow;
}
#endif
vec3 interiorRoom(vec2 p, vec2 size, vec3 d, float seed, float lit, float dist) { return roomBehind(vec3(p.x, 0., p.y), d, vec3(size.x, 3.2 + 3.5 * hash11(seed * 7.13 + 1.), size.y), seed, 0, -1., (gHome ? mix(vec3(1., .70, .36), vec3(1., .82, .56), hash11(seed * 13.7)) : lampTint(hash11(seed * 13.7))) * lit, dist); }
// rooms that are more than a box behind the glass. kind 0: reading room, coffered and book-lined, two rows of hanging lamps; 1: dim panelled lobby with one globe; 2: the same, brightly lit. u runs along the wall
vec3 hallRoom(vec2 p, float H, float u, vec3 d, int kind) {
    d.y = max(d.y, .02); float D = kind == 0 ? 11. : 6., ty = D / d.y, tz = (d.z > 0. ? H - p.y : -p.y) / (abs(d.z) < 1e-4 ? 1e-4 : d.z), t = min(ty, tz); vec3 h = vec3(u, 0., p.y) + d * t; vec3 c; float lum;
    if (ty <= tz) { float q = h.z / H; if (kind == 0) { vec3 bk = mix(vec3(.10, .045, .03), vec3(.30, .16, .10), hash12(vec2(floor(h.x * 14.), floor(h.z * 2.6)))); c = q < .42 ? bk * step(.1, fract(h.z * 2.6)) : vec3(.46, .27, .19) * (.75 + .25 * step(.12, abs(fract(h.x / 3.65) - .5))); } else c = vec3(.34, .19, .10) * (.6 + .4 * step(.06, abs(fract(h.x / 1.1) - .5))) * (q < .3 ? .6 : 1.); lum = .75; }
    else if (d.z > 0.) { vec2 q = abs(fract(vec2(h.x / 3.65, h.y / 2.75)) - .5); float beam = smoothstep(.36, .39, max(q.x, q.y)); c = mix(vec3(.56, .36, .29), vec3(.34, .19, .14), beam); lum = mix(.10, 1.15, smoothstep(.4, 5., h.y)); }
    else { c = vec3(.17, .10, .07); lum = .8; }
    vec3 glow = vec3(0); for (int k = 0; k < (kind == 0 ? 2 : 1); k++) { float y = kind > 0 ? 1.6 : k == 0 ? 3.4 : 7.6, s = y / d.y; if (s < t) { vec2 g = vec2(u + d.x * s, p.y + d.z * s); if (kind == 0) { g.x = (fract(g.x / 3.65 + .27) - .5) * 3.65; g.y -= H * .60; g *= 2.3; } else g.y -= 3.45; float r = length(g); glow += vec3(1., .82, .58) * (smoothstep(.27, .22, r) * 3.2 + (kind == 0 ? .05 : kind == 1 ? .07 : .35) * exp(-r * 1.6)); } }
    float on = sat(LAMPS * 40.), dl = sat((.0134 - SWITCH) * 2500.), a = kind == 1 ? .05 : kind == 0 ? mix(.55, .16, dl) : mix(1., .14, dl); c = mix(c, vec3(dot(c, vec3(.3, .5, .2))), dl * .7); vec3 tint = kind == 2 ? vec3(1.1, .74, .28) * 1.6 : kind == 1 ? vec3(1., .84, .74) : mix(vec3(.76, .44, .27), vec3(.56, .50, .50), dl); if (uHour.w > .5 && kind != 2) { tint = mix(vec3(.58, .54, .43), vec3(.56, .50, .50), dl); c = mix(vec3(dot(c, vec3(.3, .5, .2))), c, .30); a *= .60; }      /* cream, not amber, in the photographs of the evening */ return c * lum * tint * a * (ROOMS * .068 + INTERIOR * mix(.10, .008, on)) + glow * tint * (ROOMS * .075 + INTERIOR * mix(.10, 0., on)) + (kind == 1 ? vec3(.009, .008, .007) * INTERIOR : vec3(0));      // the lobby doors also mirror some sky
}
// What a pane shows of the room behind it. The seed of a window decides (buildings look for seeds that give what the film shows, so these hashes must stay):
// 2.17: below .55 a blind (a quarter of them all the way down, the others over 6.31), above .9 curtains, between them bare; 1.93: lamps on; 4.7: how bright; 13.7: colour of the lamps; 9.1, 5.9: walls
#include "grime.glsl"
float gDirt = 0.; vec2 gWave = vec2(0);
void shadeGlass(int mat, vec3 N0, vec3 V, float dist, out vec3 alb, out float rough, out vec3 emit, out float ao) {
    vec3 T = normalize(vec3(-N0.y, N0.x, 0.) + vec3(1e-5, 0., 0.)); vec3 d = vec3(-dot(V, T), max(dot(V, N0), .02), -V.z), o, S; vec2 lp, ps; float seed, blindP = .55, sill = -1.; int kind = 0; bool big = false; ao = 1.; vec2 m = vec2(dot(vP.xy, T.xy), vP.z);
#ifdef INST
    seed = vI.z * 911. + 1.; ps = max(vI.xy * 2., vec2(.1)); lp = vec2(vL.x, vL.z) / ps + .5; big = vI.x * 2.6 > 4.6; float r = hash11(seed * 6.9); S = vec3(big ? vI.x * 2.6 : max(ps.x + .7, 3.2 + 4.8 * r), 3.2 + 3.5 * hash11(seed * 7.13 + 1.), max(3., ps.y + .9)); o = vec3(vL.x + vI.x + mix(.3, S.x - ps.x - .3, hash11(seed * 8.7)), 0., vL.z + vI.y + .6); if (!big && ps.y > 1.2) sill = .6;
    bool home = vI.w > 254.5 && vI.w < 255.5, common_ = vI.w > .5 && !home;      // 255: World::markHomes
    if (common_) { kind = int(mod(vI.w, 256.) + .5) - 1; sill = -1.; big = true; S = vec3(600., kind == 2 ? 14. : 8., floor(vI.w / 65536.) * .05); o = vec3(m.x + 300., 0., vL.z + mod(floor(vI.w / 256.), 256.) * .05); }      // panes that look into one common room, see World::commonRoom
#else
    ps = vec2(3.4, 3.9); if (IS(LITROOM)) { ps = vec2(6.6, 3.5); m.y -= 49.75; } vec2 cell = floor(m / ps); lp = m / ps - cell; seed = hash12(cell + floor(N0.xy * 7. + .5)) * 911. + 1.; blindP = .15; o = vec3(lp.x * ps.x, 0., lp.y * ps.y); S = vec3(ps.x, 3.2 + 3.5 * hash11(seed * 7.13 + 1.), ps.y);
    if (IS(LITROOM) && vP.z < 57.) { kind = abs(N0.x) > .7 && vP.y < -43.4 ? 3 : 1; S.x = 600.; S.y = kind == 1 ? 7.5 : 6.; o.x = m.x + 300.; }      // Law School: library on the garden, lobby on the plaza
    if (abs(vP.z - 52.) < 2.2 && vP.x > 155. && vP.x < 235. && vP.y < -14.) blindP = 0.;       // and no shades in its storey of glass (1080)
#endif
    if (IS(LITROOM) || IS(CURTAIN)) blindP = 0.; else if (big) blindP = .22;   // shopfronts and studio glass are rarely covered
    float lf = uHour.w > .5 && LAMPS > 0. && vP.y < -205. && vP.y > -225. && abs(vP.x) < 41. ? .92 : LITFRAC;      // Butler Library is open all night
    float glare = ROOMS, lit = step(1. - lf * mix(.5, 1., smoothstep(.42, .6, lf)), hash11(seed * 1.93)) * (.5 + .8 * hash11(seed * 4.7)) * glare * (lf == .92 ? 2.4 : 1.); if (IS(LITROOM)) lit = kind == 0 ? (.8 + 1.0 * hash11(seed * 4.7)) * glare : kind == 1 ? (abs(N0.x) > .7 ? .10 : .38) * glare : .8 * glare;
    float rs = IS(LITROOM) && kind > 0 ? 3. + float(kind) : seed;
#ifdef INST
    gHome = home && !big; if (gHome) lit *= step(.45, hash11(seed * 5.1));
    if (common_) { rs = floor(vI.w / 65536.) + float(kind) * 7. + floor(vP.z / 40.); lit = .95 * glare; }
#endif
    if (IS(CURTAIN)) lit *= .35; vec3 lamp = (kind == 4 ? vec3(1.05, .98, .66) : kind == 2 ? vec3(1.75, 1.36, .82) : kind == 1 ? vec3(1., .85, .52) : kind == 3 ? vec3(1.15, .80, .46) : gHome ? mix(vec3(1., .70, .36), vec3(1., .82, .56), hash11(rs * 13.7)) : lampTint(hash11(rs * 13.7))) * lit; bool room = true;
#ifdef INST
    int coat = int(vE.w * 255. + .5); bool dim = coat == 16 || coat == 17 || coat == 18 || coat == 24 || coat == 25 || coat == 26 || (vE.w > .2 && vE.w < .3); if (dim) lamp = vec3(0); room = coat != 12 && coat != 14 && coat != 15 && coat != 22 && coat != 21 && coat != 23 && coat != 27 && (vE.w < .1 || dim);      // 22, 16, 19: the coated glass of the Northwest Corner Building, before a plain colour (shade, ceiling), an unlit room, any room; 21: cloth or enamel hung behind a sheet of clear glass; 14, 17: the same as 22 and 16, bluer; 12: a blind of the vertex own colour, 13: green tinted glass (Schapiro); 25, 23: a dark room, a drawn blind behind old greenish panes (Pulitzer, Furnald), 24: strong blue-green mirror (the link between them), 26, 27: teal mirror between the fins of the Law School, before a room or a plain colour
#endif
    vec3 c = vec3(0);
#ifdef INST
    bool shop = common_ && kind == 5; if (shop) { vec4 q = floor(vIC * 255. + .5); int what = int(mod(q.b, 16.)); S = vec3((q.r + q.g) * .08, q.a * .1, 3.5); o = vec3(vL.x + q.r * .08, 0., vL.z + mod(floor(vI.w / 256.), 256.) * .05); c = shopRoom(o, d, S, vI.z, what, (what == 2 ? vec3(1., .66, .34) : mix(vec3(1., .93, .80), vec3(1., .84, .62), hash11(vI.z * 7.7))) * glare * floor(q.b / 16.) * (.125 + .15 * sat(LAMPS * 75.)), dist); }      // the instance colour says how far the side walls are, what is sold and how bright the lamps burn
    else
#endif
    if (room) c = roomBehind(o, d, S, rs, kind, sill, lamp, dist);
    float b = hash11(seed * 2.17), px = dist * 1.1 / PIXH; vec3 sky = INTERIOR * dayTint(), byDay = vec3(0);
#ifdef INST
    if (dim || shop) b = .8;      // and bare
#endif
    if (b < blindP) {                                                     // a blind hangs a hand behind the glass: slats, or a roller shade with a bar in its hem; seldom quite level
        vec2 lp0 = lp, ps0 = ps; float cover = b < blindP * .25 ? 1. : .15 + .6 * hash11(seed * 6.31), r7 = hash11(seed * 3.3), r8 = hash11(seed * 8.3); if (b < blindP * .25 && r8 < .75) cover = (r7 < .5 ? .985 : .94) - .16 * hash11(seed * 6.31);      // seldom pulled quite down to the sill
        if (ps.x > 1.75 && ps.y > 2.6) { cover = clamp(cover - (hash12(vec2(seed, step(.5, lp.x))) - .35) * .5, .12, 1.); lp.x = fract(lp.x * 2.); ps.x *= .5; }      // a broad window has two shades, each hung as somebody left it
        vec2 q = lp + clamp(d.xz / d.y, vec2(-2.), vec2(2.)) * .05 / ps; float z = (q.y - (1. - cover) + (q.x - .5) * .05 * (r7 - .5)) * ps.y, in_ = cover > .99 ? 1. : sat(z / px + .5); in_ *= sat((ps.x * .5 - .022 - abs(q.x - .5) * ps.x) / px + .5);      // a shade is a little narrower than its window
        if (in_ > 0.) { vec3 bc = mix(vec3(.34, .42, .42), vec3(.48, .67, .77), smoothstep(.1, .6, r8)); if (r7 >= .5) bc = mix(vec3(.31, .42, .37), vec3(.47, .63, .60), smoothstep(.1, .7, r8)); if (r7 >= .5 && r8 < .16) bc = vec3(.15, .23, .18);      /* roller shades of greenish cloth (tour 1206) */ if (r7 >= .5 && r8 > .92) bc = vec3(.10, .36, .34);
#ifdef INST
            if (coat == 20) bc = mix(vec3(.40, .42, .39), vec3(.62, .62, .58), r8);      // white cloth, East Campus
#endif
            float sh = .80 + .20 * smoothstep(0., .5, (1. - q.y) * ps.y), open = 0.;
            if (r7 < .5) { float y = z / .05, f = fract(y), near = sat(1.5 - px * 45.); sh *= mix(.86, .62 + .46 * f, near); open = .8 * near * cov(f - .03, .05 + .12 * step(.3, r7), px / .05); sh *= 1. - .3 * cov(abs(q.x - .5) * ps.x - ps.x * .32, .012, px); }
            else { sh *= .95 + .10 * vnoise(vec2(q.x * ps.x * 3. + seed, q.y * .7)); sh *= 1. - .30 * cov(z - .02, .014, px) * step(cover, .99); }
            float day = r7 < .5 ? .32 : .20; vec3 bl = bc * sh * (sky * day + lamp * .030); c = mix(mix(c, min(c, bl * 1.6), in_), bl, in_ * (1. - open)); in_ *= 1. - open;      /* no lamp glares between the slats */ byDay = bc * sh * sky * (day * in_); }
        lp = lp0; ps = ps0;
    } else if (b > .9 && kind == 0 && !IS(LITROOM)) {                   // curtains, drawn to the sides
        float x = (abs(lp.x - .5) - .5) * -ps.x, w = ps.x * (.12 + .16 * hash11(seed * 4.1 + step(.5, lp.x))) * (1. - .25 * sin(lp.y * 2.6)), in_ = sat((w - x) / px + .5); float u = x / max(w, .05) * 9. + sin(lp.y * 5. + seed) * .35, near = sat(1.4 - px * 14.); c = mix(c, mix(vec3(.50, .43, .35), vec3(.34, .30, .30), hash11(seed * 8.3)) * mix(.75, .52 + .5 * pow(.5 + .5 * sin(u * 3.1), .7), near) * (sky * .10 + lamp * .024), in_);
    }
    if (IS(LITROOM) && kind == 3 && vP.y < -67.9 && vP.z > 50.) c = vec3(.74, .75, .52) * (lamp * .085 * (.30 + .45 * vnoise(vec2(m.x * .5, vP.z * .9)) + .22 * lp.y + 1.3 * exp(-(vP.y + 72.6) * (vP.y + 72.6) * 1.1 - (vP.z - 52.6) * (vP.z - 52.6) * 5.)) + sky * .08);      // Law School, right of the entrance: a bare wall close behind the glass with a lamp above it (1052)
    vec3 pass = vec3(.86);
#ifdef INST
    if (vE.w > .108 && vE.w < .2) byDay = c = vec3(.37, .50, .60) * INTERIOR * .30;      // sash with its shade drawn
    if (coat == 12) byDay = c = vC.rgb * vC.rgb * INTERIOR * .40; if (coat == 13) pass *= vec3(.42, .80, .74); if (coat == 20) pass *= vec3(.66, .86, .78);
    if (coat == 14 || coat == 27 || coat == 15 || coat == 22 || coat == 23) c = vIC.rgb * vIC.rgb * INTERIOR * (coat == 15 && hash11(seed * 5.3) < .6 ? .62 + .20 * sin(vP.z * 157.) * smoothstep(40., 8., dist) : .75);
    if (coat == 22 && vP.x < -170. && vP.y < 160.) {      // roller shades of Barnard's buildings: cloth a hand behind the glass, narrower than its light, with a bar in the hem
        vec2 q = lp * ps + d.xz / d.y * .06; float e = min(q.x, ps.x - q.x), in_ = sat((e - .014) / px + .5) * sat(q.y / px + .5), near = sat(1.6 - px * 500.); c *= .90 + .16 * vnoise(vec2(q.x * 3.1 + seed, q.y * .35)) - .10 * smoothstep(.25, 0., ps.y - q.y); c *= 1. + near * (.10 * (vnoise(q * vec2(900., 240.)) + vnoise(q * vec2(240., 900.)) - 1.));
        c *= 1. - .30 * cov(q.y - .034, .003, px) - .14 * sat((.034 - q.y) / px + .5); c = mix(sky * vec3(.020, .024, .024), c, in_);
    }
    if (coat == 21) c = vIC.rgb * vIC.rgb * (sky * .05 + (vIC.g > vIC.b + .008 ? 0. : dot(lamp, vec3(.3, .5, .2)) * .011) * vec3(1.10, .98, .74));      // by day the light that falls through the glass shows it (light.frag); after dark a lit room glows through a shade, not through the enamelled band under the floor
    if (vE.w > .3) { byDay = vec3(0); int k = vE.w > .7 ? 0 : vE.w > .5 ? 1 : 2; c = hallRoom(vec2(0., vL.z + vI.y + .9), k == 0 ? max(2. * vI.y, 3.5) + 1.9 : 5.2, k == 0 ? m.x : vL.x, d, k); }
    if (big) pass = vec3(.80, .79, .73);
    if (coat == 16 || coat == 19) pass = vec3(.56, .82, .76);
    if (coat == 24 || coat == 26) pass = coat == 26 ? vec3(.05, .13, .14) : vec3(.42, .62, .68); if (coat == 27) pass = vec3(.36, .66, .68);
#endif
    if (IS(CURTAIN)) pass = vec3(.40, .70, .82); if (IS(LITROOM)) pass = kind == 3 ? vec3(.92, .84, .74) : vec3(.84, .80, .72);      // thick panes are green
    alb = IS(CURTAIN) ? vec3(.100, .200, .260) : vec3(.070); rough = .02 + .04 * sat(dot(byDay, vec3(1)) / max(dot(c, vec3(1)), 1e-4));      // carries to light.frag how much of the picture is cloth in daylight
    // used as the mirror colour at right angles: a pane reflects from both faces
    float F = .070 + .930 * pow(1. - sat(dot(N0, V)), 3.6); emit = c * (1. - F) * pass;
#ifdef INST
    { float D = .13 * min(ps.x, ps.y); vec2 w = lp * ps, j = w + D * d.xz / d.y; ao = 1. - sat(max(max(-j.x, j.x - ps.x), j.y - ps.y) / max(px * 2., .02) + .5); }      // seen at a slant a pane set back in the wall mirrors its own jamb and lintel (mirror.frag)
    if (coat == 13) alb = vec3(.070, .116, .113); if (coat == 26 || coat == 27) { alb = coat == 26 ? vec3(.012, .092, .110) : vec3(.016, .088, .100); ao = 1.; } if (coat == 20) alb = vec3(.078, .118, .112); if (coat > 22 && coat < 26) { alb = coat == 24 ? vec3(.100, .210, .230) : vec3(.066, .096, .100); ao = 1.; } if (coat > 13 && coat < 20 || coat == 22) { alb = coat == 15 || coat == 18 ? vec3(.040, .043, .044) : vec3(.030, .055, .066); if (coat == 22 || coat == 16 || coat == 19) alb = vec3(.044, .082, .080); if (coat != 15 && coat != 18) ao = 1.; } if (coat == 21) { alb = vIC.rgb * vIC.rgb; rough = .6; ao = 1.; }       // 15, 18: clear old panes (Low Library)
    if (dist < 70. && coat != 21) {
        vec2 S = ps, p = lp * ps, rim = vec2(.055); float id = seed; bool out_ = p.y > ps.y || p.x < 0. || p.x > ps.x; if (abs(vC.b * 255. - 77.) < .5) { vec2 n = max(floor(vC.rg * 255. + .5), 1.), s = ps / n; if (n.y == 2.) s.x = ps.x; vec2 c = step(vec2(.34), s), k = floor(p / s); if (c.x > 0.) { p.x -= k.x * s.x; S.x = s.x; id += k.x * 7.3; rim.x = .03; } if (c.y > 0.) { p.y -= k.y * s.y; S.y = s.y; id += k.y * 3.7; rim.y = .03; } }
        vec2 gu = (vP.xy + N0.xy * .7 - uGzR.xy) * uGzR.zw; float low = 9., px = dist * 1.1 / PIXH / max(dot(V, N0), .15); if (dist < 14. && min(gu.x, gu.y) > 0. && max(gu.x, gu.y) < 1.) low = vP.z - p.y - textureLod(uGz, gu, 0.).r;
        bool plain = coat > 11 && coat < 28 && coat != 15 && coat != 18 && coat != 23 && coat != 25 || big; if (out_) S = vec2(0.); gDirt = grime(p, S, rim.x, low, id, plain ? .55 : 1., px); gDirt = 1. - pow(1. - gDirt, 1. / max(dot(V, N0), .3)); if (dist < 30.) gWave = waves(p, hash11(seed * 3.7), plain ? .12 : hash11(seed * 5.7) < .35 ? .25 : 1., px);
        if (RAIN > 0. && dist < 25.) { vec3 w = rainOn(p, S.y > 0. ? S.y - rim.y - p.y : 1., id, RAIN, TIME, px); gWave += w.xy; emit *= 1. - .55 * w.z; gDirt *= (1. - .7 * sat(RAIN)) * (1. - w.z); }
    }
#else
    if (dist < 70.) { bool flat_ = vE.w > .005; vec2 p = flat_ ? vUV : m, S = flat_ ? paneSize(vE.xy) : vec2(0.); float px = dist * 1.1 / PIXH / max(dot(V, N0), .15); gDirt = grime(p, S, .012, flat_ ? vE.z * 10.2 : 9., flat_ ? floor(vP.z - vUV.y + .213) + dot(floor(vP.xy - T.xy * vUV.x + .5), vec2(3.1, 7.7)) : seed, .55, px); gDirt = 1. - pow(1. - gDirt, 1. / max(dot(V, N0), .3)); if (dist < 30.) gWave = waves(p, .3, .12, px); if (RAIN > 0. && dist < 25.) { vec3 w = rainOn(p, S.y > 0. ? S.y - p.y : 1., seed, RAIN, TIME, px); gWave += w.xy; emit *= 1. - .55 * w.z; gDirt *= (1. - .7 * sat(RAIN)) * (1. - w.z); } }
#endif
    emit *= 1. - gDirt; alb *= 1. - gDirt;      // the light that the dirt itself throws back: light.frag
}
void shadeCityWall(inout vec3 N, vec3 V, vec3 T, vec3 B, vec2 uv, float dist, vec3 tint, out vec3 alb, out float rough, out vec3 emit, out float ao, out float cls) {
    int st = int(vE.w * 255. + .5), kind = st & 7; bool shops = (st & 8) != 0, party = (st & 16) != 0; vec2 cellM = vec2(vE.x, vE.y) * 255. / 40.; vec2 m = vec2(dot(vP.xy, T.xy), vP.z); emit = vec3(0); ao = 1.; cls = 0.;
    float layer = kind == 0 ? 1. : kind == 1 ? 2. : kind == 2 ? 4. : kind == 3 ? 3. : kind == 4 ? 23. : kind == 5 ? 25. : kind == 6 ? 0. : 21.; vec2 suv = m * texelFetch(uMat, ivec2(1, int(layer)), 0).x, gx = dFdx(suv), gy = dFdy(suv); float tone; vec2 bid; suv += brickPick(suv, gx, gy, texelFetch(uMat, ivec2(2, int(layer)), 0).zw, tone, bid); if (layer == 21.) suv += rubblePick(suv);
    float sl = seamLod(bid, gx, gy); vec3 c = sl < 0. ? textureGrad(uAlb, vec3(suv, layer), gx, gy).rgb : textureLod(uAlb, vec3(suv, layer), sl).rgb; if (layer == 21.) c *= 2.; vec4 nt = sl < 0. ? nrmG(vec3(suv, layer), gx, gy) : nrmL(vec3(suv, layer), sl); float mv = texture(uAlb, vec3(m * .031, 23.)).g + texture(uAlb, vec3(m * .009 + .3, 23.)).g; alb = c * tint * clamp(1. + (mv / .53 - 1.) * .6, .8, 1.18); rough = nt.b;
    if (kind < 2 || kind == 3 || kind == 6) {               // a century of soot: long runs from the parapet and broad stains, most on the blind party walls
        brickWear(m, bid, tone, nt.b, party ? 1. : .6, dist, alb); alb *= kind == 1 ? vec3(.92, 1.0, 1.16) : vec3(.81, 1.02, 1.18); float run = vnoise(vec2(m.x * 1.7, m.y * .06)) * .4 + vnoise(vec2(m.x * 5.3, m.y * .13 + 7.)) * .2 + vnoise(m * vec2(.21, .34) + 9.) * .4; alb *= 1. + (run - .5) * (party ? .62 : .34);
    }
    vec3 gN = N; vec2 nn = nt.xy * 2. - 1.; N = normalize(N + T * nn.x + B * nn.y); if (party) return;
    vec2 cell = floor(uv), f = uv - cell; vec2 fw = fwidth(uv); float bseed = floor(tint.r * 917. + tint.g * 311.); bool gf = cell.y < .5; vec2 half2 = vec2(.5 * min(1.25 / cellM.x, .62), .5 * min(1.75 / cellM.y, .66)); vec2 ctr = vec2(.5, .53);
    if (gf && shops) { half2 = vec2(.45, .36); ctr = vec2(.5, .40); }
    vec2 q = abs(f - ctr) - half2; vec2 aa = max(fw * .75, vec2(1e-4)); float in_ = sat(.5 - q.x / aa.x) * sat(.5 - q.y / aa.y);
    vec2 qf = q * cellM; float trim = step(max(qf.x - .03, qf.y - .16), 0.) * (1. - in_) * step(.05, 1. - max(fw.x, fw.y)); alb = mix(alb, mix(alb, vec3(.42, .38, .31), .65), trim * sat(1.5 - fw.y * 8.));
    float band = smoothstep(.06, .03, abs(f.y - .02) * cellM.y) * step(abs(mod(cell.y, 6.) - 1.), .1); alb = mix(alb, vec3(.42, .38, .31), band * .7);
    if (gf && shops) { float sg = step(.80, f.y) * step(f.y, .97) * step(.05, f.x) * step(f.x, .95); float h = hash12(vec2(floor(cell.x * .5), bseed)); vec3 sc2 = h < .25 ? vec3(.35, .03, .03) : h < .45 ? vec3(.02, .1, .06) : h < .6 ? vec3(.02, .05, .16) : h < .8 ? vec3(.03) : vec3(.5, .4, .2); alb = mix(alb, sc2, sg); emit += sg * sc2 * LAMPS * 18.; }
    if (in_ > .003) {
        float seed = hash12(cell * 1.37 + bseed) * 911. + 1.; float dpt = .16; vec3 d = vec3(-dot(V, T), max(dot(V, gN), .02), -V.z); vec2 par = d.xz / d.y * dpt / cellM; vec2 f2 = f + par; vec2 q2 = abs(f2 - ctr) - half2; float jamb = step(0., max(q2.x, q2.y)) * step(max(fw.x, fw.y), .2);
        vec2 size = max(cellM, vec2(2.8)); bool shop = gf && shops; float lit = shop ? 1.2 * step(.02, LAMPS + .3) : step(1. - LITFRAC * .9, hash11(seed * 1.93)) * (.4 + .8 * hash11(seed * 4.7)); lit *= ROOMS; gHome = !shop; if (gHome) lit *= step(.45, hash11(seed * 5.1)); vec3 g = interiorRoom(clamp(f2 * size, vec2(.02), size - .02), size, d, seed, lit, dist); if (shop) g *= 1.6;
        float b = hash11(seed * 2.17); vec2 lp = (f2 - ctr) / half2 * .5 + .5; if (!shop && b < .5 && lp.y > .3 + .6 * b) g = vec3(.6, .57, .5) * (INTERIOR * .28 + lampTint(b * 2.) * lit * .05);
        vec2 fr = abs(q2) * cellM; float mid = shop ? min(abs(fract(lp.x * 2.) - .5) * 1.1, 1.) : abs(lp.y - .5) * half2.y * 2. * cellM.y; float frame = max(step(fr.x, .07) + step(fr.y, .07), step(mid, .035)) * step(max(fw.x, fw.y), .12); vec3 fc = hash11(bseed) < .5 ? vec3(.03, .035, .035) : vec3(.35, .34, .31);
        float F = .07 + .93 * pow(1. - sat(dot(gN, V)), 3.6); vec3 ga = mix(vec3(.070), fc, sat(frame)); vec3 ge = g * (1. - F) * .86 * (1. - sat(frame)); ga = mix(ga, alb * .55, jamb); ge *= 1. - jamb;
        alb = mix(alb, ga, in_); emit = mix(emit, ge, in_); if (in_ > .5) { N = normalize(mix(gN, N, jamb)); rough = mix(mix(.06, .5, sat(frame)), rough, jamb); cls = jamb > .5 || frame > .5 ? 0. : 1.; }
    }
}
