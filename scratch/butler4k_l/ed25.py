P='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a56a5d1cf919fb7a4/'
f=P+'src/b_butler.cpp'; s=open(f).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# great cornice: bed and rows calmer
r('ZK + .035f, .12f, .155f, .085f, .05f, .10f, BEDD)','ZK + .035f, .12f, .155f, .085f, .035f, .10f, {104, 95, 87})'); r('BED{146, 134, 122}','BED{124, 114, 104}')
r('ZK + .485f, .905f, {200, 190, 178}, .5f)','ZK + .485f, .905f, {222, 212, 198}, .5f)')
r('leaves(w, p, ZC + .68f, .09f, {116, 106, 97})','leaves(w, p, ZC + .68f, .09f, {104, 96, 88})'); r('m.tint = {120, 108, 98}; m.quad({c + h, -.004f, 0}','m.tint = {176, 162, 150}; m.quad({c + h, -.004f, 0}')
# weave: the whole top row of brick stands .06 proud
r(', {57.45f, R(L, T)}, {60.65f, R(K, BK, "butler_dh", 1.25f, 2.20f, 57.90f, tr, false, .24f)}};\n    std::vector',', {57.45f, R(L, T)}}, tp{{60.65f, R(K, BK, "butler_dh", 1.25f, 2.20f, 57.90f, tr, false, .24f)}};\n    std::vector')
r(', {57.45f, R(L, T, "butler_dh", 1.25f, 2.49f, 53.38f, nullptr, false, .30f)}, {60.65f, R(K, BK, "butler_dh", 1.25f, 2.20f, 57.90f, tr, false, .24f)}};',', {57.45f, R(L, T, "butler_dh", 1.25f, 2.49f, 53.38f, nullptr, false, .30f)}};')
r('    if (!big) { wallWin(w, f, a, c, {m - o, m, m + o}, br, ZB, .06f, seed); }','    wallWin(w, f, a, c, {m - o, m, m + o}, tp, 57.45f, .06f, seed + 3); if (!big) { wallWin(w, f, a, c, {m - o, m, m + o}, br, ZB, .06f, seed); }')
r('for (int s = -1; s <= 1; s += 2) for (int k = 0; k < 2; k++) { q.m.tint = k ? BK : T; q.m.box({s < 0 ? m - h : m + h - .01f, 0, k ? 57.45f : ZB}, {s < 0 ? m - h + .01f : m + h, .08f, k ? 60.65f : 57.45f}, k ? K : L,','for (int s = -1; s <= 1; s += 2) { q.m.tint = T; q.m.box({s < 0 ? m - h : m + h - .01f, 0, ZB}, {s < 0 ? m - h + .01f : m + h, .08f, 57.45f}, L,')
# small windows of the ground storey: one tall opening, two windows and a pale panel with three fillets between
a=s.index('    auto small = [&]'); b=s.index('    const float yd = east',a)
s=s[:a]+'''    auto small = [&](float y0, float y1, const std::vector<float>& c, int seed) { sp(y0, y1, a, b); std::vector<Win> v; for (float q : c) v.push_back({X(q), .575f, 42.67f, 46.47f, nullptr}); strip(w, f, a, b, ZG, ZL + .1f, v, L, T, 0, .32f, seed); int n = seed;
        for (float y : c) { w.put("butler_slide", fp(f, X(y), .25f, 43.40f), f.yaw, .575f, .73f, SASHB, 1, hash1(float(++n))); w.put("butler_slide", fp(f, X(y), .25f, 45.77f), f.yaw, .575f, .70f, SASHB, 1, hash1(float(++n))); }
        Fr q(w, f, {206, 210, 214}); for (float y : c) { const float x = X(y); auto bar = [&](float z0, float z1, float d) { q.m.box({x - .575f, d, z0}, {x + .575f, .34f, z1}, M_PAINT, 1 | 2 | 8); }; bar(44.13f, 45.07f, .20f); bar(44.99f, 45.075f, .165f); bar(44.90f, 44.94f, .182f); bar(44.82f, 44.85f, .188f); q.m.tint = {214, 206, 196}; q.m.box({x - .575f, -.012f, 42.60f}, {x + .575f, .25f, 42.68f}, L, 8 | 16); q.m.tint = {206, 210, 214}; } };
'''+s[b:]
# attic storey: sunk panels in the pilasters, a foot moulding that runs on between the frames, a small cornice over every frame
a=s.index('      for (int k = 0; k < 14; k++) { const float x = C(k) - .1f; block(w, g, x - .475f'); b=s.index('\n',a)
s=s[:a]+'''      for (int k = -7; k <= 7; k++) { const float x = X(k); block(w, g, x - 1.13f, x + 1.13f, 65.47f, 65.50f, .055f, {150, 141, 132}); block(w, g, x - 1.13f, x + 1.13f, 65.50f, 65.55f, .085f, TA); for (int s = -1; s <= 1; s += 2) block(w, g, x + s * 1.10f - .02f, x + s * 1.10f + .02f, 64.93f, 65.47f, .05f, TA); }
      auto pil = [&](float x, float h, int k) { const float d = .82f + .18f * hash1(k * 3.7f); auto S = [&](float q) { q *= d; return Tint{uint8_t(TA.r * q), uint8_t(TA.g * q), uint8_t(TA.b * q)}; }; const float e = std::min(.36f, h * .8f);
          block(w, g, x - h, x + h, 62.6f, 66.08f, .065f, TA, 8 | 16 | 32); for (int s = -1; s <= 1; s += 2) { block(w, g, x + s * (h + e) / 2 - (h - e) / 2, x + s * (h + e) / 2 + (h - e) / 2, 63.02f, 66.08f, .105f, TA, 8 | 16 | 32); block(w, g, x + s * (e - .025f) - .025f, x + s * (e - .025f) + .025f, 63.10f, 65.72f, .084f, TA, 8 | 16 | 32); }
          block(w, g, x - e, x + e, 65.72f, 66.08f, .105f, TA, 8 | 32); block(w, g, x - h - .015f, x + h + .015f, 65.80f, 65.835f, .122f, TA); block(w, g, x - h - .02f, x + h + .02f, 65.97f, 66.08f, .128f, TA, 8 | 32);
          block(w, g, x - h - .05f, x + h + .05f, 62.6f, 62.87f, .15f, S(.60f)); block(w, g, x - h - .075f, x + h + .075f, 62.87f, 62.935f, .175f, S(.88f)); block(w, g, x - h - .03f, x + h + .03f, 62.935f, 63.02f, .13f, S(.62f)); block(w, g, x - e - .05f, x + e + .05f, 63.02f, 63.09f, .115f, S(.66f)); block(w, g, x - e, x + e, 63.09f, 63.13f, .095f, S(.72f));
          grime(w, g, x - e + .05f, x + e - .05f, 63.13f, 64.2f, -.067f, 8, 8, TA, [&](float u, float z) { const float t = clampf((z - 63.13f) / 1.07f, 0, 1), q = clampf((1 - t) * (1 - t) * (.35f + .45f * nz2(u * 5 + k, z * 3, 71)) + .10f * nz2(u * 2, z * 1.3f + k, 72), 0, .6f); return vec3{1 - .80f * q, 1 - .78f * q, 1 - .76f * q}; }); };
      for (int k = 0; k < 14; k++) { const float x = C(k) - .1f; pil(x, .475f, k); for (int s = -1; s <= 1; s += 2) { const float u = x + s * .69f; block(w, g, u - .155f, u + .155f, 62.6f, 62.87f, .045f, {126, 121, 116}); block(w, g, u - .155f, u + .155f, 62.87f, 62.93f, .07f, {182, 174, 165}); } } for (int s = -1; s <= 1; s += 2) for (vec2 u : {vec2{27.27f, 28.0f}, vec2{26.27f, 26.75f}}) pil(g.len / 2 + s * (u.x + u.y) / 2, (u.y - u.x) / 2, 40 + s);'''+s[b:]
