p='src/hall1896.h'; s=open(p).read()
def sub(a,b,n=1):
    global s
    assert a in s,a[:100]; s=s.replace(a,b,n)
# blinds: most are half drawn
sub('c = v < .52f ? 0 : v < .62f ? 1 : v < .80f ? 2 : v < .90f ? 3 : 4;','c = v < .24f ? 0 : v < .34f ? 1 : v < .70f ? 2 : v < .90f ? 3 : 4;')
# cornice
i=s.index('    b.tint = mas::shade(s.stone, .80f); run(b, O, true, {{0, e - .20f}'); j=s.index('    along(p, .755f',i)
s=s[:i]+'''    const Tint moss{uint8_t(s.stone.r * .86f), uint8_t(s.stone.g * .93f), uint8_t(s.stone.b * .86f)};
    b.tint = s.stone; mas::stones(b, O, true, {{0, e - .20f}, {.03f, e - .19f}, {.03f, e - .11f}, {.045f, e - .10f}, {.055f, e - .03f}, {.09f, e}, {.10f, e + .15f}, {.02f, e + .155f}}, L, 1.5f, .25f, 12);
    b.tint = mas::shade(s.stone, .30f); run(b, O, true, {{.02f, e + .15f}, {.02f, e + .345f}, {.47f, e + .345f}, {.47f, e + .36f}}, 0, L); b.tint = moss; mas::stones(b, O, true, {{.47f, e + .36f}, {.495f, e + .37f}, {.50f, e + .56f}}, L, 1.5f, .55f, 11);      // the soffit is black with soot, the face of the cornice stained at every joint, green below the gutter
'''+s[j:]
sub('along(p, .755f, .06f, [&]','along(p, .90f, .06f, [&]')
# gutter colours
sub('b.tint = mas::shade(s.copper, .80f); run(b, O, true, {{.600f, e + .705f}','b.tint = s.copper; run(b, O, true, {{.600f, e + .705f}')
sub('rim = mas::shade(s.copper, .93f), egg = mas::shade(s.copper, .55f)','rim = mas::shade(s.copper, 1.08f), egg = mas::shade(s.copper, .55f)')
i=s.index(' if (isLong(s, k)) { acro(s.pav + .56f'); j=s.index(' }\n',s.index('acro(f.len - s.pav - .56f',i)-0); j=s.index('}',i)+1
s=s[:i]+s[j:]
# attic over the arch
sub('''std::vector<Op> op{{-1.735f, s.sill[3], s.sill[3] + s.high[3], .35f, 0}, {0, s.sill[3], s.sill[3] + s.high[3], .765f, 0}, {1.735f, s.sill[3], s.sill[3] + s.high[3], .35f, 0}}; wall(b, -s.cenHalf, s.cenHalf, s.attic, s.eave, s.cen * .5f, op, .26f, M_BRICK_HALL);''',
'''const float w0 = s.attic + .27f, w1 = s.eave - .19f; std::vector<Op> op{{-1.725f, w0, w1, .295f, 0}, {0, w0, w1, .75f, 0}, {1.725f, w0, w1, .295f, 0}}; wall(b, -s.cenHalf, s.cenHalf, s.attic, s.eave, -.01f, op, .30f, M_BRICK_HALL);
    b.tint = st; run(b, {{-2.71f, .3f}, {-2.71f, 0}, {2.71f, 0}, {2.71f, .3f}}, false, {{.10f, s.attic - .005f}, {.10f, s.attic + .02f}, {.05f, s.attic + .05f}, {.03f, w0 - .03f}, {.015f, w0}, {-.29f, w0 + .05f}}, 0, L);      // the brick piers stand on one long sloping sill''')
