p='src/b_low.cpp'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)>=1,(a[:100],s.count(a)); s=s.replace(a,b) if n==0 else s.replace(a,b,n)
# undersides: neutral and dark, not the brown of the raw scan
R('ring(w, P, {{0, 0}, {0, .20f}, {.03f, .21f}','ring(w, P, {{0, 0}, {0, .20f}, {.03f, .21f}')
R('{.04f, 1.80f}, {.14f, 1.98f}, {.20f, 2.06f}, {.66f, 2.08f}}, ZA, L, T);','{.04f, 1.80f}, {.14f, 1.98f}, {.20f, 2.06f}}, ZA, L, T); ring(w, P, {{.20f, 2.06f}, {.66f, 2.08f}}, ZA, L, SOF);')
R('CARVE{118, 114, 110}, DOME','CARVE{112, 109, 107}, SOF{104, 116, 140}, DOME')
R('m.tint = TW; m.quad({-XI, yb, zc}, {XI, yb, zc}, {XI, ya, zc}, {-XI, ya, zc}, L); m.quad({-XP, YF, zs}','m.tint = SOF; m.quad({-XI, yb, zc}, {XI, yb, zc}, {XI, ya, zc}, {-XI, ya, zc}, L); m.tint = {168, 182, 212}; m.quad({-XP, YF, zs}')
R('for (int k = 0; k < 10; k++) { float a = std::max(cx[k] - .50f, -XI)','m.tint = {150, 160, 184}; for (int k = 0; k < 10; k++) { float a = std::max(cx[k] - .50f, -XI)')
# leaf rows stand clear of the plain profile
R('rowOf(w, P, ZA + .645f, 1.f, .06f, "low_leaf", CARVE, 1.05f);','rowOf(w, P, ZA + .64f, 1.f, .105f, "low_leaf", CARVE, 1.12f);')
R('rowOf(w, D, 61.75f, 1.f, .085f, "low_leaf", CARVE); rowOf(w, D, 62.80f, 1.f, .04f, "low_egg", CARVE, 1.f);','rowOf(w, D, 61.74f, 1.f, .125f, "low_leaf", inkOf(CARVE, 1.35f)); rowOf(w, D, 62.72f, 1.f, .055f, "low_egg", CARVE, .92f);')
# the frieze is stained a warm brown
R('        text3d(w, "low_txt_frieze"','''        grime(w, P, ZA + .905f, ZA + 1.77f, 4, .16f, {226, 215, 196}, L, [](float x, float v) { return .80f + .20f * noise2(x * .55f, v * 1.2f + 2) - .14f * smoothstep(.55f, .9f, noise2(x * 2.6f, 4)) * v - .10f * smoothstep(.3f, 0.f, v) + .30f * smoothstep(.70f, .78f, noise2(x * 3.3f, 11)) * v; });
        text3d(w, "low_txt_frieze"''')
