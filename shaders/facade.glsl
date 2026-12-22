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
    for (int i = 1; i < 3; i++) { d = max(d, (relief(q - vec2(0., y[i] * inv), layer, lod, bw) - h) * deep / y[i]); }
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
// runs where lime washes out of the joints. q: metres on the wall, id: the brick, gloss: roughness of the sheet (mortar is the roughest), amt: how mixed the firing is
void brickWear(vec2 q, vec2 id, float tone, float gloss, float amt, float dist, inout vec3 alb) {
    float z = vnoise(id * vec2(.05, .13) + 3.) * .6 + vnoise(id * vec2(.17, .41) + 11.) * .4, face = 1. - smoothstep(.82, .92, gloss), k = smoothstep(.56, .80, z + tone * .45) * amt * face; alb = mix(alb, vec3(dot(alb, vec3(.35, .5, .15))) * vec3(1.0, .74, .80), k * .28); alb *= 1. + tone * .16 - (z - .48) * .18 * amt;
    float nf = smoothstep(90., 55., dist); if (nf > 0.) {
        const vec2 cs = vec2(34., 19.); vec2 rc = floor(id / cs), h = hash22(rc + 57.), g = hash22(rc + 91.); if (h.x < .07) { vec2 d = abs(id + .5 - (rc + mix(vec2(.3), vec2(.7), g)) * cs) - vec2(3. + 6. * g.y, 1.5 + 3. * h.y); if (max(d.x, d.y) < 0.) alb *= mix(vec3(1.), h.y < .6 ? mix(vec3(1.), vec3(1.20, 1.10, 1.02), face) : vec3(.86, .87, .89), nf); }
        float w = smoothstep(.55, .95, vnoise(vec2(q.x * 13., q.y * .5 + 5.)) * .7 + vnoise(vec2(q.x * 41., q.y * 1.9)) * .3) * smoothstep(.68, .92, vnoise(q * vec2(.33, .55) + 17.)); alb = mix(alb, vec3(.40, .375, .36), w * .11 * nf);
    }
}
// The schist sheet (rubble in tools/cook_walls.py) is four strips that close on all sides: every row of a wall is shifted by its own amount and strings them together in another order.
vec2 rubblePick(vec2 st) { float r = floor(st.y * 4.); vec2 h = hash22(vec2(r, 7.)); float b = mod(floor(h.y * 4.) + floor(st.x + h.x) * (fract(h.y * 37.) < .5 ? 1. : 3.), 4.); return vec2(h.x, (b - r) * .25); }
vec3 lampTint(float s) { return s < .55 ? vec3(1., .78, .52) : s < .85 ? vec3(1., .9, .74) : vec3(.86, .95, 1.); }
float gStacks = 0.;   // 1: a library reading room, always lit, books along the back wall
vec3 interiorRoom(vec2 p, vec2 size, vec3 d, float seed, float lit) {
    float depth = 3.2 + 3.5 * hash11(seed * 7.13 + 1.); d.y = max(d.y, .02);
    float tx = (d.x > 0. ? size.x - p.x : -p.x) / (abs(d.x) < 1e-4 ? 1e-4 * (d.x < 0. ? -1. : 1.) : d.x), tz = (d.z > 0. ? size.y - p.y : -p.y) / (abs(d.z) < 1e-4 ? 1e-4 * (d.z < 0. ? -1. : 1.) : d.z), ty = depth / d.y;
    float t = min(ty, min(tx, tz)); vec3 h = vec3(p.x, 0., p.y) + d * t; vec3 wall = mix(vec3(.62, .57, .48), vec3(.7, .7, .68), hash11(seed * 3.7)); wall = mix(wall, vec3(.42, .3, .2), step(.8, hash11(seed * 5.9))); vec3 c; vec3 glow = vec3(0);
    if (t == tz && d.z > 0.) { c = vec3(.74); vec2 q = abs(fract(vec2(h.x / size.x * 2., h.y / 1.8)) - .5); float L = smoothstep(.3, .27, q.x) * smoothstep(.2, .17, q.y); glow = vec3(1) * L * .9; }
    else if (t == tz) c = vec3(.2, .15, .11);
    else if (t == ty) { c = wall; vec2 q = h.xz / vec2(size.x, size.y); float k = gStacks > .5 ? .2 : hash11(seed * 9.1); if (k < .45) { float sh = fract(q.y * 7.); float bk = hash12(vec2(floor(h.x * 22.), floor(q.y * 7.)) + seed); c = sh < .12 ? vec3(.2, .13, .08) : mix(vec3(.12, .09, .08), vec3(.45, .3, .2), bk) * step(.0, sh); c = q.y > .82 ? wall : c; } else if (k < .7) { float dr = step(.25, q.x) * step(q.x, .5) * step(q.y, .68); c = mix(c, vec3(.22, .13, .08), dr); } else c *= mix(.45, 1., smoothstep(.1, .12, abs(q.x - .5) - .2 + step(.72, q.y))); }
    else { c = wall * .9; }
    float day = .022 * exp(-h.y * .38) + .0025; vec3 L = INTERIOR * day * vec3(.95, 1., 1.05); vec3 lt = (gStacks > .5 ? vec3(1., .72, .42) : lampTint(hash11(seed * 13.7))) * lit; return c * (L + lt * .055 * (1. - .35 * h.y / depth)) + glow * lt * .8;
}
// rooms that are more than a box behind the glass. kind 0: reading room, coffered and book-lined, two rows of hanging lamps; 1: dim panelled lobby with one globe; 2: the same, brightly lit. u runs along the wall
vec3 hallRoom(vec2 p, float H, float u, vec3 d, int kind) {
    d.y = max(d.y, .02); float D = kind == 0 ? 11. : 6., ty = D / d.y, tz = (d.z > 0. ? H - p.y : -p.y) / (abs(d.z) < 1e-4 ? 1e-4 : d.z), t = min(ty, tz); vec3 h = vec3(u, 0., p.y) + d * t; vec3 c; float lum;
    if (t == ty) { float q = h.z / H; if (kind == 0) { vec3 bk = mix(vec3(.10, .045, .03), vec3(.30, .16, .10), hash12(vec2(floor(h.x * 14.), floor(h.z * 2.6)))); c = q < .42 ? bk * step(.1, fract(h.z * 2.6)) : vec3(.46, .27, .19) * (.75 + .25 * step(.12, abs(fract(h.x / 3.65) - .5))); } else c = vec3(.34, .19, .10) * (.6 + .4 * step(.06, abs(fract(h.x / 1.1) - .5))) * (q < .3 ? .6 : 1.); lum = .75; }
    else if (d.z > 0.) { vec2 q = abs(fract(vec2(h.x / 3.65, h.y / 2.75)) - .5); float beam = smoothstep(.36, .39, max(q.x, q.y)); c = mix(vec3(.56, .36, .29), vec3(.34, .19, .14), beam); lum = mix(.10, 1.15, smoothstep(.4, 5., h.y)); }
    else { c = vec3(.17, .10, .07); lum = .8; }
    vec3 glow = vec3(0); for (int k = 0; k < (kind == 0 ? 2 : 1); k++) { float y = kind > 0 ? 1.6 : k == 0 ? 3.4 : 7.6, s = y / d.y; if (s < t) { vec2 g = vec2(u + d.x * s, p.y + d.z * s); if (kind == 0) { g.x = (fract(g.x / 3.65 + .27) - .5) * 3.65; g.y -= H * .60; } else g.y -= 3.45; float r = length(g); glow += vec3(1., .82, .58) * (smoothstep(.27, .22, r) * 3.2 + (kind == 0 ? .05 : kind == 1 ? .07 : .35) * exp(-r * 1.6)); } }
    float on = sat(LAMPS * 40.), a = kind == 1 ? .05 : 1.; vec3 tint = kind == 2 ? vec3(1.1, .74, .28) * 1.6 : kind == 1 ? vec3(1., .84, .74) : vec3(.56, .50, .50); return c * lum * tint * a * ((1. + LAMPS * 1100.) * .068 + INTERIOR * mix(.10, .008, on)) + glow * tint * ((1. + LAMPS * 1100.) * .075 + INTERIOR * mix(.10, 0., on)) + (kind == 1 ? vec3(.009, .008, .007) * INTERIOR : vec3(0));      // the lobby doors also mirror some sky
}
void shadeGlass(int mat, vec3 N0, vec3 V, float dist, out vec3 alb, out float rough, out vec3 emit, out float ao) {
    vec3 T = normalize(vec3(-N0.y, N0.x, 0.) + vec3(1e-5, 0., 0.)); vec3 d = vec3(-dot(V, T), dot(V, N0), -V.z); vec2 size, p; float seed; float blindP = .55; ao = 1.;
#ifdef INST
    size = vec2(max(3.0, vI.x * 2.6), max(3.0, vI.y * 2. + .9)); p = vec2(vL.x + size.x * .5, vL.z + vI.y + .6); seed = vI.z * 911. + 1.; vec2 lp = vec2(vL.x / max(vI.x, .1) * .5 + .5, (vL.z + vI.y) / max(vI.y * 2., .1));
#else
    size = vec2(3.4, 3.9); vec2 m = vec2(dot(vP.xy, T.xy), vP.z); if (mat == LITROOM) { size = vec2(6.6, 3.5); m.y -= 49.75; gStacks = 1.; } vec2 cell = floor(m / size); p = m - cell * size; seed = hash12(cell + floor(N0.xy * 7.)) * 911. + 1.; vec2 lp = p / size; blindP = .35;
#endif
    if (mat == CURTAIN) blindP = .4; if (mat == LITROOM) blindP = 0.; if (size.x > 4.6) blindP = .22;   // shopfronts and studio glass are rarely covered
    float lit = step(1. - LITFRAC, hash11(seed * 1.93)) * (.5 + .8 * hash11(seed * 4.7)) * (1. + LAMPS * 1100.); if (mat == LITROOM) { float h = hash11(seed * 4.7); lit = (6. + 10. * h * h) * (1. + LAMPS * 1100.); } vec3 c = interiorRoom(clamp(p, vec2(.02), size - .02), size, d, seed, lit);
    float b = hash11(seed * 2.17); if (b < blindP) { float cover = b < blindP * .25 ? 1. : .15 + .6 * hash11(seed * 6.31); float edge = lp.y - (1. - cover); if (edge > 0.) { float sl = dist < 30. ? .82 + .18 * smoothstep(.1, .5, abs(fract(vP.z * 28.) - .5) * 2.) : .9; vec3 bc = mix(vec3(.46, .42, .35), vec3(.55), hash11(seed * 8.3)); c = bc * sl * (INTERIOR * .145 + lampTint(hash11(seed * 13.7)) * lit * .05); } }
    else if (b > .9 && mat != LITROOM) { float cu = abs(lp.x - .5) * 2.; if (cu > .62) c = vec3(.5, .42, .34) * (.7 + .3 * sin(vP.x * 50. + vP.y * 50.)) * (INTERIOR * .22 + lit * .04); }
#ifdef INST
    int coat = int(vE.w * 255. + .5); if (coat == 14) c = vIC.rgb * vIC.rgb * INTERIOR * .75; else if (coat == 17) c = interiorRoom(clamp(p, vec2(.02), size - .02), size, d, seed, 0.);       // 14-19: the blue coated glass of the Northwest Corner Building, before a plain colour (shade, ceiling), an unlit room, any room
    if (vE.w > .1 && vE.w < .2) c = vec3(.37, .50, .60) * INTERIOR * .30; else if (vE.w > .2 && vE.w < .3) c = interiorRoom(clamp(p, vec2(.02), size - .02), size, d, seed, 0.);      // sash with its shade drawn, unlit sash
    if (vE.w > .3) { int k = vE.w > .7 ? 0 : vE.w > .5 ? 1 : 2; c = hallRoom(vec2(0., vL.z + vI.y + .9), k == 0 ? max(2. * vI.y, 3.5) + 1.9 : 5.2, k == 0 ? dot(vP.xy, T.xy) : vL.x, d, k); }
#endif
    float F = .11 + .89 * pow(1. - sat(dot(N0, V)), 5.); emit = c * (1. - F) * .86; alb = vec3(.104, .112, .114); rough = .05;   // used as the mirror colour at right angles: a pane reflects from both faces
#ifdef INST
    if (coat > 13 && coat < 20) alb = vec3(.030, .055, .066);
#endif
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
        vec2 size = max(cellM, vec2(2.8)); bool shop = gf && shops; float lit = shop ? 1.2 * step(.02, LAMPS + .3) : step(1. - LITFRAC * .9, hash11(seed * 1.93)) * (.4 + .8 * hash11(seed * 4.7)); lit *= 1. + LAMPS * 1100.; vec3 g = interiorRoom(clamp(f2 * size, vec2(.02), size - .02), size, d, seed, lit); if (shop) g *= 1.6;
        float b = hash11(seed * 2.17); vec2 lp = (f2 - ctr) / half2 * .5 + .5; if (!shop && b < .5 && lp.y > .3 + .6 * b) g = vec3(.6, .57, .5) * (INTERIOR * .28 + lampTint(b * 2.) * lit * .05);
        vec2 fr = abs(q2) * cellM; float mid = shop ? min(abs(fract(lp.x * 2.) - .5) * 1.1, 1.) : abs(lp.y - .5) * half2.y * 2. * cellM.y; float frame = max(step(fr.x, .07) + step(fr.y, .07), step(mid, .035)) * step(max(fw.x, fw.y), .12); vec3 fc = hash11(bseed) < .5 ? vec3(.03, .035, .035) : vec3(.35, .34, .31);
        float F = .04 + .96 * pow(1. - sat(dot(gN, V)), 5.); vec3 ga = mix(vec3(.013), fc, sat(frame)); vec3 ge = g * (1. - F) * .86 * (1. - sat(frame)); ga = mix(ga, alb * .55, jamb); ge *= 1. - jamb;
        alb = mix(alb, ga, in_); emit = mix(emit, ge, in_); if (in_ > .5) { N = normalize(mix(gN, N, jamb)); rough = mix(mix(.06, .5, sat(frame)), rough, jamb); cls = jamb > .5 || frame > .5 ? 0. : 1.; }
    }
}
