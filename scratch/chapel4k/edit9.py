import re
p='src/b_stpauls.cpp'; t=open(p).read()
def R(a,b,n=1):
    global t
    assert t.count(a)>=1,('missing',a[:90]); 
    if n: assert t.count(a)==n,(t.count(a),a[:90])
    t=t.replace(a,b)
# 1 upper eaves, measured at 854 s
i=t.index("const std::vector<Prof> EAVE{"); j=t.index("\n",t.index("const std::vector<Prof> THIN{"))
t=t[:i]+"""const float EZ = 61.72f;      // upper cornice: 61.72 to 62.08, its gutter to 62.3, string course at 61.3 (854, 970)
const std::vector<Prof> EAVE{{0, 0}, {.035f, .005f}, {.035f, .055f}, {.06f, .065f}, {.085f, .10f}, {.12f, .145f}, {.14f, .15f}, {.27f, .165f}, {.28f, .17f}, {.28f, .30f}, {.30f, .31f}, {.30f, .35f}, {0, .36f}}, GUTTER{{.28f, .34f}, {.31f, .345f}, {.33f, .38f}, {.37f, .43f}, {.41f, .47f}, {.435f, .48f}, {.435f, .56f}, {.36f, .59f}, {-.06f, .68f}};
const std::vector<Prof> THIN{{0, 0}, {.035f, .005f}, {.035f, .075f}, {.05f, .085f}, {.05f, .165f}, {.04f, .175f}, {0, .185f}};"""+t[j:]
# 2 gable rake
i=t.index("void gable(Wall& W, float xm"); j=t.index("// ---- transept front")
t=t[:i]+"""void gable(Wall& W, float xm, float hw, float z0, float z1, float back, float F = 0) {      // F: how far the field lies behind the plane of the wall
    MeshBuilder& b = W.b; struct K { float p, z; Tint t; }; const Tint DARK{150, 142, 130}; const K k[] = {{-F - .02f, -.44f, STG}, {.035f, -.44f, STG}, {.035f, -.385f, STG}, {.06f, -.37f, STG}, {.09f, -.325f, STG}, {.135f, -.29f, STG}, {.31f, -.275f, STG}, {.32f, -.27f, ST}, {.32f, -.13f, ST}, {.34f, -.12f, DARK}, {.355f, -.07f, DARK}, {.40f, -.005f, DARK}, {.44f, .055f, DARK}, {.485f, .075f, DARK}, {.50f, .08f, DARK}, {.50f, .205f, DARK}, {.46f, .24f, DARK}, {.02f, .28f, DARK}}; const int N = int(sizeof k / sizeof *k);
    for (int s = -1; s <= 1; s += 2) { auto E = [&](float y, float dz) { return vec3{xm + s * hw, y, z0 + dz}; }; auto A = [&](float y, float dz) { return vec3{xm, y, z1 + dz}; };
        for (int i = 0; i + 1 < N; i++) { b.tint = k[i].t; const vec3 p = E(-k[i].p, k[i].z), q = A(-k[i].p, k[i].z), r = A(-k[i + 1].p, k[i + 1].z), u = E(-k[i + 1].p, k[i + 1].z); if (s < 0) b.quad(p, q, r, u, L); else b.quad(q, p, u, r, L); const vec3 c = E(.10f, k[i + 1].z), d = E(.10f, k[i].z); if (k[i + 1].z > k[i].z) { if (s < 0) b.quad(d, p, u, c, L); else b.quad(p, d, c, u, L); } }      // the raking cornice and its cut end
        tileField(b, {E(-.04f, .15f), A(-.04f, .15f), A(back, .15f), E(back, .15f)}); }
    b.tint = {};
}
"""+t[j:]
# 3 transept
i=t.index("void transept(World& w, vec2 a, vec2 c, float gz) {"); j=t.index("    // foot: three wide lights under the memorial",i)
t=t[:i]+"""void transept(World& w, vec2 a, vec2 c, float gz) {
    // The bay between the piers lies one header (.12) behind them. Above the cornice only their outer 1.45 m go on, up to a small capital under the raking cornice (854, 926, 936, 938).
    Wall W(w, a, c); MeshBuilder& b = W.b; const float n = W.f.len, m = n / 2, R = 3.74f, D = .12f, F = .08f, S = 1.45f, za = 64.30f, sl = .40f, zi = za - sl * (m - S), pw = m - R; b.tint = BK;
    for (int s = 0; s < 2; s++) {
        const float x0 = s ? n - pw : 0, x1 = s ? n : pw, u0 = s ? n - S : 0, u1 = s ? n : S; auto turn = [&](float x, float d, float z0, float z1) { if (s) b.quad({x, d, z0}, {x, 0, z0}, {x, 0, z1}, {x, d, z1}, B); else b.quad({x, 0, z0}, {x, d, z0}, {x, d, z1}, {x, 0, z1}, B); };
        W.quad(x0, x1, ZP, ZK, BK, B); turn(s ? x0 : x1, D, ZP, ZK); W.quad(u0, u1, ZK - .02f, EZ + .1f, BK, B); turn(s ? u0 : u1, F, ZK - .02f, EZ + .1f); W.quad(u0, u1, EZ, zi, BK, B, F); const float v0 = s ? x0 : u1, v1 = s ? u0 : x1; b.tint = STC; b.quad({v0, -.05f, ZK}, {v1, -.05f, ZK}, {v1, F + .01f, ZK}, {v0, F + .01f, ZK}, L); b.tint = BK; }
    Opening op{m, ZP, ZC + R, R, true}; b.wall(S - .02f, n - S + .02f, ZP, zi, {op}, D - F, B, F); b.tri({S - .02f, F, zi}, {n - S + .02f, F, zi}, {m, F, za}, B);
    Opening wi{m, 51.74f, 56.86f + 2.93f, 2.93f, true}; b.wall(m - R - .02f, m + R + .02f, ZP, ZC + R + .02f, {wi}, .30f, B, D);
    { const float r[] = {3.715f, 3.735f, 3.79f, 3.81f, 4.01f, 4.015f, 4.215f, 4.235f, 4.265f, 4.33f, 4.355f}, y[] = {-.005f, -.02f, -.02f, .012f, .012f, -.012f, -.012f, -.035f, -.062f, -.062f, -.045f}; b.tint = ST; const int G = 48; auto P = [&](int k, float q) { return vec3{m + r[k] * std::cos(q), y[k], ZC + r[k] * std::sin(q)}; };      // archivolt: a bead, two bands, a lip
      for (int g = 0; g < G; g++) { const float u = PI * g / G, v = PI * (g + 1) / G; for (int k = 0; k < 10; k++) b.quad(P(k + 1, u), P(k + 1, v), P(k, v), P(k, u), L); auto Q = [&](float q, float rr, float d) { return vec3{m + rr * std::cos(q), d, ZC + rr * std::sin(q)}; }; b.quad(Q(u, 4.355f, F + .04f), Q(v, 4.355f, F + .04f), P(10, v), P(10, u), L); b.quad(P(0, u), P(0, v), Q(v, 3.715f, D + .02f), Q(u, 3.715f, D + .02f), L); } }
    greatWindow(W, m, D); W.box(m - 3.12f, m + 3.12f, 51.47f, 51.56f, -D + .07f, ST, L, D + .3f); W.box(m - 3.20f, m + 3.20f, 51.56f, 51.68f, -D + .20f, ST, L, D + .3f); W.box(m - 3.12f, m + 3.12f, 51.68f, 51.76f, -D + .14f, ST, L, D + .3f); for (int s = -1; s <= 1; s += 2) { W.box(m + s * 1.52f - .24f, m + s * 1.52f + .24f, 51.27f, 51.48f, -D + .13f, ST, L, D + .02f); }
    memorial(W, m, D);
    for (int s = -1; s <= 1; s += 2) { float x0 = s < 0 ? 0 : m + R, x1 = s < 0 ? m - R : n; W.quad(x0, x1, ZF, ZQ, BKF, B, -.004f); ornaments(b, {(x0 + x1) / 2}, {}, -.004f); for (int e = -1; e <= 1; e += 2) littleCross(b, (x0 + x1) / 2 + e * .65f, 55.585f, -.004f); }
    gable(W, m, m + .48f, 62.04f, 64.61f, 4.2f, F);
"""+t[j:]
R("void memorial(Wall& W, float m, float D, float up) {      // measured at second 860; up: the shelf of the south one stands higher (second 936)","void memorial(Wall& W, float m, float D) {      // measured at seconds 860 and 936")
R("zs = 47.35f + up,","zs = 47.35f,")
R("m + s * 4.555f - .14f, m + s * 4.555f + .14f","m + s * 5.0f - .15f, m + s * 5.0f + .15f")
# 4 build(): paths
R("yS = -12.70f, R = 3.55f;","yS = -12.92f, R = 3.74f;")
R("{XT + R, yS + .4f}, {XT + R, yS}","{XT + R, yS + .14f}, {XT + R, yS}"); R("{{XT - R, yN - .4f}, {XT - R, yN}","{{XT - R, yN - .14f}, {XT - R, yN}"); R("{XT - R, yS}, {XT - R, yS + .4f}}","{XT - R, yS}, {XT - R, yS + .14f}}"); R("{XT + R, yN}, {XT + R, yN - .4f}}","{XT + R, yN}, {XT + R, yN - .14f}}")
i=t.index("    auto foot = [&](std::vector<vec2> p) { run(p, FOOT, ZG"); j=t.index("\n",i)
t=t[:i]+"""    // plain foot and roll run straight on under the transept windows, the broad course above steps back with the brick (936)
    auto foot = [&](std::vector<vec2> p, const std::vector<Prof>& f) { run(p, f, ZG, {220, 216, 200}); }; const std::vector<Prof> lo(FOOT.begin(), FOOT.end() - 4), hi{{.14f, 2.89f}, {.07f, 2.90f}, {.07f, 3.20f}, {.04f, 3.22f}, {0, 3.23f}}; { std::vector<Prof> l2 = lo; l2.push_back({-.14f, 2.90f}); std::vector<vec2> e = E, n = Wn2, s = Ws2; e.front() = {XT, yS}; e.back() = {XT, yN}; e.erase(e.begin() + 1); e.erase(e.end() - 2); n.front() = {XT, yN}; n.erase(n.begin() + 1); s.back() = {XT, yS}; s.erase(s.end() - 2); foot(e, l2); foot(n, l2); foot(s, l2);
      const float D = .12f; e = E; n = Wn2; s = Ws2; e.front().y = yS + D; e.insert(e.begin(), {XT, yS + D}); e.back().y = yN - D; e.push_back({XT, yN - D}); n.front().y = yN - D; n.insert(n.begin(), {XT, yN - D}); s.back().y = yS + D; s.push_back({XT, yS + D}); foot(e, hi); foot(n, hi); foot(s, hi); }"""+t[j:]
