p='tools/blender/b_stpauls.py'; t=open(p).read()
a="g.tube([c + V(.185 * math.cos(q), 0, .20 * math.sin(q)) for q in a], .044, .006)"; assert a in t
t=t.replace(a,"g.tube([c + V(.165 * math.cos(q), 0, .175 * math.sin(q)) for q in a], .060, .006)").replace("p = c + V(.185 * d[0], -.03, .20 * d[2])","p = c + V(.165 * d[0], -.045, .175 * d[2])"); open(p,'w').write(t)
p='src/b_stpauls.cpp'; t=open(p).read()
i=t.index("void memorial(Wall& W, float m, float D, float up)"); j=t.index("void transept(World& w, vec2 a, vec2 c, float gz)")
t=t[:i]+'''void memorial(Wall& W, float m, float D, float up) {      // measured at second 860; up: the shelf of the south one stands higher (second 936)
    MeshBuilder& b = W.b; const float y = -D, zs = 47.35f + up, H = mas::sheet(B).course; const Mat M = M_MARBLE; auto bx = [&](float x0, float x1, float z0, float z1, float p, Tint t = MARB) { W.box(m + x0, m + x1, z0, z1, y + p, t, M, D + .02f); }; const Tint PK{222, 209, 204}, WH{222, 214, 206};
    // bricks set on end or stacked without bond on a bed of pale mortar; white blocks where the rows meet
    auto bed = [&](float x0, float x1, float z0, float z1) { b.tint = {176, 164, 162}; b.quad({x0, D - .003f, z0}, {x1, D - .003f, z0}, {x1, D - .003f, z1}, {x0, D - .003f, z1}, M_CONCRETE); }; const float j = .0055f;
    auto row = [&](float x0, float x1, float z0, float z1) { bed(x0, x1, z0, z1); const int n = std::max(1, int((x1 - x0) / .066f + .5f)); for (int k = 0; k < n; k++) { float a = x0 + (x1 - x0) * k / n + j, c = x0 + (x1 - x0) * (k + 1) / n - j; brick(b, {c, z0 + j}, {c, z1 - j}, {a, z1 - j}, {a, z0 + j}, D - .007f, mas::vary({104, 90, 90}, uint32_t(k * 31 + int(z0 * 50)), .2f)); } };
    auto stack = [&](float x0, float x1, float z0, float z1) { bed(x0, x1, z0, z1); const int n = std::max(1, int((z1 - z0) / H + .5f)); for (int k = 0; k < n; k++) { float a = z0 + (z1 - z0) * k / n + j, c = z0 + (z1 - z0) * (k + 1) / n - j; brick(b, {x0 + j, a}, {x1 - j, a}, {x1 - j, c}, {x0 + j, c}, D - .007f, mas::vary({126, 100, 104}, uint32_t(k * 29 + int(x0 * 70)), .2f)); } };
    auto dot = [&](float x, float z) { W.box(x - .048f, x + .048f, z - .048f, z + .048f, y + .014f, WH, M, D + .02f); };
    for (int s = -1; s <= 1; s += 2) { for (int q = 0; q < 2; q++) {      // the panels
            const float xc = m + s * 2.24f, hw = .445f, z0 = q ? 50.46f : zs, z1 = q ? 51.0f : 49.88f, t = .10f; W.box(xc - hw, xc + hw, z0, z1, y + .012f, PK, M, D + .02f); row(xc - hw, xc + hw, z0 - t, z0); row(xc - hw, xc + hw, z1, z1 + t);
            for (int e = -1; e <= 1; e += 2) { float a = std::min(xc + e * hw, xc + e * (hw + t)); stack(a, a + t, z0, z1); for (float z : {z0 - t / 2, z1 + t / 2}) dot(xc + e * (hw + t / 2), z); } }
        float a = std::min(m + s * 1.215f, m + s * 1.315f); stack(a, a + .10f, zs, 51.0f); dot(a + .05f, zs - .05f); dot(a + .05f, 51.05f); }
    const size_t v0 = b.v.size(); bx(-.56f, .56f, zs, 49.76f, .015f, {214, 207, 198}); for (int s = -1; s <= 1; s += 2) { auto sx = [&](float a, float c, float z0, float z1, float p, Tint t = MARB) { bx(std::min(s * a, s * c), std::max(s * a, s * c), z0, z1, p, t); };
        sx(.56f, .60f, zs, 49.80f, .045f); sx(.60f, .74f, zs, 49.94f, .085f); sx(.74f, .775f, zs, 50.0f, .05f); sx(.775f, 1.215f, zs, 50.10f, .11f); W.put("sp_bracket", m + s * .945f, D - .10f, 49.25f, {186, 175, 165}, 1.06f); W.put("sp_console", m + s * .775f, D - .055f, zs - .51f, {186, 175, 165}, .58f); }
    bx(-.60f, .60f, 49.76f, 49.80f, .045f); bx(-.74f, .74f, 49.80f, 49.94f, .085f); bx(-.775f, .775f, 49.94f, 50.0f, .05f); bx(-.775f, .775f, 50.0f, 50.10f, .11f);
    W.run({{m - 1.215f, D}, {m - 1.215f, D - .15f}, {m + 1.215f, D - .15f}, {m + 1.215f, D}}, mas::Mould().up(.05f).out(.02f).up(.05f).out(.02f).up(.05f).out(.04f).drip().up(.05f).slope(-.13f, .03f), 50.09f, MARB, M); bx(-1.215f, 1.215f, 50.10f, 51.08f, .10f);
    W.disc(m, 50.76f, .115f, D - .105f, {150, 140, 128}, M, 18); W.disc(m, 50.76f, .075f, D - .107f, {196, 188, 172}, M, 14); W.put("sp_dolphins", m, D - .10f, 50.46f, {206, 196, 187}, 1.0f);
    W.run({{m - 1.0f, D}, {m - 1.0f, D - .16f}, {m + 1.0f, D - .16f}, {m + 1.0f, D}}, mas::Mould().out(.03f).up(.03f).ovolo(.05f, .04f, 4).up(.05f).out(.01f).up(.03f).in(.27f), zs - .02f, MARB, M); bx(-1.05f, 1.05f, 46.80f, zs, .05f, {200, 190, 181}); bx(-.66f, .66f, 46.88f, zs - .06f, .062f, {208, 199, 190}); bx(-1.08f, 1.08f, 46.78f, 46.86f, .08f); washed(b, v0);
}
'''+t[j:]
open(p,'w').write(t)
p='src/b_stpauls_porch.cpp'; t=open(p).read()
a="k = h * .40f;"; assert a in t; t=t.replace(a,"k = h * .27f;",1); open(p,'w').write(t)
