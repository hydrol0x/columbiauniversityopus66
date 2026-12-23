import re
p='src/b_hamilton.cpp'; s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:100]); s=s.replace(a,b)
rep('Tint soot(float a) { return {uint8_t(252 - 118 * a), uint8_t(251 - 122 * a), uint8_t(248 - 130 * a)}; }','Tint soot(float a) { return {uint8_t(242 - 128 * a), uint8_t(247 - 134 * a), uint8_t(255 - 146 * a)}; }')
s=s.replace('J0 - .012f}, {r.second, yy + .012f, J0 - .012f}, {r.second, yy + .012f, J0 + .014f}, {r.first, yy + .012f, J0 + .014f}','J0 - .05f}, {r.second, yy + .012f, J0 - .05f}, {r.second, yy + .012f, J0 + .06f}, {r.first, yy + .012f, J0 + .06f}')
s=s.replace('{x, FR + .012f, J0 - .012f}, {e, FR + .012f, J0 - .012f}, {e, FR + .012f, J0 + .014f}, {x, FR + .012f, J0 + .014f}','{x, FR + .012f, J0 - .05f}, {e, FR + .012f, J0 - .05f}, {e, FR + .012f, J0 + .06f}, {x, FR + .012f, J0 + .06f}')
s=s.replace('{a, .012f, J0 - .012f}, {e, .012f, J0 - .012f}, {e, .012f, J0 + .014f}, {a, .012f, J0 + .014f}','{a, .012f, J0 - .05f}, {e, .012f, J0 - .05f}, {e, .012f, J0 + .06f}, {a, .012f, J0 + .06f}')
rep('k == 0 ? .80f : .5f, k * 31.f','k == 0 ? 1.15f : .7f, k * 31.f'); rep('k == 0 ? .62f : .4f, k * 17.f','k == 0 ? 1.0f : .6f, k * 17.f')
rep('c.put("ham_mez", o.x, yy + .22f, 41.14f, o.hw, .43f, {170, 172, 170}, .034f);','c.in({120, 124, 126}); frameRectAt(b, o.x, o.hw, 40.70f, J6, yy + .20f); b.tint = {}; b.quad({o.x - o.hw, yy + .26f, 40.70f}, {o.x + o.hw, yy + .26f, 40.70f}, {o.x + o.hw, yy + .26f, J6}, {o.x - o.hw, yy + .26f, J6}, M_CARGLASS);')
rep('void soften(MeshBuilder& b, size_t v0)','void frameRectAt(MeshBuilder& b, float x, float hw, float z0, float z1, float y) { for (float a : {x - hw, x - .03f, x + hw - .06f}) b.box({a, y, z0}, {a + .06f, y + .07f, z1}, M_SASH, 8 | 16 | 32); for (float z : {z0, (z0 + z1) / 2, z1 - .06f}) b.box({x - hw, y + .005f, z}, {x + hw, y + .06f, z + .05f}, M_SASH, 1 | 2 | 8); }\nvoid soften(MeshBuilder& b, size_t v0)')
rep('LT{234, 232, 226}, LP{252, 252, 249}, LB{236, 234, 228}','LT{228, 231, 236}, LP{242, 246, 254}, LB{236, 234, 228}')
rep('BK{255, 250, 255}, BKD{216, 206, 216}','BK{216, 226, 255}, BKD{186, 190, 220}')
# astragal between the leaves
rep('        for (int s = -1; s <= 1; s += 2) { const float a = s < 0 ? -hw + .10f : .012f','        b.tint = RD2; b.box({-.03f, .015f, -hh + .02f}, {.03f, .06f, z(45.32f)}, M_WOOD, 8 | 16 | 32);\n        for (int s = -1; s <= 1; s += 2) { const float a = s < 0 ? -hw + .10f : .012f')
# medallion
a=s.index('    mk("ham_shield"'); b=s.index('    mk("ham_oval"'); s=s[:a]+r'''    mk("ham_shield", [](MeshBuilder& b, int l) {       // the college seal in a wreath, a colonnette at either side, a crest of scrolls round a shell above the cornice
        const int S = l ? 12 : 30; auto V = [](float a, float r, float y) { return vec3{r * std::cos(a), y, r * std::sin(a)}; }; auto ell = [&](vec3 c, vec3 r, int n = 8) { b.sphere(c, r, l ? 5 : n, M_LIMESTONE); };
        b.box({-.60f, -.035f, -.45f}, {.60f, .02f, .44f}, M_LIMESTONE, 8); const float r[9] = {.415f, .41f, .385f, .36f, .335f, .325f, .30f, .285f, 0}, y[9] = {-.03f, -.075f, -.10f, -.10f, -.075f, -.055f, -.055f, -.035f, -.045f}; for (int k = 0; k < S; k++) { float a0 = 2 * PI * k / S, a1 = 2 * PI * (k + 1) / S; for (int q = 0; q < 8; q++) b.quad(V(a0, r[q], y[q]), V(a1, r[q], y[q]), V(a1, r[q + 1], y[q + 1]), V(a0, r[q + 1], y[q + 1]), M_LIMESTONE); }
        for (int q = -1; q <= 1; q += 2) { float x = q * .515f; if (l) b.box({x - .045f, -.10f, -.36f}, {x + .045f, 0, .34f}, M_LIMESTONE); else { b.lathe({{.055f, -.36f}, {.055f, -.31f}, {.04f, -.29f}, {.045f, -.10f}, {.052f, -.08f}, {.045f, -.05f}, {.036f, .18f}, {.05f, .21f}, {.036f, .23f}, {.06f, .32f}, {.065f, .34f}}, 10, {x, -.05f, 0}, M_LIMESTONE); } b.box({x - .075f, -.12f, -.43f}, {x + .075f, 0, -.36f}, M_LIMESTONE, 8); b.box({x - .08f, -.13f, .34f}, {x + .08f, 0, .40f}, M_LIMESTONE, 8); for (int z = -1; z <= 1; z += 2) for (int k = 0; k < 3; k++) ell({q * (.33f + .035f * k), -.04f, z * (.39f - .06f * k)}, {.045f, .035f, .04f}); }
        // three seated figures under rays
        ell({0, -.055f, -.05f}, {.075f, .035f, .14f}); ell({0, -.075f, .115f}, {.036f, .032f, .043f}); for (int q = -1; q <= 1; q += 2) { ell({q * .13f, -.05f, -.10f}, {.055f, .03f, .105f}); ell({q * .125f, -.065f, .035f}, {.028f, .025f, .034f}); ell({q * .07f, -.075f, -.13f}, {.05f, .03f, .035f}); ell({q * .20f, -.04f, -.12f}, {.035f, .02f, .10f}); } b.box({-.22f, -.075f, -.235f}, {.22f, -.03f, -.20f}, M_LIMESTONE, 8); if (!l) for (int k = 0; k < 9; k++) { float a = PI * (.14f + .72f * k / 8); b.tube({V(a, .17f, -.045f), V(a, .265f, -.045f)}, .008f, 4, M_LIMESTONE); }
        // the crest stands on the cornice
        const float zc = .58f; b.box({-.62f, -.13f, .44f}, {.62f, .02f, .50f}, M_LIMESTONE, 8); ell({0, -.12f, zc + .10f}, {.12f, .07f, .11f}, 12); if (!l) for (int k = -3; k <= 3; k++) { float a = PI / 2 + k * .36f; b.tube({{0, -.17f, zc + .02f}, {.15f * std::cos(a), -.15f, zc + .05f + .15f * std::sin(a)}}, .017f, 5, M_LIMESTONE); } ell({0, -.10f, zc + .25f}, {.04f, .04f, .06f});
        for (int q = -1; q <= 1; q += 2) { std::vector<vec3> v; for (int k = 0; k <= (l ? 8 : 16); k++) { float a = k / (l ? 8.f : 16.f) * 2 * PI * 1.2f, R = .10f * std::exp(-a * .17f); v.push_back({q * (.46f + R * std::cos(a)), -.10f, zc + .0f + R * std::sin(a)}); } b.tube(v, .024f, l ? 3 : 6, M_LIMESTONE); b.tube({{q * .54f, -.10f, zc + .04f}, {q * .40f, -.10f, zc + .13f}, {q * .25f, -.11f, zc + .06f}, {q * .14f, -.12f, zc + .10f}}, .030f, l ? 3 : 6, M_LIMESTONE); } });
'''+s[b:]
rep('x, 43.86f, 1, 300, FR);','x, 43.86f, 1, 210, FR);')
# windows: what hangs behind them
rep('    { const std::vector<Bay> all[4] = {bs, be, bn, bo}; stoneStorey(w, S, all); }','    { const std::vector<Bay> all[4] = {bs, be, bn, bo}; halls::Panes g(w, "ham_low"); stoneStorey(w, S, all); g.set(.05f, .10f, .05f, 7); }')
rep('    bays(w, S[0], bs); bays(w, S[1], be); bays(w, S[2], bn); bays(w, S[3], bo);','    std::vector<halls::Panes> gl; for (const char* n : {"ham_arch", "ham_sq", "ham_up", "ham_dh", "ham_att", "ham_w1", "ham_w2", "ham_w3", "ham_w4", "ham_pair", "ham_pair2", "ham_pair3"}) gl.emplace_back(w, n);\n    bays(w, S[0], bs); bays(w, S[1], be); bays(w, S[2], bn); bays(w, S[3], bo);')
i=s.index('    roof(w, S); westEnd(w); forecourt(w);'); s=s[:i]+'    for (auto& g : gl) g.set(.16f, .40f, .03f, float(&g - &gl[0]) * 3.7f + 1);\n'+s[i:]
open(p,'w').write(s)
