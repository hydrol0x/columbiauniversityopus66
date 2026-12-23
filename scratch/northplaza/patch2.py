import re
p='src/area_uppercampus.cpp'; t=open(p).read()
i=t.index('if (e > 0) std::reverse(q.begin(), q.end()); \n'); j=t.index('(void)0; m.poly(q, M_GRANITE); }',i)
t=t[:i]+'if (e < 0) std::reverse(q.begin(), q.end()); m.poly(q, M_GRANITE); }'+t[j+len('(void)0; m.poly(q, M_GRANITE); }'):]
open(p,'w').write(t)
p='src/area_northplaza.cpp'; t=open(p).read()
def s(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:100]); t=t.replace(a,b)
s('const Tint BT{196, 128, 116}, CAP{226, 218, 206};','const Tint BT{208, 182, 180}, CAP{234, 231, 226};')
# tables, planters, bins
s('stand("np_planter", -9.62f, 153.05f, 21); stand("np_planter", -2.3f, 153.98f, 0); stand("np_planter", 4.75f, 153.95f, 3);','stand("np_planter", -10.05f, 152.93f, 23); stand("np_planter", -2.65f, 154.05f, 0); stand("np_planter", 3.95f, 154.05f, 2);')
s('stand("np_chest", -26.45f, 176.2f, 90);','stand("np_chest", -26.65f, 174.9f, 0);')
s('{-31.7f, 144.2f, 10}, {-31.7f, 141.2f, 40}','{-32.2f, 141.95f, 35}')
s('bin(1, 1.2f, 153.85f, 180); bin(2, 2.05f, 153.82f, 180); bin(0, 6.35f, 153.95f, 176); bin(0, 39.45f, 159.82f, 196); bin(1, 38.75f, 159.84f, 188); bin(2, 38.05f, 159.80f, 176);','bin(1, -.35f, 154.0f, 180); bin(2, .42f, 154.0f, 180); bin(0, 1.2f, 154.02f, 180); bin(1, 4.95f, 154.2f, 180); bin(0, 6.12f, 153.95f, 176); bin(0, 40.2f, 159.84f, 196); bin(1, 39.5f, 159.86f, 188); bin(2, 38.8f, 159.84f, 176);')
# hooded lights
i=t.index('    for (float y : {165.9f, 169.6f, 173.2f}) { const float x = 31.70f;'); j=t.index('\n',i)
t=t[:i]+'''    for (float y : {166.0f, 169.7f, 173.4f}) { const float x = 31.21f, h = .115f; const Tint HD{40, 34, 32}; quadW(w, {x, y + h, 47.06f}, {x, y - h, 47.06f}, {x + .13f, y - h, 46.99f}, {x + .13f, y + h, 46.99f}, M_PAINT, HD); quadW(w, {x + .13f, y - h, 46.955f}, {x + .13f, y + h, 46.955f}, {x + .13f, y + h, 46.99f}, {x + .13f, y - h, 46.99f}, M_PAINT, HD); quadW(w, {x + .02f, y - h + .012f, 46.83f}, {x + .02f, y + h - .012f, 46.83f}, {x + .125f, y + h - .012f, 46.957f}, {x + .125f, y - h + .012f, 46.957f}, M_LAMPGLOW, {255, 170, 90});
        for (float e : {-h, h}) { const vec3 a{x, y + e, 46.83f}, b{x + .13f, y + e, 46.955f}, c{x + .13f, y + e, 46.99f}, d{x, y + e, 47.06f}; if (e < 0) quadW(w, a, b, c, d, M_PAINT, HD); else quadW(w, d, c, b, a, M_PAINT, HD); } light(w, {x + .20f, y, 46.78f}, {1.f, .55f, .22f}, 60, 3); }'''+t[j:]