# its cornice: soiled corona and cyma, light parapet, grey coping
r('{.05f, -.03f}, {.05f, .02f}, {.10f, .03f}, {.10f, .20f}, {.16f, .23f}, {.34f, .25f}, {.34f, .40f}, {.38f, .43f}, {.42f, .52f}, {.42f, .57f}, {.12f, .62f}, {.12f, .98f}, {.18f, .99f}, {.18f, 1.17f}, {-.45f, 1.19f}, {-.45f, .4f}}, 66.08f, L, TA);','{.05f, -.03f}, {.05f, .02f}, {.10f, .03f}, {.10f, .20f}, {.16f, .23f}, {.34f, .25f}, {.34f, .40f}, {.38f, .43f}, {.42f, .52f}, {.42f, .57f}, {.12f, .62f}, {.12f, .98f}, {.18f, .99f}, {.18f, 1.17f}, {-.45f, 1.19f}, {-.45f, .4f}}, 66.08f, L, TA); ringAt(w, p.p, false, {{.343f, .248f}, {.343f, .40f}, {.383f, .43f}, {.423f, .52f}, {.423f, .573f}, {.12f, .624f}}, 66.08f, L, {136, 134, 134}); ringAt(w, p.p, false, {{.183f, .99f}, {.183f, 1.174f}, {-.05f, 1.193f}}, 66.08f, L, {168, 164, 160});')
open(f,'w').write(s)