sub("sashAt(w, s, f, k, 3, m + o.x, y + .03f, o.z0, o.hw, s.high[3], rng);","sashAt(w, s, f, k, 3, m + o.x, y + .06f, o.z0 + .04f, o.hw, w1 - w0 - .04f, rng);")
sub('put("h96_carving", e * 3.28f, .0f, s.attic + .05f); b.tint = {}; b.frame({0, 0, 0});\n}\n// stone centre','{ b.box({e * 3.215f - .495f, -.06f, s.attic}, {e * 3.215f + .495f, .02f, s.eave - .15f}, L, 1 | 2 | 8); put("h96_carving", e * 3.215f, -.03f, s.attic + .05f); } b.tint = {}; b.frame({0, 0, 0});\n}\n// stone centre')
open(p,'w').write(s)
p='src/b_mathematics.cpp'; s=open(p).read()
sub('static void build(World& w) {','''// carved work as the drone film shows it (172 and 202 s): low relief on the attic slabs, the oval shield on its scrolled keystone over the arch, the stepped rings of the round windows, the small blocks under the cornice
static void carvings(World& w) {
    using namespace h96; const Mat L = M_PALESTONE; struct R { float t, y; };
    static auto ell = [](MeshBuilder& b, float cx, float cz, float rx, float rz, const std::vector<R>& p, int n, Mat m) { for (size_t i = 0; i + 1 < p.size(); i++) for (int k = 0; k < n; k++) { float a = 2 * PI * k / n, c = 2 * PI * (k + 1) / n; auto P = [&](float g, R q) { return vec3{cx + rx * q.t * std::cos(g), -q.y, cz + rz * q.t * std::sin(g)}; }; if (p[i + 1].t < .001f) b.tri(P(a, p[i]), P(c, p[i]), P(a, p[i + 1]), m); else b.quad(P(a, p[i]), P(c, p[i]), P(c, p[i + 1]), P(a, p[i + 1]), m); } };
    static auto leaf = [](MeshBuilder& b, vec2 p, float ang, float len, float wd, float h, float bend, Mat m) { const int n = 5; vec3 l0{}, m0{}, r0{}; for (int i = 0; i <= n; i++) { float t = float(i) / n, a = ang + bend * t, q = wd * std::sin(PI * std::min(1.f, .22f + .78f * t)); vec2 d{std::sin(a), std::cos(a)}; if (i) p = p + d * (len / n); vec3 c{p.x, -h * (.6f + .8f * t * t), p.y}, l{p.x - d.y * q, 0, p.y + d.x * q}, r{p.x + d.y * q, 0, p.y - d.x * q}; if (i) { b.quad(l0, m0, c, l, m); b.quad(m0, r0, r, c, m); } l0 = l; m0 = c; r0 = r; } };
    static auto roll = [](MeshBuilder& b, float x, float z, float r, float d, int n, Mat m) { b.cyl({x, 0, z}, {x, -d, z}, r, r * .97f, n, m); ell(b, x, z, r, r, {{.97f, d}, {.97f, d + .02f}, {.74f, d + .02f}, {.70f, d - .01f}, {.46f, d - .01f}, {.42f, d + .03f}, {0, d + .045f}}, n, m); };
    proto(w, "pale_h96_carving", [&](MeshBuilder& b, int l) { const int n = l == 0 ? 28 : l == 1 ? 14 : 8;
        ell(b, 0, 1.13f, .285f, .275f, {{1.12f, 0}, {1.12f, .035f}, {1.02f, .045f}, {.98f, .022f}, {.90f, .022f}, {.55f, .05f}, {0, .062f}}, n, L);      // the disc
        for (int k = -3; k <= 3; k++) leaf(b, {k * .022f, 1.76f}, k * .40f, .37f - .035f * std::abs(k), .050f, .050f, k * .16f, L);                         // the plume over it
        for (int e = -1; e <= 1; e += 2) { if (l < 2) { roll(b, e * .245f, 1.90f, .062f, .03f, l ? 7 : 12, L); roll(b, e * .19f, 1.625f, .050f, .03f, l ? 7 : 12, L); b.sphere({e * .055f, -.02f, 1.53f}, {.034f, .035f, .034f}, l ? 5 : 8, L); } leaf(b, {e * .03f, 1.72f}, e * 2.05f, .22f, .040f, .045f, -e * .5f, L); b.box({e * .205f - .022f, -.035f, .73f}, {e * .205f + .022f, 0, .86f}, L, 8 | 32); leaf(b, {0, .60f}, e * 1.85f, .29f, .045f, .045f, -e * 1.1f, L); if (l < 2) leaf(b, {0, .47f}, e * 1.85f, .19f, .030f, .035f, -e * 1.1f, L); }
        b.box({-.165f, -.040f, .70f}, {.165f, 0, .81f}, L, 32); b.box({-.135f, -.028f, .65f}, {.135f, 0, .70f}, L, 32 | 16); ell(b, 0, 1.47f, .075f, .055f, {{1, 0}, {.8f, .035f}, {0, .05f}}, l ? 6 : 12, L); }, 24, 60);
    proto(w, "pale_h96_shield", [&](MeshBuilder& b, int l) { const int n = l == 0 ? 36 : l == 1 ? 18 : 10;
        b.push(); prism(b, {{-.70f, .98f}, {.70f, .98f}, {.60f, 1.24f}, {.64f, 1.62f}, {.58f, 1.92f}, {.30f, 2.10f}, {0, 2.16f}, {-.30f, 2.10f}, {-.58f, 1.92f}, {-.64f, 1.62f}, {-.60f, 1.24f}}, -.12f, .02f, l ? 0 : .03f, L);
        ell(b, 0, 1.58f, .545f, .435f, {{1.04f, .10f}, {1.04f, .20f}, {.98f, .235f}, {.90f, .235f}, {.86f, .19f}, {.82f, .19f}, {.80f, .165f}, {.76f, .175f}, {.45f, .225f}, {0, .245f}}, n, L);
        for (int e = -1; e <= 1; e += 2) { roll(b, e * .66f, 1.06f, .125f, .20f, l ? 9 : 18, L); roll(b, e * .56f, 1.93f, .095f, .17f, l ? 8 : 16, L); leaf(b, {e * .62f, 1.84f}, PI - e * .12f, .66f, .070f, .20f, e * .10f, L); for (int q = 0; q < (l > 1 ? 0 : 7); q++) { float t = q / 6.f, r = .055f + .045f * std::sin(PI * (.2f + .8f * t)); b.sphere({e * (.60f + .05f * std::sin(q * 2.4f)), -.10f, .90f - .62f * t}, {r, r * .9f, r * 1.05f}, l ? 5 : 8, L); } leaf(b, {e * .60f, .24f}, PI, .22f, .05f, .07f, 0, L); }
        auto X = [](float z) { return .235f + .115f * z / .95f; }; auto Y = [](float z) { float t = z / .95f; return -(.17f + .17f * t * t); }; const int m = l ? 4 : 10; for (int q = 0; q < m; q++) { float z0 = .95f * q / m, z1 = .95f * (q + 1) / m; const float g[6] = {-1, -.40f, -.30f, .30f, .40f, 1}; for (int c = 0; c < 5; c++) { float d = c == 1 || c == 3 ? .05f : 0; auto P = [&](float u, float z, float dd) { return vec3{u * X(z), Y(z) + dd, z}; }; b.quad(P(g[c], z0, d), P(g[c + 1], z0, d), P(g[c + 1], z1, d), P(g[c], z1, d), L); if (d > 0) for (int h = 0; h < 2; h++) { float u = g[c + h]; vec3 A = P(u, z0, 0), B = P(u, z1, 0), C = P(u, z1, d), D = P(u, z0, d); if (h) b.quad(D, A, B, C, L); else b.quad(A, D, C, B, L); } } for (int e = -1; e <= 1; e += 2) { vec3 A{e * X(z0), Y(z0), z0}, B{e * X(z1), Y(z1), z1}, C{e * X(z1), .02f, z1}, D{e * X(z0), .02f, z0}; if (e > 0) b.quad(A, D, C, B, L); else b.quad(D, A, B, C, L); } }      // the keystone: a scroll with two flutes
        b.cyl({-.40f, -.30f, .97f}, {.40f, -.30f, .97f}, .095f, .095f, l ? 8 : 16, L); b.cyl({-.27f, -.20f, .06f}, {.27f, -.20f, .06f}, .065f, .065f, l ? 6 : 12, L); b.box({-.42f, -.22f, 1.03f}, {.42f, 0, 1.12f}, L); b.sphere({0, -.14f, 2.10f}, {.10f, .09f, .07f}, l ? 6 : 10, L); b.pop(); }, 28, 70);
    proto(w, "pale_h96_round", [&](MeshBuilder& b, int l) { ringOf(b, 0, l ? std::vector<vec2>{{.58f, -.25f}, {.60f, -.04f}, {.72f, .05f}, {.89f, .08f}, {.90f, -.06f}} : std::vector<vec2>{{.535f, -.25f}, {.535f, -.13f}, {.575f, -.12f}, {.580f, -.06f}, {.625f, -.05f}, {.630f, .015f}, {.670f, .02f}, {.690f, .045f}, {.720f, .05f}, {.735f, .085f}, {.870f, .09f}, {.900f, .06f}, {.900f, -.06f}}, l ? 18 : 44, L); });
    proto(w, "pale_h96_block", [&](MeshBuilder& b, int l) { b.box({-.115f, -.37f, .155f}, {.115f, .06f, .335f}, L, 32); if (!l) b.box({-.130f, -.385f, .285f}, {.130f, .06f, .335f}, L, 32); }, 40);      // small block under the cornice, black between
}
static void build(World& w) {''')
sub('    walls(w, s); base(w, s);','    for (float x : {21.045f, 22.77f, 24.495f}) s.rooms[h96::E].push_back({3, x, .5349f, 0}); carvings(w);\n    walls(w, s); base(w, s);')
sub('s.copper = {206, 222, 196};','s.copper = {232, 236, 220};')
open(p,'w').write(s)