R('"low_txt_frieze", {0, YF - .012f, 62.44f}, 0, {112, 106, 102})','"low_txt_frieze", {0, YF - .012f, 62.45f}, 0, {104, 92, 84})'); R('62.47f}, 0, {112, 106, 102})','62.47f}, 0, {104, 92, 84})',0)
R('{ float j = std::fabs(x / 1.52f','{ float lo = noise2(x * .17f + 9, 1); float j = std::fabs(x / 1.52f'); R('> .35f) + .25f * smoothstep(.62f, .8f, noise2(x * 1.3f, 5)); });','> .55f) * smoothstep(.3f, .7f, lo) + .25f * smoothstep(.62f, .8f, noise2(x * 1.3f, 5)); });')
# lamps' green runs: colours blended into the wall
i=s.index('grime(w, {{{x - .20f, YB - .30f}'); j=s.index('> .33f; }); }',i)+len('> .33f; }); }')
s=s[:i]+'''grime(w, {{{x - .34f, YB - .30f}, {x + .34f, YB - .30f}}, false}, 52.6f, 54.75f, 8, .048f, {255, 255, 255}, L, [](float u, float v) { float e = std::fabs(u - .34f) / .34f, k = smoothstep(1.f, .2f, e * (.75f + .5f * noise2(u * 9, 2))) * smoothstep(.0f, .75f, v) * (.55f + .45f * noise2(u * 26, v * .8f)); auto q = [](float a) { return a * a / 65025.f; }; vec3 a{q(246), q(240), q(232)}, g{q(128), q(178), q(142)}; return a + (g - a) * k; }); }'''+s[j:]
# porch windows: dark upper sashes, shades few and brownish; brown blinds in the south rooms
R('const Tint col[4] = {{158, 164, 160}, {140, 150, 146}, {132, 128, 118}, {120, 98, 88}};','const bool porch = *kind == \'P\' || *kind == \'Q\', south = p.y < -17 && !porch; if (porch) c = h0 < .52f ? 0 : h0 < .66f ? 1 : h0 < .84f ? 2 : 3; const Tint col[4] = {porch || south ? Tint{126, 104, 88} : Tint{158, 162, 160}, porch ? Tint{146, 146, 142} : south ? Tint{118, 84, 62} : Tint{140, 148, 146}, {132, 128, 118}, {120, 98, 88}};')
# octagon and drum
R('rowOf(w, O, zw + 1.94f, 1.68f, .58f, "low_crest_b", TD, 1, 1.4f);','rowOf(w, O, zw + 1.94f, 1.68f, .58f, "low_crest_b", {196, 192, 186}, 1, 1.4f);'); R('"low_acro_b", TD, .9f)','"low_acro_b", {190, 186, 180}, .9f)')
i=s.index('    { const std::vector<vec2> p{{15.20f, 0}, {15.20f, 1.55f}'); j=s.index('w.put("low_tiles"',i)
s=s[:i]+'''    { const std::vector<vec2> p0{{15.20f, 0}, {15.20f, 1.55f}, {15.26f, 1.57f}, {15.28f, 1.72f}, {15.42f, 1.92f}, {15.62f, 1.96f}, {15.62f, 2.16f}, {15.66f, 2.20f}}, p1{{15.66f, 2.20f}, {15.66f, 2.40f}, {15.40f, 2.44f}, {14.47f, 2.46f}, {14.47f, 3.10f}, {14.51f, 3.12f}, {14.51f, 3.18f}, {13.80f, 3.20f}, {13.80f, 3.76f}, {13.84f, 3.78f}, {13.84f, 3.84f}, {13.09f, 3.86f}, {13.09f, 4.38f}, {13.13f, 4.40f}, {13.13f, 4.46f}, {12.47f, 4.48f}, {12.47f, 4.87f}, {12.51f, 4.89f}, {12.51f, 4.95f}, {11.80f, 5.02f}}; m.frame({0, 0, 0}); m.tint = T; m.lathe(p0, 96, {0, 0, 77.05f}, L, 0, 2 * PI, false); m.tint = {168, 166, 164}; m.lathe(p1, 96, {0, 0, 77.05f}, L, 0, 2 * PI, false); m.tint = {74, 74, 76}; m.lathe({{15.50f, 2.42f}, {15.50f, 2.60f}, {15.40f, 2.62f}, {15.30f, 2.44f}}, 96, {0, 0, 77.05f}, M_PAINT, 0, 2 * PI, false); m.tint = {};
      grime(w, Path{[] { std::vector<vec2> q; for (int k = 0; k < 96; k++) { float a = 2 * PI * k / 96; q.push_back({15.205f * std::cos(a), 15.205f * std::sin(a)}); } return q; }(), true}, 77.25f, 78.58f, 3, .34f, T, L, [](float x, float v) { return 1 - .45f * smoothstep(.55f, .85f, noise2(x * .9f, 3) * .6f + noise2(x * 3.7f, 5) * .4f) * v - .18f * v * v; });
      '''+s[j:]
