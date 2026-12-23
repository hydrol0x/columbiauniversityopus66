import sys
def ed(fn, reps):
    s = open(fn).read()
    for i, (a, b, *n) in enumerate(reps):
        c = s.count(a); want = n[0] if n else 1
        if c != want: print("COUNT", fn, i, c, a[:70]); sys.exit(1)
        s = s.replace(a, b)
    open(fn, 'w').write(s)
ed('src/b_avery.cpp', [
 # plinth: the doorways reach through its top, so their heads must not be drawn (a sheet at the height of the plinth crossed the doors)
 ('b.wall(-.04f, f.len + .04f, ZB, ZP, P, .36f, L, -.04f); ashlar(b, v0, 1.95f, ZP);',
  'b.wall(-.04f, f.len + .04f, ZB, ZP, P, 0, L, -.04f); for (auto& o : P) { const float l = o.x - o.hw, r = o.x + o.hw, y0 = -.04f, y1 = .32f; b.quad({l, y0, o.z0}, {l, y1, o.z0}, {l, y1, o.z1}, {l, y0, o.z1}, L); b.quad({r, y1, o.z0}, {r, y0, o.z0}, {r, y0, o.z1}, {r, y1, o.z1}, L); b.quad({l, y0, o.z0}, {r, y0, o.z0}, {r, y1, o.z0}, {l, y1, o.z0}, L); } ashlar(b, v0, 1.95f, ZP);'),
 # soot under the skylights: a few soft pale runs only
 ('for (int j = 0; j < 64; j++) { const float h = hashf(j, ny), y = y0 + (y1 - y0) * (j + h) / 64, l = .12f + .55f * h * h;',
  'for (int j = 0; j < 22; j++) { const float h = hashf(j, ny), y = y0 + (y1 - y0) * (j + h) / 22, l = .18f + .70f * h * h;'),
 ('const Tint t1 = ck::blend({150, 152, 112}, {222, 222, 160}, hashf(j, ny + 1));', 'const Tint t1 = ck::blend({226, 226, 196}, {250, 252, 206}, hashf(j, ny + 1));'),
 ('return ck::blend(t, {246, 252, 196}, .6f * spot(p, X1 - 2.2f, 40.2f, 2.4f, 1.0f)); };',
  't = ck::blend(t, {246, 250, 206}, .55f * (spot(p, X1 - 5.2f, 28.4f, .9f, 2.1f) + spot(p, X1 - 5.2f, 35.7f, .9f, 1.7f)) * (.4f + ck::cloud(p.y * 1.4f, 3, 31))); return ck::blend(t, {246, 252, 196}, .6f * spot(p, X1 - 2.2f, 40.2f, 2.4f, 1.0f)); };'),
 # gutter film: brown only beside the condenser
 ('for (int k = 0; k < 4; k++) { b.tint = k == 1 ? Tint{118, 92, 78} : Tint{66, 68, 70}; const float y0 = Y0 + 4.4f + 9.2f * k, y1 = y0 + 9.2f;',
  'const float GY[6] = {Y0 + 4.4f, 35.6f, 38.1f, 39.9f, 50.f, Y0 + 41.2f}; for (int k = 0; k < 5; k++) { b.tint = k == 1 ? Tint{104, 88, 80} : k == 2 ? Tint{128, 150, 138} : Tint{66, 68, 70}; const float y0 = GY[k], y1 = GY[k + 1];'),
 # cast iron post: pale with a few rust runs
 ('ck::blend(ck::blend({212, 204, 198}, {204, 168, 144}, r * n), {176, 104, 62}, clampf(low + .30f, 0, 1) * clampf(2.6f * n - .45f, 0, 1))',
  'ck::blend(ck::blend({214, 207, 200}, {208, 188, 170}, r * n), {182, 122, 84}, clampf(low + .15f, 0, 1) * clampf(2.6f * n - .95f, 0, 1))'),
 ('B[] = "00444411334444449364"', 'B[] = "04444404414444104444"'),
 # cowls a size larger, body lighter
 ('const float r = c ? .66f : .56f, len = c ? .80f : .62f;', 'const float r = c ? .74f : .64f, len = c ? 1.02f : .86f;'),
 ('b.tint = ck::blend({92, 116, 110}, c ? Tint{140, 172, 158} : Tint{132, 158, 150}, up);', 'b.tint = ck::blend({112, 136, 130}, c ? Tint{158, 184, 174} : Tint{146, 166, 162}, up);'),
 ('f.yaw, {176, 162, 146}); for (int s = -1;', 'f.yaw, {206, 192, 176}); for (int s = -1;'),
 # darker ground behind the dentils of the portico
 ('b.tint = {178, 166, 150}; b.sweep(q.p, false, {{0, 1.16f}', 'b.tint = {142, 128, 114}; b.sweep(q.p, false, {{0, 1.16f}'),
])
ed('src/b_fayerweather.cpp', [
 ('auto two = [&](vec3 a, vec3 c, vec3 d, vec3 e) { b.quad(a, c, d, e, C); }; b.tint = mas::shade(CU, .80f); two(V(xc, y0, -.5f), V(xc, y1, -.5f), V(xc, y1), V(xc, y0));',
  'auto two = [&](vec3 a, vec3 c, vec3 d, vec3 e, vec3 to = {0, 0, 1}) { if (dot(cross(c - a, e - a), to) < 0) { std::swap(a, c); std::swap(d, e); } b.quad(a, c, d, e, C); }; b.tint = mas::shade(CU, .80f); two(V(xc, y0, -.5f), V(xc, y1, -.5f), V(xc, y1), V(xc, y0), {s ? 1.f : -1.f, 0, 0});'),
 ('two(V(xc, a, -.5f), V(xu, c, -.6f), V(xu, c), V(xc, a));', 'two(V(xc, a, -.5f), V(xu, c, -.6f), V(xu, c), V(xc, a), {0, o, 0});'),
 ('G(xc + .55f, a + (c - a) * .55f / (xu - xc) + o * 1.2f, -.02f)); } }', 'G(xc + .55f, a + (c - a) * .55f / (xu - xc) + o * 1.2f, -.02f), {0, o, 0}); } }'),
 ('.75f * spot(104.6f, 29.5f, 3.6f, .9f)', '.52f * spot(104.6f, 29.5f, 3.2f, .7f)'),
])
ed('src/b_schermerhorn.cpp', [
 ('SA{100, 110, 118}', 'SA{92, 112, 108}'),
 # the hall behind the doors is lit: warm walls, an uplight on the wall behind either window
 ('float amb = .03f) {', 'float amb = .15f) {'), ('e += .21f * std::max(.10f,', 'e += 1.0f * std::max(.08f,'),
 ('P(f, -4.6f, 1.3f, 3.25f), P(f, 4.6f, 1.3f, 3.25f)', 'P(f, -4.52f, 2.02f, 3.52f), P(f, 4.52f, 2.02f, 3.52f)'),
 ('(void)k; g.lamp({e * 4.62f, 1.3f, 3.18f}, .20f); }',
  '(void)k; const float u0 = e < 0 ? -X : 2.62f, u1 = e < 0 ? -2.62f : X; g.quad({u0, 2.32f, FLOOR}, {u1, 2.32f, FLOOR}, {u1, 2.32f, zc}, {u0, 2.32f, zc}, WL, .34f); g.quad({e * 3.62f + .22f, 2.14f, FLOOR}, {e * 3.62f + .22f, 2.32f, FLOOR}, {e * 3.62f + .22f, 2.32f, zc}, {e * 3.62f + .22f, 2.14f, zc}, WL); g.quad({e * 3.62f - .22f, 2.32f, FLOOR}, {e * 3.62f - .22f, 2.14f, FLOOR}, {e * 3.62f - .22f, 2.14f, zc}, {e * 3.62f - .22f, 2.32f, zc}, WL); g.quad({e * 3.62f - .22f, 2.14f, FLOOR}, {e * 3.62f + .22f, 2.14f, FLOOR}, {e * 3.62f + .22f, 2.14f, zc}, {e * 3.62f - .22f, 2.14f, zc}, WL); g.box({e * 4.52f - .20f, 1.96f, 2.98f}, {e * 4.52f + .20f, 2.32f, 3.10f}, {176, 150, 112}); g.lamp({e * 4.52f, 2.12f, 3.20f}, .13f); }'),
 # surrounds: neutral pale stone, soot where the film has it
 ('ck::blend({255, 251, 243}, {226, 208, 182}, (p.z - 1.2f) / 2.6f)', 'ck::blend({250, 251, 250}, {232, 220, 200}, (p.z - 1.2f) / 2.6f)'),
 ('ck::blend({255, 253, 248}, {240, 230, 212}, (p.z - 2.f) / 1.8f)', 'ck::blend({242, 246, 252}, {240, 240, 238}, (p.z - 2.f) / 1.8f)'),
 ('b.tint = {232, 222, 206}; b.box({-a - .06f, -.05f, h + o}, {a + .06f, .02f, h + o + .20f}, L, 8 | 16 | 32);', 'ck::dye(b, 0, [=](vec3 p) { return p.z < h ? Tint{255, 255, 255} : Tint{226, 214, 198}; }); b.tint = {206, 192, 172}; b.box({-a - .06f, -.05f, h + o}, {a + .06f, .02f, h + o + .20f}, L, 8 | 16 | 32);'),
 ('pane(w, f, x - hw + .07f, x + hw - .07f, yw + .04f, .16f, HT[0] - .07f, {216, 214, 206}); }',
  '''pane(w, f, x - hw + .07f, x + hw - .07f, yw + .04f, .16f, HT[0] - .07f, {216, 214, 206});
        on(w, f); const float q = e > 0 ? 1.f : .32f, h = HT[0]; const Tint B0{209, 200, 190}; auto soot2 = [&](float d, float z, float s, int k) { const float n = ck::cloud((s < 0 ? 9.f : 0.f) + d * 34, z * .7f, k), u = clampf((z - .15f) / 1.3f, 0, 1), m = s < 0 ? 1.15f - d * 2.4f : .85f - d * 3.2f; return s < 0 ? ck::blend(B0, {74, 70, 72}, q * u * clampf(m * (.45f + .8f * n), 0, .92f)) : ck::blend(B0, {148, 130, 104}, q * u * clampf(m * (.4f + .9f * n), 0, .8f)); };      // soot in runs on the flats of the surround, black to the left and brown to the right, thick under the head (814 s)
        const float D[3][3] = {{.004f, .130f, .0165f}, {.136f, .282f, .0335f}, {.288f, .370f, .0565f}}; for (int j = 0; j < 3; j++) { for (int s = -1; s <= 1; s += 2) skin(b, s < 0 ? x - hw - D[j][1] : x + hw + D[j][0], s < 0 ? x - hw - D[j][0] : x + hw + D[j][1], 0, h, -D[j][2], 6, 20, [&](float X, float Z) { return soot2(std::fabs(X - x) - hw, Z, float(s), 70 + j); });
            skin(b, x - hw - D[j][0], x + hw + D[j][0], h + D[j][0], h + D[j][1], -D[j][2], 26, 3, [&](float X, float Z) { const float n = ck::cloud(X * 5 + 3, Z * 2.2f, 80 + j), c = 1.f - std::pow(std::fabs(X - x) / (hw + .3f), 4.f); return ck::blend(B0, {66, 64, 68}, q * clampf((.30f + 1.0f * n) * c * (1.1f - .25f * j), 0, .92f)); }); } off(w); }'''),
])