# 5 upper outline
i=t.index("    const std::vector<std::vector<vec2>> U{"); j=t.index("\n",t.index("    for (auto& p : U) {",i))
t=t[:i]+"""    const float SW = 1.45f, SO = .08f; const std::vector<std::vector<vec2>> U{{{70.9f, -6.30f}, {77.1f, -6.30f}, {77.1f, -9.01f}, {77.83f, -9.58f}, {80.46f, -9.58f}, {80.46f, yS}, {80.46f + SW, yS}, {80.46f + SW, yS + SO}}, {{xE - SW, yS + SO}, {xE - SW, yS}, {xE, yS}, {xE, -9.60f}, {95.03f, -9.60f}, {95.75f, -8.95f}, {95.75f, -6.25f}, {102.75f + SO, -6.25f}, {102.75f + SO, -6.25f + SW}, {102.75f, -6.25f + SW}}, {{102.75f, 5.70f - SW}, {102.75f + SO, 5.70f - SW}, {102.75f + SO, 5.70f}, {95.80f, 5.70f}, {95.80f, 8.45f}, {95.06f, 9.12f}, {xE, 9.12f}, {xE, yN}, {xE - SW, yN}, {xE - SW, yN - SO}}, {{xW + SW, yN - SO}, {xW + SW, yN}, {xW, yN}, {xW, 9.12f}, {77.77f, 9.12f}, {77.14f, 8.48f}, {77.14f, 5.83f}, {69.33f - SO, 5.83f}, {69.33f - SO, 5.83f - SW}, {69.33f, 5.83f - SW}}, {{69.33f, -6.30f + SW}, {69.33f - SO, -6.30f + SW}, {69.33f - SO, -6.30f}, {70.95f, -6.30f}}};
    for (auto& p : U) { run(p, EAVE, EZ, STG); run(p, THIN, 61.22f, STU); std::vector<vec2> g; bool f0 = false, f1 = false;
        for (size_t k = 0; k + 1 < p.size(); k++) { vec2 q = p[k], r = p[k + 1]; const bool front = length(r - q) < .2f || (std::fabs(q.y - r.y) < .01f && std::fabs(std::fabs(q.y) - 12.6f) < .5f) || (std::fabs(q.x - r.x) < .01f && (q.x < 69.4f || q.x > 102.7f)); if (front) { (g.empty() ? f0 : f1) = true; continue; } if (g.empty()) g.push_back(q); g.push_back(r); Wall W(w, q, r); W.quad(0, W.f.len, ZC - .2f, EZ + .1f, BK, B); }
        const size_t e = g.size() - 1; if (f0) g[0] = g[0] + normalize(g[0] - g[1]) * .47f; if (f1) g[e] = g[e] + normalize(g[e] - g[e - 1]) * .47f; run(g, GUTTER, EZ, STC); }      // the gutter only along the eaves: over the fronts it climbs the gable"""+t[j:]
