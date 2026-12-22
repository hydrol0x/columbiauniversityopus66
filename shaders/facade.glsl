// Rooms behind glass (interior mapping) and distant procedural facades.
vec4 nrm(vec3 c) { vec4 t = texture(uNrm, c); return vec4(t.a, t.g, t.r, 1.); }   // stored as (rough, ny, rough, nx)
vec4 nrmG(vec3 c, vec2 gx, vec2 gy) { vec4 t = textureGrad(uNrm, c, gx, gy); return vec4(t.a, t.g, t.r, 1.); }
// Brickwork (kBond in world.cpp): every brick of a wall takes its face from some other brick of the sheet that sits the same way in the bond.
vec2 brickPick(vec2 st, vec2 gx, vec2 gy, vec2 bond, out float tone) {
    tone = 0.; if (bond.x <= 0.) return vec2(0.); float kd = floor(bond.y * .01), C = bond.y - kd * 100., r = floor(st.y * C), x = st.x * bond.x - .5 * mod(r, 2.), c = floor(x), f = x - c, part = kd < 1.5 ? step(.6667, f) : kd > 2.5 && mod(r, 6.) > 4.5 ? step(.5, f) : 0.;
    vec2 id = vec2(c * 2. + part, r), h = hash22(id + 31.7); float dr = kd > 2.5 ? floor(h.y * C / 6.) * 6. : floor(h.y * C); tone = (hash12(id + 7.3) - .5) * smoothstep(1.2, 3., 1. / (C * max(length(gx), length(gy)) + 1e-6));
    return vec2((floor(h.x * bond.x) + .5 * mod(dr, 2.)) / bond.x, dr / C);
}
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
    float day = .035 * exp(-h.y * .38) + .004; vec3 L = INTERIOR * day * vec3(.95, 1., 1.05); vec3 lt = (gStacks > .5 ? vec3(1., .72, .42) : lampTint(hash11(seed * 13.7))) * lit; return c * (L + lt * .055 * (1. - .35 * h.y / depth)) + glow * lt * .8;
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
    float b = hash11(seed * 2.17); if (b < blindP) { float cover = b < blindP * .25 ? 1. : .15 + .6 * hash11(seed * 6.31); float edge = lp.y - (1. - cover); if (edge > 0.) { float sl = dist < 30. ? .82 + .18 * smoothstep(.1, .5, abs(fract(vP.z * 28.) - .5) * 2.) : .9; vec3 bc = mix(vec3(.46, .42, .35), vec3(.55), hash11(seed * 8.3)); c = bc * sl * (INTERIOR * .17 + lampTint(hash11(seed * 13.7)) * lit * .05); } }
    else if (b > .9 && mat != LITROOM) { float cu = abs(lp.x - .5) * 2.; if (cu > .62) c = vec3(.5, .42, .34) * (.7 + .3 * sin(vP.x * 50. + vP.y * 50.)) * (INTERIOR * .22 + lit * .04); }
    float F = .04 + .96 * pow(1. - sat(dot(N0, V)), 5.); emit = c * (1. - F) * .86; alb = vec3(.012, .014, .014); rough = .05;
}
void shadeCityWall(inout vec3 N, vec3 V, vec3 T, vec3 B, vec2 uv, float dist, vec3 tint, out vec3 alb, out float rough, out vec3 emit, out float ao, out float cls) {
    int st = int(vE.w * 255. + .5), kind = st & 7; bool shops = (st & 8) != 0, party = (st & 16) != 0; vec2 cellM = vec2(vE.x, vE.y) * 255. / 40.; vec2 m = vec2(dot(vP.xy, T.xy), vP.z); emit = vec3(0); ao = 1.; cls = 0.;
    float layer = kind == 0 ? 1. : kind == 1 ? 2. : kind == 2 ? 4. : kind == 3 ? 3. : kind == 4 ? 23. : kind == 5 ? 25. : kind == 6 ? 0. : 22.; vec2 suv = m * texelFetch(uMat, ivec2(1, int(layer)), 0).x, gx = dFdx(suv), gy = dFdy(suv); float tone; suv += brickPick(suv, gx, gy, texelFetch(uMat, ivec2(2, int(layer)), 0).zw, tone);
    vec3 c = textureGrad(uAlb, vec3(suv, layer), gx, gy).rgb * (1. + tone * .26); vec4 nt = nrmG(vec3(suv, layer), gx, gy); float mv = texture(uAlb, vec3(m * .031, 23.)).g + texture(uAlb, vec3(m * .009 + .3, 23.)).g; alb = c * tint * clamp(1. + (mv / .53 - 1.) * .6, .8, 1.18); rough = nt.b;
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