s('    terraceSlabs(w); seams(w);\n','    terraceSlabs(w); terraceRail(w); ledge(w); seams(w);\n')
s('// white sealant along the edges of some of the concrete','''// aluminium handrail inside the parapet of the terrace: flat oval bars end to end on bent straps, each strap on a square plate (608, 616)
void terraceRail(World& w) {
    auto& m = w.st; const Tint AL{226, 230, 234}, PL{196, 198, 200}; const vec2 K[3] = {{30.625f, 185.7f}, {30.625f, 198.62f}, {118.05f, 198.62f}}; const float O = .165f, Z = 47.365f;
    for (int s = 0; s < 2; s++) { const vec2 a = K[s], b = K[s + 1], d = normalize(b - a), n{d.y, -d.x}; const float L = length(b - a) - (s ? 0 : O), u0 = s ? O : 0; m.frame({a.x, a.y, 0}, std::atan2(d.y, d.x)); (void)n;      // here x runs along the rail and -y points into the terrace
        const int bars = std::max(1, int((L - u0) / 5.1f + .5f)); const float bl = (L - u0) / bars; m.tint = AL; for (int k = 0; k < bars; k++) { const float x0 = u0 + bl * k + (k ? .010f : -.02f), x1 = u0 + bl * (k + 1) - (k + 1 < bars ? .010f : -.02f), dz = (k & 1) * .004f; const int N = 14; for (int i = 0; i < N; i++) { const float p = 2 * PI * i / N, q = 2 * PI * (i + 1) / N; auto at = [&](float x, float g) { return vec3{x, -O - .043f * std::cos(g), Z + dz + .020f * std::sin(g)}; }; const size_t v0 = m.v.size(); m.quad(at(x0, q), at(x1, q), at(x1, p), at(x0, p), M_ALU); for (size_t v = v0; v < m.v.size(); v++) { const float g = v - v0 == 0 || v - v0 == 1 ? q : p; const vec3 o = normalize(vec3{0, -std::cos(g) / .043f, std::sin(g) / .020f}); m.v[v].n = packN({d.x * o.x - d.y * o.y, d.y * o.x + d.x * o.y, o.z}); } }
            for (int e = 0; e < 2; e++) { std::vector<vec3> c; for (int i = 0; i < N; i++) { const float g = 2 * PI * i / N * (e ? -1 : 1); c.push_back({e ? x1 : x0, -O - .043f * std::cos(g), Z + dz + .020f * std::sin(g)}); } m.poly(c, M_ALU); } }
        const int cnt = int((L - u0 - .5f) / .85f + .5f); for (int k = 0; k <= cnt; k++) { const float x = u0 + .23f + (L - u0 - .46f) * k / cnt; m.tint = PL; m.box({x - .055f, -.012f, 46.96f}, {x + .055f, 0, 47.09f}, M_ALU, 0); const vec2 S[5] = {{-.010f, 47.015f}, {-.055f, 47.015f}, {-.085f, 47.03f}, {-.105f, 47.07f}, {-O - .005f, Z - .012f}}; m.tint = AL; for (int i = 0; i < 4; i++) { const vec2 p = S[i], q = S[i + 1], e = normalize(q - p), f = vec2{-e.y, e.x} * .005f; auto V = [&](vec2 c, float s2) { return vec3{x + s2 * .019f, c.x, c.y}; }; const vec2 r[4] = {p - f, q - f, q + f, p + f}; m.quad(V(r[0], -1), V(r[1], -1), V(r[1], 1), V(r[0], 1), M_ALU); m.quad(V(r[3], 1), V(r[2], 1), V(r[2], -1), V(r[3], -1), M_ALU); m.quad(V(r[0], 1), V(r[1], 1), V(r[2], 1), V(r[3], 1), M_ALU); m.quad(V(r[3], -1), V(r[2], -1), V(r[1], -1), V(r[0], -1), M_ALU); } } }
    m.frame({0, 0, 0}); m.tint = {};
}
// roof covering between the brick wall along Schapiro's walk and the balustrade of the reading room: wet, blue-grey, level with the coping (548, 552, 564)
void ledge(World& w) {
    const vec2 RC{.27f, 125.8f}; const vec2 F[] = {{23.2f, 141.6f}, {21.8f, 143.4f}, {19.2f, 146.2f}, {17, 148.1f}, {14.6f, 149.8f}, {11.9f, 151.4f}, {8.6f, 152.6f}, {5.5f, 153.25f}, {4.0f, 153.4f}, {.3f, 153.5f}, {-3.4f, 153.4f}, {-5, 153.25f}, {-8, 152.7f}, {-11.5f, 151.6f}, {-14.5f, 150.3f}, {-17.4f, 148.1f}, {-19.9f, 145.0f}, {-23.0f, 140.4f}}; const int n = int(sizeof F / sizeof *F);
    for (int k = 0; k + 1 < n; k++) for (int e = 0; e < 3; e++) { const vec2 a = mix(F[k], F[k + 1], e / 3.f), b = mix(F[k], F[k + 1], (e + 1) / 3.f); auto in = [&](vec2 p) { return RC + normalize(p - RC) * 26.7f; }; auto ou = [&](vec2 p) { return p - normalize(p - RC) * .12f; }; const vec2 q[4] = {in(a), ou(a), ou(b), in(b)}; const uint8_t g = uint8_t(150 + (k * 37 + e * 17) % 22); quadW(w, {q[0].x, q[0].y, 47.79f}, {q[1].x, q[1].y, 47.77f}, {q[2].x, q[2].y, 47.77f}, {q[3].x, q[3].y, 47.79f}, M_AGGREGATE, {uint8_t(g - 26), uint8_t(g - 4), g}); }
}
// white sealant along the edges of some of the concrete''')
# ---- plants
s('put("np_goldtree", -26.75f, 168.65f, 1.0f, {}, 1.02f);','put("np_goldtree", -26.75f, 168.65f, 1.35f, {}, 1.02f);')
s('for (int k = 0; k < 210; k++) { const int c = k < 86 ? 0 : k < 110 ? 1 : k < 160 ? 2 : 3;','for (int k = 0; k < 132; k++) { const int c = k < 24 ? 0 : k < 36 ? 1 : k < 84 ? 2 : 3;')
s('put(u < .46f ? "np_lowherb" : u < .86f ? "np_deadstems" : "np_azalea", x, y, u < .46f ? g.range(1.0f, 1.7f) : u < .86f ? g.range(.55f, .95f) : g.range(.6f, .9f), u < .46f ? Tint{uint8_t(214 + g.i(40)), 255, uint8_t(214 + g.i(40))} : Tint{});','put(u < .40f ? "np_lowherb" : u < .80f ? "np_stalks" : u < .92f ? "np_drystalks" : "np_blueherb", x, y, u < .40f ? g.range(.9f, 1.4f) : g.range(.65f, 1.05f), u < .40f ? Tint{uint8_t(200 + g.i(40)), 240, uint8_t(200 + g.i(40))} : u < .80f ? Tint{196, 172, 150} : u < .92f ? Tint{186, 160, 128} : Tint{170, 214, 214});')
s('put("np_cover", -35.0f + (k % 7) * .78f + g.range(-.16f, .16f), k < 7 ? 137.7f + g.range(-.15f, .15f) : 136.6f + g.range(-.2f, .2f), g.range(.13f, .24f), {uint8_t(226 + g.i(29)), 255, 120});','put("np_cover", (k < 7 ? -33.7f : -35.7f) + g.range(-.16f, .16f), 134.5f + (k % 7) * .46f + g.range(-.1f, .1f), g.range(.24f, .40f), {uint8_t(200 + g.i(40)), 255, 110});')
s('{"np_azalea", "azalea", .62f, .80f}','{"np_azalea", "azalea", .62f, .80f}, {"np_stalks", "canes", .40f, .62f}, {"np_drystalks", "fall", .30f, .50f}, {"np_blueherb", "leucothoe", .40f, .60f}')
s('put(k % 3 == 0 && w.proto("rv_buff") >= 0 ? "rv_buff" : k % 3 == 1 ? "np_deadstems" : "np_lowherb", x, y,','put(k % 3 == 0 && w.proto("rv_buff") >= 0 ? "rv_buff" : k % 3 == 1 ? "np_stalks" : "np_lowherb", x, y,')
s('for (float x = 21.9f; x < 26.2f; x += .8f) for (int r = 0; r < 2; r++) put("np_hydrangea", x + g.range(-.12f, .12f) + r * .3f, 163.35f + r * .75f, g.range(.92f, 1.12f)); for (int k = 0; k < 34; k++) put("np_lowherb", g.range(26.3f, 31.0f), g.range(163.0f, 164.6f), g.range(1.0f, 1.5f));',
  'for (float x = 21.6f; x < 25.0f; x += .55f) for (int r = 0; r < 2; r++) put("np_hydrangea", x + g.range(-.12f, .12f) + r * .25f, 162.3f + r * .62f, g.range(1.0f, 1.25f), {232, 176, 160}, .25f); for (int k = 0; k < 30; k++) put("np_lowherb", g.range(25.6f, 30.2f), g.range(162.1f, 163.8f), g.range(1.0f, 1.5f)); for (int k = 0; k < 6; k++) put("np_stalks", g.range(24.6f, 26.4f), g.range(162.2f, 163.4f), g.range(.9f, 1.3f), {200, 176, 150});')