# nave gable
R("zc = 64.38f, ze = zc - .37f * m, zr = 60.95f, zq = 57.30f;","zc = 64.30f, ze = zc - .40f * m, zr = 60.95f, zq = 57.30f;")
R("gable(W, m, m + .48f, ze - .16f, zc + .02f, 6.f);\n      W.ring","gable(W, m, m + .48f, 64.61f - .40f * (m + .48f), 64.61f, 6.f);\n      W.ring")
R("float x = m + s * 5.05f; W.box(std::min(x - s * 1.0f, x + s * 1.02f), std::max(x - s * 1.0f, x + s * 1.02f), zq, ZE + .1f, .10f, BK, B);","W.box(s < 0 ? 0 : n - SW, s < 0 ? SW : n, zq, EZ + .1f, SO, BK, B, .02f, 8 | 16 | 32);")
R("zc = 64.38f, ze = zc - .37f * m; b.tint = BK;","zc = 64.30f, ze = zc - .40f * m; for (int s = 0; s < 2; s++) W.box(s ? n - SW : 0, s ? n : SW, ZC - .2f, EZ + .1f, SO, BK, B, .02f, 8 | 16 | 32); b.tint = BK;")
R("gable(W, m, m + .48f, ze - .16f, zc + .02f, 6.f); }","gable(W, m, m + .48f, 64.61f - .40f * (m + .48f), 64.61f, 6.f); }")
R("strip(P(3.60f, 57.4f), P(3.88f, 57.4f), P(3.88f, 61.24f), P(3.60f, 61.06f)); strip(P(2.36f, 61.52f), P(3.60f, 61.06f), P(3.88f, 61.24f), P(2.10f, 61.96f));","strip(P(3.62f, 57.4f), P(4.02f, 57.4f), P(4.02f, 61.32f), P(3.62f, 61.04f)); strip(P(2.36f, 61.46f), P(3.62f, 61.04f), P(4.02f, 61.32f), P(2.06f, 62.02f));")
R("float a0 = std::atan2(61.96f - zr, 2.10f)","float a0 = std::atan2(62.02f - zr, 2.06f)")
t=t.replace("2.60f * std::cos(t","2.70f * std::cos(t").replace("2.60f * std::sin(t","2.70f * std::sin(t")
R('W.put("sp_finial", m, -.20f, 64.74f);','W.put("sp_finial", m, -.20f, 64.84f, ST, 1.22f);'); R("{m - .30f, -.50f, 64.40f}, {m + .30f, .10f, 64.62f}","{m - .34f, -.52f, 64.50f}, {m + .34f, .12f, 64.86f}"); R("{m - .19f, -.36f, 64.62f}, {m + .19f, -.04f, 64.74f}","{m - .21f, -.38f, 64.86f}, {m + .21f, -.02f, 64.86f}")
# 6 friezes of the transept flanks: white tile in a lozenge on the left, square wheel on the right (914, 970), and their rain pipes
R("void flank(World& w, vec2 a, vec2 c, const std::vector<float>& cross, const std::vector<float>& studs, const std::vector<Opening>& op = {}, float rev = .3f) {","void pair(World& w, vec2 a, vec2 c) { Wall W(w, a, c); W.b.tint = BK; W.b.wall(0, W.f.len, ZP, ZB, {}, .3f, B); W.quad(0, W.f.len, ZF, ZQ, BKF, B); const float n = W.f.len; lozengePlain(W.b, n * .29f, 55.585f, 0); roundel(W.b, n * .67f, 55.585f, 0, true); for (float x : {n * .48f, n * .87f}) littleCross(W.b, x, 55.585f, 0); }\nvoid flank(World& w, vec2 a, vec2 c, const std::vector<float>& cross, const std::vector<float>& studs, const std::vector<Opening>& op = {}, float rev = .3f) {")
R("flank(w, {xW, yN}, {xW, 9.12f}, {1.6f}, {});","pair(w, {xW, yN}, {xW, 9.12f});"); R("flank(w, {80.46f, -9.58f}, {80.46f, yS}, {1.55f}, {});","pair(w, {80.46f, -9.58f}, {80.46f, yS});"); R("flank(w, {xE, yS}, {xE, -9.60f}, {1.55f}, {});","pair(w, {xE, yS}, {xE, -9.60f});"); R("flank(w, {xE, 9.12f}, {xE, yN}, {1.6f}, {});","pair(w, {xE, 9.12f}, {xE, yN});")
R("    // rain pipes in the angles\n","    // rain pipes on the flanks of the south transept, in two lengths broken by the great cornice (914, 970)\n    for (int s = 0; s < 2; s++) { const float x = s ? xE : 80.46f; const vec2 o{s ? 1.f : -1.f, 0}; downpipe(w, x, yS + 1.0f, gS - .1f, 56.72f, o, false); downpipe(w, x, yS + .92f, ZK - .1f, 61.45f, o); }\n    // rain pipes in the angles\n")
R("void downpipe(World& w, float x, float y, float z0, float z1, vec2 out) {","void downpipe(World& w, float x, float y, float z0, float z1, vec2 out, bool head = true) {")
R("z1 - .3f}, M_PAINT, 8); b.box({-.15f, -.12f, z1 - .34f}, {.15f, .08f, z1}, M_PAINT); b.box({-.18f, -.15f, z1 - .06f}, {.18f, .08f, z1}, M_PAINT);","z1 - (head ? .3f : 0.f)}, M_PAINT, 8); if (head) { b.box({-.15f, -.12f, z1 - .34f}, {.15f, .08f, z1}, M_PAINT); b.box({-.18f, -.15f, z1 - .06f}, {.18f, .08f, z1}, M_PAINT); }")
# 7 bench: a seat is not a step of the ground (borders.cpp closed the space under it), paler stone
R("const Tint SEAT{214, 190, 176};","const Mat M = M_MARBLE; const Tint SEAT{214, 190, 176};")
i=t.index("const Mat M = M_MARBLE; const Tint SEAT"); j=t.index("b.tint = {190, 178, 168}; bx(m - 1.90f",i); t=t[:i]+t[i:j].replace(", L);",", M);").replace(", L); }",", M); }")+t[j:]
# 8 copper collars
t=t.replace("b.tint = {118, 138, 122}; b.box({-.11f","b.tint = {86, 101, 86}; b.box({-.11f")
open(p,'w').write(t)
