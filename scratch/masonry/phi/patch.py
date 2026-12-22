f='src/b_philosophy.cpp'; s=open(f).read()
s=s.replace("const float RG","const float RG_") if "const float RG " in s else s
# constants
s=s.replace("const float AW = 1.27f,","const float RG = 2.25f, RI = 1.63f, DG = .46f;      // middle arch: outer edge of the stone, clear light, depth of the stone or timber wall in it\nconst float AW = 1.27f,",1)
s=s.replace("RA = AW + .60f, RG = 2.08f;","RA = AW + .60f;")
s=s.replace("if (q.k == 'c') { arch(0, RG);","if (q.k == 'c') { W.open(0, RG - .012f, Z_B - .1f, ZS + RG - .012f, 0, RG - .012f, false);")
s=s.replace("2.12f, 0, 60","2.26f, 0, 60").replace("YC - 2.12f","YC - 2.26f").replace("YC + 2.12f","YC + 2.26f")
# archStone params
s=s.replace("const std::vector<float>& ang) {\n    auto& b = c.b;","const std::vector<float>& ang, float ro = .130f, float rs = 1.f) {\n    auto& b = c.b;",1)
s=s.replace("const float r0 = R - w + .130f, y = -F(r0 - R);","const float r0 = R - w + ro, y = -F(r0 - R);").replace("const float g = -w + .175f;","const float g = -w + ro + .037f * rs;")
s=s.replace("{{.085f, -.006f}, {.085f, .012f}, {.076f, .020f}, {.062f, .014f}, {.050f, .024f}, {.028f, .036f}, {0, .040f}}","{{.088f, -.010f}, {.088f, .012f}, {.080f, .019f}, {.064f, .014f}, {.054f, .026f}, {.030f, .037f}, {0, .041f}}").replace("return o + u * (e.x * std::cos(a)) + v * (e.x * std::sin(a)) + n * e.y;","return o + u * (e.x * rs * std::cos(a)) + v * (e.x * rs * std::sin(a)) + n * (e.y * rs);")
# doors proto
i=s.index("    // the doors: a pair of dark oak leaves"); j=s.index("    { Proto p; p.name = \"phi_door\";")
s=s[:i]+r'''    // the west door: a wall of dark stained timber across the whole arch; an entablature at the springing, two tall lights, a transom, a pair of red-brown leaves with large panes; origin at the middle of the sill (924, 920, 916)
    std::vector<MeshBuilder> D(2); const float zs = ZS - 46.45f, zt = 2.35f, cx = 1.10f; const Tint OAK{74, 68, 66}, LEAF{112, 66, 56};
    for (int l = 0; l < 2; l++) { auto& b = D[l]; int S = l ? 10 : 24; const float R = RI + .02f; b.tint = OAK; auto bar = [&](float x0, float x1, float y, float z0, float z1, int f) { b.box({x0, y, z0}, {x1, .12f, z1}, M_WOOD, f); };
        bar(-R, R, -.06f, zs - .44f, zs - .26f, 1 | 2 | 8); bar(-R, R, -.045f, zs - .26f, zs - .10f, 1 | 2 | 8); bar(-R, R, -.12f, zs - .10f, zs + .01f, 1 | 2 | 8); if (!l) { bar(-R, R, -.085f, zs - .13f, zs - .10f, 1 | 2 | 8 | 32); bar(-R, R, -.14f, zs - .04f, zs - .005f, 1 | 2 | 8); bar(-R, R, -.075f, zs - .29f, zs - .26f, 1 | 2 | 8); }
        for (int m = -1; m <= 1; m += 2) { float a = m < 0 ? -R : cx, c = m < 0 ? -cx : R; bar(a, c, 0, 0, zs - .4f, 8 | 16 | 32); if (!l) for (vec2 h : {vec2{.12f, .62f}, vec2{.74f, zt - .08f}, vec2{zt + .32f, zs - .54f}}) { float xm = m < 0 ? -cx - .26f : cx + .26f; archivolt(b, xm, .15f, h.x, h.y, false, {{0, 0}, {0, .018f}, {.02f, .022f}, {.035f, 0}}, 0, M_WOOD, 4, true); } bar(m < 0 ? -cx : cx - .07f, m < 0 ? -cx + .07f : cx, -.03f, 0, zs - .4f, 8 | 16 | 32); }
        bar(-cx, cx, -.05f, zt, zt + .29f, 1 | 2 | 8); if (!l) { bar(-cx, cx, -.09f, zt + .19f, zt + .24f, 1 | 2 | 8); bar(-cx, cx, -.07f, zt + .15f, zt + .19f, 1 | 2 | 8); } bar(-.06f, .06f, -.03f, zt + .29f, zs - .4f, 8 | 16 | 32);
        for (int m = -1; m <= 1; m += 2) { float a = m < 0 ? -cx + .07f : .012f, c = m < 0 ? -.012f : cx - .07f, x = (a + c) / 2, h = (c - a) / 2; b.tint = LEAF; cut(b, a, c, .03f, .02f, zt, {{x, h - .12f, .98f, zt - .12f, false, .05f}, {x, h - .13f, .24f, .82f, false, .02f}}, M_WOOD); b.quad({x - h + .1f, .05f, .22f}, {x + h - .1f, .05f, .22f}, {x + h - .1f, .05f, .84f}, {x - h + .1f, .05f, .84f}, M_WOOD); if (!l) { b.tint = {150, 118, 70}; b.cyl({m * .075f, -.03f, 1.0f}, {m * .075f, -.03f, 1.40f}, .014f, .014f, 6, M_BRONZE); for (float z : {1.03f, 1.37f}) b.cyl({m * .075f, .03f, z}, {m * .075f, -.03f, z}, .009f, .009f, 5, M_BRONZE); } b.tint = {}; b.quad({x - h + .1f, .08f, .96f}, {x + h - .1f, .08f, .96f}, {x + h - .1f, .08f, zt - .10f}, {x - h + .1f, .08f, zt - .10f}, M_GLASS); }
        b.quad({-cx, .07f, zt + .2f}, {cx, .07f, zt + .2f}, {cx, .07f, zs - .4f}, {-cx, .07f, zs - .4f}, M_GLASS); for (int k = 0; k < S; k++) { float t0 = PI * k / S, t1 = PI * (k + 1) / S; b.tri({0, .06f, zs}, {R * std::cos(t0), .06f, zs + R * std::sin(t0)}, {R * std::cos(t1), .06f, zs + R * std::sin(t1)}, M_GLASS); }
        b.tint = OAK; archivolt(b, 0, R - .15f, zs, zs + R - .15f, true, {{0, -.06f}, {0, .02f}, {.05f, .02f}, {.06f, .05f}, {.15f, .05f}}, 0, M_WOOD, S); if (!l) for (float x : {-.52f, .52f}) bar(x - .025f, x + .025f, .0f, zs, zs + std::sqrt((R - .1f) * (R - .1f) - x * x), 8 | 16 | 32); b.tint = {}; }
'''+s[j:]
s=s.replace("p.radius = 5; for (int l = 0; l < 2; l++) { p.dist[l] = l ? 700.f : 40.f;","p.radius = 5; for (int l = 0; l < 2; l++) { p.dist[l] = l ? 700.f : 45.f;")
# great arch
i=s.index("// The middle arch: a deep stone recess"); j=s.index("\n}\n",i)+3
s=s[:i]+r'''// The middle arch. West: a dark timber wall with the doors. East: a stone wall with an arched window between two slits, a band round it and three ribs out to the edge (1006, 1008, 1190)
void greatArch(World& w, const Side& s) {
    Ctx c{w, s, w.st}; auto& b = w.st; const bool W = s.k == 3; const float zs = ZS, z0 = W ? 46.45f : Z_B, x1 = 1.03f, x2 = 1.47f, ra = .70f; const Mat M = M_LIMESTONE;
    archStone(c, 0, RG, RG - RI, W ? 46.31f : Z_B - .05f, W ? .10f : DG + .08f, .03f, {28, 58}, .19f, 1.18f); c.put("phi_key", 0, -.06f, 53.42f, 0, 0, LP, 0, 1.04f); for (int m = -1; m <= 1; m += 2) c.put("phi_disc", m * 2.17f, 0, 53.56f, 0, 0, LP);
    c.in({214, 204, 196}); b.box({-RI, -.10f, z0 - .15f}, {RI, DG + .5f, z0}, W ? M_GRANITE : M, 1 | 2 | 8 | 16);
    if (W) { c.in({70, 64, 62}); archivolt(b, 0, RI, z0, zs + RI, true, {{0, -.10f}, {0, -DG - .1f}}, 0, M_WOOD, 30); c.put("phi_door", 0, DG, z0); vec3 l = c.at(-.8f, .3f, 48.4f); light(w, l, WARM, 26, 3); b.tint = {}; return; }
    // stone: a sunk field, piers and band round the window, an outer band along the edge, three ribs, blocks over the slits
    const float yf = DG + .08f; c.in({122, 110, 104}); cut(b, -RI, RI, yf, z0, zs + RI, {{0, ra, z0 + .02f, zs + ra, true, .16f}, {-(x1 + x2) / 2, (x2 - x1) / 2, z0 + .02f, 51.27f, false, .14f}, {(x1 + x2) / 2, (x2 - x1) / 2, z0 + .02f, 51.27f, false, .14f}}, M);
    c.in({168, 154, 144}); archivolt(b, 0, ra, z0, zs + ra, true, {{0, 0}, {0, .06f}, {.02f, .08f}, {x1 - ra, .08f}, {x1 - ra, 0}}, yf, M, 24); archivolt(b, 0, x2, z0, zs + x2, true, {{0, 0}, {0, .08f}, {.05f, .08f}, {.06f, .10f}, {RI - x2 + .01f, .10f}}, yf, M, 30);
    auto P = [&](float r, float t, float y) { return vec3{r * std::cos(t), y, zs + r * std::sin(t)}; };
    for (float d : {32.f, 90.f, 148.f}) { float t = d * PI / 180, a = .105f, r0 = ra + .015f, r1 = RI - .05f, y = yf - .12f, h0 = a, h1 = a * .62f; vec3 q[4] = {P(r0, t - h0, y), P(r1, t - h1, y), P(r1, t + h1, y), P(r0, t + h0, y)}, g[4]; for (int k = 0; k < 4; k++) g[k] = q[k] + vec3{0, .13f, 0}; b.quad(q[3], q[0], q[1], q[2], M); b.quad(g[0], g[1], q[1], q[0], M); b.quad(q[3], q[2], g[2], g[3], M); b.quad(q[0], q[3], g[3], g[0], M); }
    c.in({208, 203, 200}); for (vec2 d : {vec2{40, 82}, vec2{98, 140}}) for (int k = 0; k < 8; k++) { float a = mixf(d.x, d.y, k / 8.f) * PI / 180, e = mixf(d.x, d.y, (k + 1) / 8.f) * PI / 180, y = yf - .095f; b.quad(P(ra + .02f, e, y), P(ra + .02f, a, y), P(x1 - .015f, a, y), P(x1 - .015f, e, y), M); b.quad(P(x1 - .015f, e, y), P(x1 - .015f, a, y), P(x1 - .015f, a, y + .02f), P(x1 - .015f, e, y + .02f), M); }
    for (int m = -1; m <= 1; m += 2) { float x = m * (x1 + x2) / 2; c.in({186, 176, 168}); b.box({x - .22f, yf - .11f, 51.27f}, {x + .22f, yf, 51.60f}, M, 8); b.ball({x, yf - .12f, 51.44f}, .045f, 8, 5, M); }
    b.tint = {}; const float z1 = z0 + .02f; c.put("phi_mid", 0, yf + .06f, (z1 + zs + ra) / 2, ra, (zs + ra - z1) / 2, SW, seedFor(DARK, 5)); for (int m = -1; m <= 1; m += 2) c.put("phi_slit", m * (x1 + x2) / 2, yf + .06f, (z1 + 51.27f) / 2, (x2 - x1) / 2, (51.27f - z1) / 2, SW, seedFor(DARK, 6 + m));
}
'''+s[j:]
# protos mid, slit
a="    auto face = [](MeshBuilder& b)"
s=s.replace(a,r'''    { const float h = .70f, z0 = Z_B + .02f, hh = (ZS + h - z0) / 2, sp = ZS - (ZS + h + z0) / 2, zr = 50.40f - (ZS + h + z0) / 2; std::vector<MeshBuilder> L(2); for (int l = 0; l < 2; l++) { auto& b = L[l]; int S = l ? 10 : 24; std::vector<vec2> pr = l ? std::vector<vec2>{{0, -.05f}, {0, .03f}, {.085f, .05f}} : std::vector<vec2>{{0, -.05f}, {0, .012f}, {.035f, .012f}, {.035f, .035f}, {.05f, .05f}, {.085f, .05f}}; archivolt(b, 0, h - .085f, -hh + .06f, sp + h - .085f, true, pr, 0, M_SASH, S); b.box({-h, -.07f, -hh}, {h, .05f, -hh + .06f}, M_SASH, 8 | 16); b.box({-h + .085f, .0f, zr - .022f}, {h - .085f, .05f, zr + .022f}, M_SASH, 1 | 2 | 8); b.box({-h + .085f, .0f, -hh + .06f}, {h - .085f, .05f, -hh + .13f}, M_SASH, 1 | 2 | 8 | 16);
        const float g = .035f; b.quad({-h, g, -hh}, {h, g, -hh}, {h, g, sp}, {-h, g, sp}, M_GLASS); for (int k = 0; k < S; k++) { float t0 = PI * k / S, t1 = PI * (k + 1) / S; b.tri({0, g, sp}, {h * std::cos(t0), g, sp + h * std::sin(t0)}, {h * std::cos(t1), g, sp + h * std::sin(t1)}, M_GLASS); } } reg(w, "phi_mid", h, hh, L, {45, 900}); }
    { const float h = .22f, hh = (51.27f - Z_B - .02f) / 2; std::vector<MeshBuilder> L(1); auto& b = L[0]; frameRect(b, h, -hh, hh, .055f, -.03f, .05f, M_SASH); b.quad({-h, .03f, -hh}, {h, .03f, -hh}, {h, .03f, hh}, {-h, .03f, hh}, M_GLASS); reg(w, "phi_slit", h, hh, L, {900}); }
'''+a,1)
# south ledge gap
a=s.index("    run(open, 47.34f, P({{DADO, 0}")
e=s.index("\n",a); line=s[a:e]
s=s[:a]+line.replace("run(open, 47.34f,","{ const auto ledge =").replace("P({{DADO","P({{DADO").replace(", LD);","; const float hs = 1.86f; Path a, d; a.closed = d.closed = false; a.p = {{XW, YC - 2.26f}, {XW, YS}, {XC - hs, YS}}; d.p = {{XC + hs, YS}, {XE, YS}, {XE, YN}, {XW, YN}, {XW, YC + 2.26f}}; run(a, 47.34f, ledge, LD); run(d, 47.34f, ledge, LD); }      // cut by the window of the south end")+s[e:]
open(f,'w').write(s)