s('{{-9.62f, 153.05f, 21, 0}, {-2.3f, 153.98f, 0, 0}, {4.75f, 153.95f, 3, 0},','{{-10.05f, 152.93f, 23, 0}, {-2.65f, 154.05f, 0, 0}, {3.95f, 154.05f, 2, 0},')
s('{32.28f, 168.95f, 2, 1}','{31.88f, 167.30f, 2, 1}')
s('put("np_bareshrub", q[0], q[1], g.range(.85f, 1.0f), {}, z);','put("np_bareshrub", q[0], q[1], q[3] > 0 ? g.range(.85f, 1.0f) : g.range(1.25f, 1.45f), {}, z);')
# lawn of the engineering plaza
i=t.index('      const vec2 c{35.2f, 153.0f}; for (float a = -1.0f;'); j=t.index('    // raised bed along Schapiro',i)
t=t[:i]+'''      const vec2 c{36.30f, 153.22f}; for (float a = -1.22f; a < 1.23f; a += .085f) { const float r = 4.02f + g.range(-.06f, .06f), s = g.range(.36f, .42f); plant(w, "box", c.x + r * std::cos(a), c.y + r * std::sin(a), s, g.range(.60f, .70f), {uint8_t(186 + g.i(30)), uint8_t(196 + g.i(30)), 160}); }      // low hedge that just looks over the back of the bench
      for (float e : {-1.f, 1.f}) for (vec2 p : {vec2{1.95f, 3.75f}, vec2{2.55f, 3.55f}, vec2{1.95f, 4.35f}, vec2{2.65f, 4.25f}, vec2{3.2f, 3.6f}}) plant(w, "box", c.x + p.x, c.y + e * p.y, g.range(.46f, .56f), g.range(.72f, .84f), {uint8_t(170 + g.i(26)), uint8_t(186 + g.i(26)), 150}); }
'''+t[j:]
s('for (float y = 163.3f; y < 174.9f; y += .85f) for (int r = 0; r < 2; r++) put("np_yew", 28.5f + r * .95f + g.range(-.12f, .12f), y + r * .4f, r ? g.range(.80f, .98f) : g.range(1.0f, 1.25f));','for (float y = 164.6f; y < 175.0f; y += .85f) for (int r = 0; r < 2; r++) put("np_yew", 28.35f + r * .85f + g.range(-.12f, .12f), y + r * .4f, r ? g.range(.80f, .95f) : g.range(1.0f, 1.2f), {uint8_t(150 + g.i(24)), uint8_t(160 + g.i(24)), 140});')
s('for (float y = 163.3f; y < 175.0f; y += .215f) for (int r = 0; r < 3; r++) put("np_liriope", 30.40f + r * .27f','for (float y = 162.2f; y < 175.1f; y += .215f) for (int r = 0; r < 3; r++) put("np_liriope", 29.72f + r * .26f')
s('w.v','w.v',t.count('w.v'))
open(p,'w').write(t)
