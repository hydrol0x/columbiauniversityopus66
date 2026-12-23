// ---- flat arches between two piers ------------------------------------------------------------------
// hook: bit 1 (2) the stones at the left (right) end hook into the pier there. n: number of stones with the key, kw: width of the key, f: how much wider the fan is at the top
void flatArch(MeshBuilder& b, float x0, float x1, float y, bool up, int n, float kw, int hook, int seed, bool carved) {
    const float zb = up ? ZH : ZC, zt = (up ? ZCOR : ZS) + .03f, zj = up ? ZJ4 : ZJ2, z1 = up ? Z3 : Z1, W = x1 - x0, c = (x0 + x1) / 2, f = 1 + (up ? .50f : 1.20f) / W, in = up ? .11f : .17f, G = .024f, J = up ? .010f : .006f, d = SF, bev = up ? .030f : .010f, dr = up ? .022f : .008f; const Tint T = up ? Tint{238, 226, 196} : Tint{240, 230, 214};
    b.tint = mas::shade(ST, .42f); { const float a = hook & 1 ? x0 - SW : x0, e = hook & 2 ? x1 + SW : x1; b.quad({a, y - .004f, zj}, {e, y - .004f, zj}, {e, y - .004f, zt}, {a, y - .004f, zt}, LM); }
    const float p = (W - kw) / (n - 1); auto foot = [&](int i) { return x0 + p * i; }; auto at = [&](float u, float z) { return c + (u - c) * (1 + (f - 1) * (z - zb) / (zt - zb)); };      // left half; the right one is its mirror image
    int id = 0; auto put = [&](V2 q, std::vector<float> g, bool mir) { if (mir) { const size_t m = q.size(); V2 r; std::vector<float> h; for (size_t i = 0; i < m; i++) { r.push_back({2 * c - q[m - 1 - i].x, q[m - 1 - i].y}); h.push_back(g[(2 * m - 2 - i) % m]); } q = r; g = h; } stone(b, q, g, y, d, bev, dr); };
    for (int s = 0; s < 2; s++) {
        const bool m = s, hk = hook & (s ? 2 : 1); int i = 0; auto T1 = [&](int k) { return mas::vary(T, hash2(seed * 31 + s, k + up * 50), .045f); }; const float xs = x0 - SW, x2 = foot(1);
        if (hk) {
            b.tint = T1(90); if (up) put({{xs, zb}, {x0, zb}, {x0 - in, z1}, {xs, z1}}, {G, J, G, -1}, m); else put({{xs, zj}, {x0, zj}, {x0, zb}, {x0 - in, z1}, {xs, z1}}, {G, 0, J, G, -1}, m);
            b.tint = T1(0); if (up) { put({{x0, zb}, {x2, zb}, {at(x2, zt), zt}, {x0 - in, z1}}, {J * .5f, J, -1, J}, m); put({{x0 - in, z1}, {at(x2, zt), zt}, {xs, zt}, {xs, z1}}, {-1, 0, -1, G}, m); i = 1; }
            else { const float k2 = at(x2, Z2), x3 = foot(2); put({{x0, zb}, {x2, zb}, {k2, Z2}, {x0 - in, z1}}, {J * .5f, J, -1, J}, m); put({{x0 - in, z1}, {k2, Z2}, {xs, Z2}, {xs, z1}}, {-1, G, -1, G}, m); b.tint = T1(1); put({{x2, zb}, {x3, zb}, {at(x3, zt), zt}, {k2, Z2}}, {J * .5f, J, -1, J}, m); put({{k2, Z2}, {at(x3, zt), zt}, {xs, zt}, {xs, Z2}}, {-1, 0, -1, G}, m); i = 2; } }
        for (; i < n / 2; i++) { b.tint = T1(i); const float a = foot(i), e = foot(i + 1), ta = std::max(x0, at(a, zt)), te = std::max(x0 + .02f, at(e, zt)); put({{a, zb}, {e, zb}, {te, zt}, {ta, zt}}, {J * .5f, J, 0, i ? J : 0}, m); }
    }
    const float k0 = foot(n / 2), kt = at(k0, zt); b.tint = mas::shade(T, 1.02f); if (!carved) stone(b, {{k0, zb}, {2 * c - k0, zb}, {2 * c - kt, zt}, {kt, zt}}, {J * .5f, J, 0, J}, y, d, bev, dr); else stone(b, {{k0 - .01f, zb - .05f}, {2 * c - k0 + .01f, zb - .05f}, {2 * c - kt, zt}, {kt, zt}}, {0, J, 0, J}, y, d + .035f, .012f, .012f);
    b.tint = {};
}
int stonesOf(float W, bool up) { return up ? (W < 3.1f ? 9 : W < 4 ? 11 : W < 5.2f ? 13 : 15) : (W < 4 ? 9 : 13); }
// ---- strips of headers that stand out by turns, one cell wide or a chequer of several; whole courses, on the bed joints of the wall
void teethProtos(World& w) {
    const mas::Sheet s = mas::sheet(BM); const float hd = s.hd, c = s.course, out = .028f;
    for (int k = 0; k < 8; k++) { const bool hor = k & 1, lng = k & 2, two = k & 4; const int nx = hor ? (lng ? 8 : 2) : two ? 2 : 1, nz = hor ? (two ? 3 : 1) : lng ? 8 : 2; char nm[24]; snprintf(nm, sizeof nm, "kt_%s%d%s", hor ? "h" : "v", two ? 2 : 1, lng ? "l" : "s"); Part P;
        for (int l = 0; l < 3; l++) { MeshBuilder& b = P.k[l]; b.tint = BK; const float x0 = -nx * hd / 2; if (l == 2) { b.tint = mas::shade(BK, .80f); b.quad({x0, -.012f, 0}, {-x0, -.012f, 0}, {-x0, -.012f, nz * c}, {x0, -.012f, nz * c}, BM); continue; }
            for (int j = 0; j < nz; j++) for (int i = 0; i < nx; i++) if (((i + j) & 1) == 0) { const float a = x0 + i * hd + .003f, e = a + hd - .006f, z = j * c + .003f, t = z + c - .006f; b.tint = BK; mas::brickFace(b, {a, -out, z}, {e, -out, z}, {e, -out, t}, {a, -out, t}, true, k * 131 + i * 17 + j * 5, BM); b.tint = mas::shade(BK, .62f); b.quad({a, 0, z}, {e, 0, z}, {e, -out, z}, {a, -out, z}, BM); if (l) continue; b.quad({a, -out, t}, {e, -out, t}, {e, 0, t}, {a, 0, t}, BM); b.quad({a, 0, z}, {a, -out, z}, {a, -out, t}, {a, 0, t}, BM); b.quad({e, -out, z}, {e, 0, z}, {e, 0, t}, {e, -out, t}, BM); } }
        reg3(w, nm, P, 26, 95, 1e9f, .5f, false); }
}
struct Fc { Face f; World& w; MeshBuilder& b;
    void in(Tint t = {}) { b.frame({f.o.x, f.o.y, 0}, f.yaw); b.tint = t; }
    void put(const char* n, float x, float y, float z, float W = 0, float H = 0, Tint t = {}, float seed = -1, float s = 1) { w.put(n, fp(f, x, y, z), f.yaw, W / 2, H / 2, t, s, seed); }
    void wall(float x0, float x1, float z0, float z1, std::vector<Opening> op, float rev, Mat m, Tint t, float y = 0, float ch = 0, float cz = 0) { std::sort(op.begin(), op.end(), [](const Opening& a, const Opening& c) { return a.x < c.x; }); in(t); size_t v0 = b.v.size(); b.wall(x0, x1, z0, z1, op, rev, m, y); if (ch > 0) mas::joints(b, v0, ch, cz); }
    void box(vec3 a, vec3 c, Mat m, Tint t, int skip = NOB) { if (a.x > c.x) std::swap(a.x, c.x); in(t); b.box(a, c, m, skip); }
};
float bed(float z) { const float c = mas::sheet(BM).course; return std::round(z / c) * c; }
void teethV(Fc& F, float x, float z0, float z1, float y, int cells) { const float c = mas::sheet(BM).course; int n = int(std::lround((z1 - z0) / c)); float z = bed(z0); while (n >= 2) { bool l = n >= 8; F.put(cells > 1 ? l ? "kt_v2l" : "kt_v2s" : l ? "kt_v1l" : "kt_v1s", x, y, z); z += (l ? 8 : 2) * c; n -= l ? 8 : 2; } }
void teethH(Fc& F, float x0, float x1, float z, float y, int cells) { const float h = mas::sheet(BM).hd; int n = int((x1 - x0) / h + .3f); float x = (x0 + x1) / 2 - (n / 2 * 2) * h / 2; while (n >= 2) { bool l = n >= 8; F.put(cells > 1 ? l ? "kt_h2l" : "kt_h2s" : l ? "kt_h1l" : "kt_h1s", x + (l ? 4 : 1) * h, y, bed(z)); x += (l ? 8 : 2) * h; n -= l ? 8 : 2; } }
void frame(Fc& F, float x0, float x1, float z0, float z1, float y, int cells) {      // a border: outer edges given
    const mas::Sheet s = mas::sheet(BM); const float hw = s.hd * cells / 2, H = s.course * (cells > 1 ? 3 : 1); z1 = bed(z1); z0 = bed(z0); teethH(F, x0 + 2 * hw, x1 - 2 * hw, z1 - H, y, cells); teethH(F, x0 + 2 * hw, x1 - 2 * hw, z0, y, cells); for (float x : {x0 + hw, x1 - hw}) teethV(F, x, z0, z1, y, cells);
}