R('const int N = 56; for (int k = 0; k < N; k++) { float a = 2 * PI * k / N','const int N = 84; for (int k = 0; k < N; k++) { float a = 2 * PI * k / N'); R('15.3f * std::sin(a), 79.45f}, Q{15.3f * std::cos(c), 15.3f * std::sin(c), 79.45f}; m.cyl(P, P + vec3{0, 0, 1.12f}','15.3f * std::sin(a), 79.50f}, Q{15.3f * std::cos(c), 15.3f * std::sin(c), 79.50f}; m.cyl(P, P + vec3{0, 0, .74f}'); R('for (float z : {.40f, .76f, 1.12f}) m.cyl(P','for (float z : {.42f, .74f}) m.cyl(P')
# the great lunettes: dark panes, pale lattice
R('{R * std::cos(b), .06f, R * std::sin(b)}, M_GLASS); } m.tint = {150, 146, 136};','{R * std::cos(b), .06f, R * std::sin(b)}, M_GLASS); } for (auto& v : m.v) v.ex[3] = 18; m.tint = {204, 202, 200};')
R('w.put("low_lunette", fp(f, x, .52f, zs), f.yaw);','w.put("low_lunette", fp(f, x, .52f, zs), f.yaw, .001f, 3.f);')
R('for (size_t i = v0; i < m.v.size(); i++) m.v[i].ex[3] = 17; m.tint = {70, 68, 70};','for (size_t i = v0; i < m.v.size(); i++) m.v[i].ex[3] = 18; m.tint = {70, 68, 70};')
R('{222, 224, 222}); w.put("low_over"','{238, 240, 234}); w.put("low_over"'); R('w.put("low_column", {cx[k], YC, ZF}, 0, 0, 0, T);','w.put("low_column", {cx[k], YC, ZF}, 0, 0, 0, {250, 248, 246});')
R('m.tint = {186, 190, 196};\n    for (int k = 0; k < n; k++) { vec3 a{I.p','m.tint = {214, 214, 212};\n    for (int k = 0; k < n; k++) { vec3 a{I.p')
# slabs of the porch wall differ more
R('for (auto v : c.v) { v.ex[3] = 3;','bool in = big && c.v[0].p.y > YC + .7f && std::fabs(c.v[0].p.x) < XI + .05f && c.v[0].p.y < YB + 1 && c.v[0].p.z < 62.2f; float warm = in ? (tone - .955f) / .06f : 0; if (in) tone = .80f + .26f * std::fmod(warm * 7.3f, 1.f); for (auto v : c.v) { v.ex[3] = 3;')
R('(e == 2 ? .97f : e == 1 ? .985f : 1.f)','(e == 2 ? .97f - .09f * warm : e == 1 ? .985f - .02f * warm : 1.f)')
open(p,'w').write(s)
p='src/b_low_walls.h'; s=open(p).read()
R('m.v[i].ex[3] = s ? 14 : 17;','m.v[i].ex[3] = s ? 15 : 18;'); R('pane(-a, 0, v == 1 ? 14 : 17); pane(0, a, v == 0 ? 14 : 17);','pane(-a, 0, v == 1 ? 15 : 18); pane(0, a, v == 0 ? 15 : 18);')
R('{"Q", 1.50f, 2.55f, .62f, .95f, {186, 184, 180}}','{"Q", 1.50f, 2.55f, .62f, .95f, {104, 94, 90}}')
R('float c = std::sqrt(clampf(f(s0 + len * (i + U[q]) / N, float(j + V[q]) / rows), .02f, 1.1f)); for (int e = 0; e < 3; e++) m.v[v0 + q].c[e] = uint8_t(clampf(m.v[v0 + q].c[e] * c, 0, 255));','vec3 g = tone3(f(s0 + len * (i + U[q]) / N, float(j + V[q]) / rows)); const float ch[3] = {g.x, g.y, g.z}; for (int e = 0; e < 3; e++) m.v[v0 + q].c[e] = uint8_t(clampf(m.v[v0 + q].c[e] * std::sqrt(clampf(ch[e], .02f, 1.1f)), 0, 255));')
R('struct All { bool','inline vec3 tone3(float f) { return {f, f, f}; }\ninline vec3 tone3(vec3 f) { return f; }\nstruct All { bool')
open(p,'w').write(s)
