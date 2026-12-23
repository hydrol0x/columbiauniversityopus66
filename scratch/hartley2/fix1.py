P='/tmp/claude-0/s/948675706019/scratchpad/hartley2/patch1.py'; t=open(P).read()
i=t.index("sub('''const float OV = .50f;"); j=t.index("# ---- lounge"); t=t[:i]+t[j:]
t=t.replace("open(P,'w').write(s)\n",r"""
sub('b.tint = {}; archFill(b, 0, -h2 + .3f, sp, r - .04f, .012f, M_GLASS, S); Mesh m = take(b);','Mesh m = take(b);')
sub('if (k != 1) { MeshBuilder& g = w.gl;','{ MeshBuilder& g = w.gl;'); sub('archFill(g, cx[k], AZ0 + .05f, AZS, AW - .04f, .375f, M_GLASS, 16);','archFill(g, cx[k], k == 1 ? DZ0 + .30f : AZ0 + .05f, AZS, AW - .04f, .375f, M_GLASS, 16);')
sub('//LOBBY\n','''// the common room behind the arches, seen through clear glass; its surfaces carry their own light (see b_avery.cpp and gbuffer.frag)
struct Room {
    MeshBuilder& m; std::vector<vec3> lamps; float day = .020f;
    void lit(size_t v0, float amb = .020f) { for (size_t i = v0; i < m.v.size(); i++) { auto& v = m.v[i]; vec3 n = unpackN(v.n); float e = amb; for (vec3 l : lamps) { vec3 d = l - v.p; float r2 = dot(d, d); e += .60f * std::max(.10f, dot(d, n) / std::sqrt(r2 + .01f)) / (r2 + 1.4f); } v.ex[0] = uint8_t(255 * std::sqrt(clampf(1 - std::exp(-e), 0, 1))); v.ex[1] = uint8_t(255 * std::sqrt(day)); v.ex[2] = v.ex[3] = 0; } }
    void quad(vec3 a, vec3 b, vec3 c, vec3 d, Tint t, float cell = 1.6f, Mat mt = M_SASH) { size_t v0 = m.v.size(); m.tint = t; int nu = std::max(1, int(length(b - a) / cell + .5f)), nv = std::max(1, int(length(d - a) / cell + .5f)); auto P = [&](int i, int j) { float u = float(i) / nu, q = float(j) / nv; return mix(mix(a, b, u), mix(d, c, u), q); }; for (int j = 0; j < nv; j++) for (int i = 0; i < nu; i++) m.quad(P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1), mt); m.tint = {}; lit(v0); }
    void box(vec3 a, vec3 b, Tint t, int skip = 16) { size_t v0 = m.v.size(); m.tint = t; m.box(a, b, M_SASH, skip); m.tint = {}; lit(v0); }
    void glow(size_t v0, float e) { for (size_t i = v0; i < m.v.size(); i++) { auto& v = m.v[i]; v.ex[0] = uint8_t(255 * std::sqrt(e)); v.ex[1] = v.ex[2] = 0; v.ex[3] = 255; } }
    void chandelier(vec3 c, float top) { size_t v0 = m.v.size(); m.tint = {120, 92, 50}; m.cyl({c.x, c.y, c.z}, {c.x, c.y, top}, .016f, .016f, 4, M_SASH, false); m.lathe({{0, -.16f}, {.07f, -.10f}, {.05f, .02f}, {.10f, .10f}, {.03f, .20f}}, 8, c, M_SASH); for (int k = 0; k < 8; k++) { float a = 2 * PI * (k + .5f) / 8, x = std::cos(a), y = std::sin(a); m.cyl({c.x + .05f * x, c.y + .05f * y, c.z}, {c.x + .40f * x, c.y + .40f * y, c.z + .02f}, .011f, .011f, 4, M_SASH, false); } m.tint = {}; lit(v0, .3f); v0 = m.v.size(); m.tint = {255, 240, 205}; for (int k = 0; k < 8; k++) { float a = 2 * PI * (k + .5f) / 8; m.lathe({{0, -.01f}, {.045f, .03f}, {.05f, .08f}, {.03f, .13f}, {0, .15f}}, 6, {c.x + .40f * std::cos(a), c.y + .40f * std::sin(a), c.z + .04f}, M_SASH); } m.tint = {}; glow(v0, .42f); }
};
void lobby(World& w, float yc, bool wal) {
    Room r{w.st, {}}; r.m.frame({0, 0, 0}); const float xa = XB + .47f, xb = XM - .05f, ya = yc - 6.95f, yb = yc + 6.95f, zf = DZ0 - (wal ? .18f : 0), zc = 45.62f; const Tint WALL{196, 178, 122}, CEIL{232, 220, 184}, TRIM{222, 214, 190}, OAK{92, 62, 42}, FLO{96, 66, 48}, SOFA{70, 58, 52};
    for (float y : {yc - ARS, yc + ARS}) r.lamps.push_back({xa + 3.2f, y, 43.15f}); r.lamps.push_back({xa + 3.2f, yc, 44.9f});
    r.quad({xa, ya, zf}, {xb, ya, zf}, {xb, yb, zf}, {xa, yb, zf}, FLO, 2.4f); r.quad({xa, yb, zc}, {xb, yb, zc}, {xb, ya, zc}, {xa, ya, zc}, CEIL, 1.2f); for (float y : {ya + .3f, yc - 2.1f, yc + 2.1f, yb - .3f}) r.box({xa, y - .20f, zc - .34f}, {xb, y + .20f, zc}, CEIL, 1 | 2 | 32); r.box({xb - .16f, ya, zc - .30f}, {xb, yb, zc}, TRIM, 2 | 4 | 8 | 32);
    auto wall = [&](vec2 a, vec2 b) { r.quad({a.x, a.y, zf + 1.15f}, {b.x, b.y, zf + 1.15f}, {b.x, b.y, zc}, {a.x, a.y, zc}, WALL, 1.2f); r.quad({a.x, a.y, zf}, {b.x, b.y, zf}, {b.x, b.y, zf + 1.15f}, {a.x, a.y, zf + 1.15f}, OAK, 2.4f); }; wall({xb, yb}, {xb, ya}); wall({xb, ya}, {xa, ya}); wall({xa, yb}, {xb, yb});
    for (float y : {yc - 6.2f, yc - 2.1f, yc + 2.1f, yc + 6.2f}) { r.box({xb - .14f, y - .24f, zf}, {xb, y + .24f, zc - .30f}, TRIM, 2 | 16 | 32); r.box({xb - .19f, y - .30f, zc - .52f}, {xb, y + .30f, zc - .30f}, TRIM, 2 | 32); } r.box({xb - .16f, yc - 1.05f, zf}, {xb, yc + 1.05f, zf + 2.75f}, TRIM, 2 | 16); r.box({xb - .18f, yc - .85f, zf}, {xb - .02f, yc + .85f, zf + 2.55f}, OAK, 2 | 16); for (int s = -1; s <= 1; s += 2) r.box({xb - .08f, yc + s * ARS - .75f, zf + 1.75f}, {xb, yc + s * ARS + .75f, zf + 2.95f}, {128, 96, 60}, 2);
    for (int s = -1; s <= 1; s += 2) { float y = yc + s * ARS; r.chandelier({xa + 3.2f, y, 43.0f}, zc); for (float e : {-1.3f, 1.3f}) { r.box({xa + .9f, y + e - .42f, zf}, {xa + 1.75f, y + e + .42f, zf + .44f}, SOFA); r.box({xa + .75f, y + e - .42f, zf}, {xa + .95f, y + e + .42f, zf + .88f}, SOFA); } r.box({xa + 2.7f, y - .9f, zf + .42f}, {xa + 3.6f, y + .9f, zf + .47f}, OAK); r.box({xa + 4.6f, y - 1.0f, zf}, {xa + 5.4f, y + 1.0f, zf + .82f}, SOFA); }
    { size_t v0 = r.m.v.size(); r.m.tint = {255, 238, 200}; for (float x : {xa + 1.5f, xa + 4.6f}) r.m.lathe({{0, -.12f}, {.14f, -.09f}, {.19f, 0}}, 10, {x, yc, zc}, M_SASH); r.m.tint = {}; r.glow(v0, .30f); }
}
''')
i=s.index('void build(World& w) {'); j=s.index('}\n}  // namespace',i)
s=s[:i]+'''void build(World& w) {
    protos(w); garden(w);
    // main cornice: bed mould, corona, weathered top, then a plain blocking course .6 thick
    const std::vector<Prof> belt = {{0, 0}, {.03f, 0}, {.05f, .05f}, {.10f, .09f}, {.12f, .13f}, {.12f, .17f}, {.37f, .19f}, {.37f, .23f}, {.40f, .25f}, {.40f, .44f}, {.43f, .47f}, {.47f, .58f}, {.47f, .66f}, {.44f, .69f}, {.08f, .82f}, {.03f, .82f}, {.03f, BLTH}, {-.57f, BLTH}, {-.57f, .80f}};
    for (auto& h : HA) {
        Building* q = hero(w, h.bin); if (!q) continue; q->hero = true; const float dy = h.dy, yNc = (h.yN + h.yNi) / 2, ySc = (h.ySi + h.yS) / 2, yM = YM + dy, bN = h.yN + NB, bS = h.yS - NB; const bool wal = dy != 0;
        auto zAt = [&](float x, float y) { return w.groundZ(x, y) - .6f; }; auto wing = [](float c) { return std::vector<float>{c - 3.90f, c - .97f, c + .97f, c + 3.90f}; }; auto wingA = [](float c) { return std::vector<vec2>{{c - 3.90f, .52f}, {c - 2.44f, .30f}, {c - .97f, .50f}, {c + .97f, .50f}, {c + 2.44f, .30f}, {c + 3.90f, .52f}}; };
        std::vector<float> M; for (float o : {0.f, 2.95f, 5.13f, 8.02f, -2.95f, -5.13f, -8.02f}) M.push_back(yM + o); std::vector<vec2> MA; for (float y : M) MA.push_back({y, .30f});
        const float xc = 107.9f; std::vector<float> E = M; for (float c : wing(yNc)) E.push_back(c); for (float c : wing(ySc)) E.push_back(c); std::vector<vec2> EA; for (float c : E) EA.push_back({c, .46f});
        // the stone base
        Face f = faceOf(3, h.yNi, bN, XB); base(w, f, std::min(zAt(97, bN - 1), zAt(97, h.yNi)), rel(f, wing(yNc)), h.bin); f = faceOf(3, bS, h.ySi, XB); base(w, f, std::min(zAt(97, bS), zAt(97, h.ySi)), rel(f, wing(ySc)), h.bin + 1);
        f = faceOf(1, bS, bN, XF); base(w, f, std::min(zAt(118.5f, bN), zAt(118.5f, bS)), rel(f, E), h.bin + 7); if (!wal) { f = faceOf(2, XB, XF, bN); base(w, f, std::min(zAt(98, bN + 1), zAt(117, bN + 1)), rel(f, wing(xc)), h.bin + 5); }
        // stone, brick and attic above it
        f = faceOf(3, h.yNi, h.yN, XW); front(w, f, rel(f, wing(yNc)), relA(f, wingA(yNc)), h.bin, .88f, .88f); f = faceOf(3, h.yS, h.ySi, XW); front(w, f, rel(f, wing(ySc)), relA(f, wingA(ySc)), h.bin + 1, .88f, .88f);
        f = faceOf(3, h.ySi, h.yNi, XM); front(w, f, rel(f, M), relA(f, MA), h.bin + 2, .21f, .21f); f = faceOf(0, XW, XM, h.yNi); front(w, f, {f.len - 1.87f}, {{f.len - 1.87f, .30f}}, h.bin + 3, .50f, .95f); f = faceOf(2, XW, XM, h.ySi); front(w, f, {1.87f}, {{1.87f, .30f}}, h.bin + 4, .95f, .50f);
        f = faceOf(2, XW, XE, h.yN); front(w, f, rel(f, wing(xc)), relA(f, wingA(xc)), h.bin + 5, .88f, .88f); f = faceOf(0, XW, XE, h.yS); front(w, f, rel(f, wing(xc)), relA(f, wingA(xc)), h.bin + 6, .88f, .88f); f = faceOf(1, h.yS, h.yN, XE); front(w, f, rel(f, E), relA(f, EA), h.bin + 7, .88f, .88f);
        // continuous mouldings: main cornice over the second storey, start of the brick, sill course of the seventh, foot of the attic
        MeshBuilder& b = w.st; b.frame({0, 0, 0}); Path o{{{XW, h.yS}, {XE, h.yS}, {XE, h.yN}, {XW, h.yN}, {XW, h.yNi}, {XM, h.yNi}, {XM, h.ySi}, {XW, h.ySi}}, true}; const float hy = ARH, yc = YC + dy; const std::vector<vec2> lo{{XB, h.yNi}, {XL, h.yNi}, {XL, yc + hy}, {XB, yc + hy}, {XB, yc - hy}, {XL, yc - hy}, {XL, h.ySi}, {XB, h.ySi}}; std::vector<vec2> p; const float gN = HA[1].yN + NB;
        if (!wal) p = {{XF - .1f, gN}, {XF - .1f, bS}, {XF, bS}, {XF, bN}, {XB, bN}}; else p = {{XG, bN}, {XB, bN}}; p.insert(p.end(), lo.begin(), lo.end()); if (!wal) for (vec2 v : {vec2{XB, bS}, vec2{XG, bS}, vec2{XG, gN}}) p.push_back(v); else for (vec2 v : {vec2{XB, bS}, vec2{XF, bS}, vec2{XF, bN}}) p.push_back(v);
        b.tint = ST; { size_t v0 = b.v.size(); b.sweep(p, false, belt, BLT, M_LIMESTONE); for (size_t i = v0; i < b.v.size(); i++) if (b.v[i].p.z > BLT + .80f) { b.v[i].c[0] = 214; b.v[i].c[1] = 210; b.v[i].c[2] = 202; } }
        b.sweep(o.p, true, {{0, 0}, {.05f, 0}, {.06f, .05f}, {.10f, .09f}, {.14f, .13f}, {.14f, .20f}, {0, .24f}}, STO - .24f, M_LIMESTONE); b.sweep(o.p, true, {{0, 0}, {.05f, 0}, {.07f, .06f}, {.14f, .12f}, {.17f, .13f}, {.17f, .26f}, {0, .30f}}, SM - .30f, M_LIMESTONE); b.sweep(o.p, true, {{0, 0}, {.05f, 0}, {.05f, .08f}, {.09f, .10f}, {.13f, .16f}, {.13f, .22f}, {0, .26f}}, ATT - .22f, M_LIMESTONE);
        boxW(w, {XE - .1f, bS + .2f, 46.6f}, {XF - .1f, bN - .2f, BLT + BLTH - .01f}, M_LIMESTONE, STD, 16); for (float y : {bS, h.yN}) boxW(w, {XB + .1f, y, 46.6f}, {XF - .1f, y + NB, BLT + BLTH - .01f}, M_LIMESTONE, STD, 16);
        b.frame({0, 0, 0}); b.tint = STD; const std::vector<Prof> pl = {{0, -2.6f}, {.05f, -2.6f}, {.05f, -.03f}, {0, 0}}; b.sweep({{XB + .3f, bN}, {XB, bN}, {XB, h.yNi}, {XL, h.yNi}}, false, pl, PL, M_LIMESTONE); b.sweep({{XL, h.ySi}, {XB, h.ySi}, {XB, bS}, {XB + .3f, bS}}, false, pl, PL, M_LIMESTONE); b.sweep({{XF, bS}, {XF, bN}}, false, {{0, -4}, {.06f, -4}, {.06f, -.03f}, {0, 0}}, PL, M_LIMESTONE); b.tint = {};
        lounge(w, h); roof(w, h);
    }
    gateway(w);
'''+s[j:]
open(P,'w').write(s)
""")
open(P,'w').write(t)
