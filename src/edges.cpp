// The lines on the ground where one thing meets another: lawn and kerb, soil and paving, two pavings, and the foot of every wall, step and plinth. They are found once in the
// finished static geometry, so that nothing has to be marked by hand, and used twice: shaders/edges.glsl frays, soils and shades the surfaces along them, and the wind heaps
// leaves, twigs and grit against them here (litter()). Reference: the 4K films, notes in the table at the head of shaders/edges.glsl.
#include <unordered_map>
#include "render.h"
static bool groundMat(int m) {
    switch (m) { case M_GRANITE: case M_PINKGRANITE: case M_HERRINGBONE: case M_HEX: case M_ASPHALT: case M_SIDEWALK: case M_LAWN: case M_IVY: case M_LITTER: case M_GRAVEL: case M_CONCRETE: case M_PAVER: case M_BLUESTONE: case M_JURA: case M_DECKBRICK: case M_SETT: case M_TANPAVER: case M_HEXPALE:
        case M_BANK: case M_LEAFBED: case M_LIMESTONE: case M_BRICK_HALL: case M_BRICK_RED: case M_STEP: case M_STEPPINK: case M_MULCH: case M_SOIL: case M_STONEWALL: case M_SCHIST: return true; default: return false; }
}
static bool stair(int m) { return m == M_STEP || m == M_STEPPINK; }
bool softMat(int m) { return m == M_LAWN || m == M_IVY || m == M_LITTER || m == M_GRAVEL || m == M_BANK || m == M_LEAFBED || m == M_MULCH || m == M_SOIL; }
namespace {
const float C = 1.5f;      // side of a search square
struct Tri { vec3 a, b, c; uint8_t m; Tint t; };
struct Grid {
    std::vector<Tri> t; std::unordered_map<uint64_t, std::vector<uint32_t>> cell; std::unordered_map<uint64_t, float> top;      // top: highest ground in squares of four metres
    static uint64_t key(int i, int j) { return uint64_t(uint32_t(i + 100000)) << 32 | uint32_t(j + 100000); }
    static int f(float x) { return int(std::floor(x / C)); }
    void add(const Tri& q) {
        uint32_t k = uint32_t(t.size()); t.push_back(q); int i0 = f(std::min({q.a.x, q.b.x, q.c.x})), i1 = f(std::max({q.a.x, q.b.x, q.c.x})), j0 = f(std::min({q.a.y, q.b.y, q.c.y})), j1 = f(std::max({q.a.y, q.b.y, q.c.y}));
        // long thin triangles: only the squares they really touch
        vec2 A{q.a.x, q.a.y}, B{q.b.x, q.b.y}, D{q.c.x, q.c.y}; if (cross(B - A, D - A) < 0) std::swap(B, D); const vec2 v[3] = {A, B, D};
        for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) { bool hit = true; for (int e = 0; e < 3 && hit; e++) { vec2 p = v[e], d = v[(e + 1) % 3] - p, n{-d.y, d.x}; vec2 far{(n.x > 0 ? i + 1 : i) * C, (n.y > 0 ? j + 1 : j) * C}; hit = dot(far - p, n) >= -1e-3f; } if (hit) cell[key(i, j)].push_back(k); }
        float z = std::max({q.a.z, q.b.z, q.c.z}); for (int j = int(std::floor(std::min({q.a.y, q.b.y, q.c.y}) / 4)); j <= int(std::floor(std::max({q.a.y, q.b.y, q.c.y}) / 4)); j++) for (int i = int(std::floor(std::min({q.a.x, q.b.x, q.c.x}) / 4)); i <= int(std::floor(std::max({q.a.x, q.b.x, q.c.x}) / 4)); i++) { auto it = top.emplace(key(i, j), z).first; it->second = std::max(it->second, z); }
    }
    static bool in(const Tri& s, float x, float y, float& z) { float ax = s.b.x - s.a.x, ay = s.b.y - s.a.y, bx = s.c.x - s.a.x, by = s.c.y - s.a.y, d = ax * by - ay * bx; if (std::fabs(d) < 1e-9f) return false; float px = x - s.a.x, py = y - s.a.y, u = (px * by - py * bx) / d, v = (ax * py - ay * px) / d; if (u < -1e-4f || v < -1e-4f || u + v > 1.0001f) return false; z = s.a.z + (s.b.z - s.a.z) * u + (s.c.z - s.a.z) * v; return true; }
    // the highest surface under a point between two heights; next: the one of another material below it, no more than 6 cm
    int at(vec2 p, float lo, float hi, float& z, int* under = nullptr) const { auto it = cell.find(key(f(p.x), f(p.y))); if (it == cell.end()) return -1; int best = -1; float q; for (uint32_t k : it->second) if (in(t[k], p.x, p.y, q) && q > lo && q < hi && (best < 0 || q > z)) { best = int(k); z = q; } if (under && best >= 0) { *under = -1; for (uint32_t k : it->second) if (t[k].m != t[size_t(best)].m && in(t[k], p.x, p.y, q) && q > z - .06f && q <= z) *under = int(k); } return best; }
};
}
void buildEdges(World& w) {
    double t0 = nowSeconds(); w.edges.clear(); auto& V = w.st.v; auto& I = w.st.i; Grid G; const float R = 760;
    auto nz = [](vec3 a, vec3 b, vec3 c) { vec3 n = cross(b - a, c - a); float l = length(n); return l > 1e-8f ? n.z / l : 0.f; };
    for (size_t k = 0; k + 2 < I.size(); k += 3) { const Vtx &a = V[I[k]], &b = V[I[k + 1]], &c = V[I[k + 2]]; if (!groundMat(a.mat) || std::fabs(a.p.x) > R || std::fabs(a.p.y) > R + 40 || nz(a.p, b.p, c.p) < .80f) continue; vec3 m = (a.p + b.p + c.p) * (1 / 3.f); float g = w.groundZ(m.x, m.y); if (m.z > g + 1.1f || m.z < g - 1.5f) continue; G.add({a.p, b.p, c.p, a.mat, {a.c[0], a.c[1], a.c[2]}}); }
    double t1 = nowSeconds(); size_t raw = 0;
    // sides of triangles that have no neighbour of their own material
    std::unordered_map<uint64_t, uint8_t> side; side.reserve(G.t.size() * 3); auto pk = [](vec3 p) { return uint64_t(uint32_t(std::lround(p.x * 200))) * 0x9E3779B97F4A7C15ull ^ uint64_t(uint32_t(std::lround(p.y * 200))) * 0xC2B2AE3D27D4EB4Full ^ uint64_t(uint32_t(std::lround(p.z * 40))) * 0x165667B19E3779F9ull; };
    for (auto& t : G.t) { uint64_t a = pk(t.a), b = pk(t.b), c = pk(t.c); side[(a * 3 + b) ^ t.m] = 1; side[(b * 3 + c) ^ t.m] = 1; side[(c * 3 + a) ^ t.m] = 1; }
    auto put = [&](GroundEdge e) { if (!w.edges.empty()) { auto& l = w.edges.back(); vec2 d = l.b - l.a, f = e.b - e.a; float L = length(d), M = length(f); if (l.kind == e.kind && l.ml == e.ml && l.mr == e.mr && length(l.b - e.a) < .004f && std::fabs(l.zb - e.za) < .02f && std::fabs(l.dz - e.dz) < .02f && std::fabs(cross(d, f)) < 2e-3f * L * M && dot(d, f) > 0 && L + M < 12) { l.b = e.b; l.zb = e.zb; return; } } w.edges.push_back(e); };
    for (auto& t : G.t) { const vec3 p[3] = {t.a, t.b, t.c}; for (int e = 0; e < 3; e++) {
        const vec3 A = p[e], B = p[(e + 1) % 3]; if (side.count((pk(B) * 3 + pk(A)) ^ t.m)) continue; vec2 a{A.x, A.y}, b{B.x, B.y}; float L = length(b - a); if (L < .02f) continue; raw++; vec2 d = (b - a) * (1 / L), n{d.y, -d.x}; int m = std::max(1, int(std::ceil(L / .6f)));      // n points away from the triangle
        for (int i = 0; i < m; i++) {
            float u0 = float(i) / m, u1 = float(i + 1) / m, um = (u0 + u1) / 2, z = mixf(A.z, B.z, um), zi = 0, zo = 0; vec2 c = a + (b - a) * um; int un = -1, own = G.at(c - n * .015f, z - .3f, z + .45f, zi, &un); if (own < 0 || G.t[size_t(own)].m != t.m || std::fabs(zi - z) > .025f) continue;      // this rim lies hidden under something else
            int o = G.at(c + n * .015f, z - .9f, z + .45f, zo); if (o < 0) continue; auto& q = G.t[size_t(o)]; float dz = zo - z; if (q.m == t.m && std::fabs(dz) < .015f) continue;
            if (stair(t.m) && stair(q.m)) continue;      // stone.glsl looks after the treads
            if (un < 0 && !(dz < -.01f || (dz <= .01f && t.m < q.m))) continue;      // both end here: only one of the two sides notes the edge
            if (un >= 0 && G.t[size_t(un)].m != q.m && dz > .01f) continue;
            put({a + (b - a) * u0, a + (b - a) * u1, mixf(A.z, B.z, u0), mixf(A.z, B.z, u1), dz, t.m, q.m, 0, t.t, q.t});
        } } }
    size_t n0 = w.edges.size(); double t2 = nowSeconds();
    std::unordered_map<uint64_t, std::vector<uint32_t>> ledge; for (size_t k = 0; k < n0; k++) { auto& e = w.edges[k]; if (std::fabs(e.dz) < .03f) continue; float L = length(e.b - e.a); int m = std::max(1, int(L / .5f)); uint64_t last = 0; for (int i = 0; i <= m; i++) { vec2 p = e.a + (e.b - e.a) * (float(i) / m); uint64_t q = Grid::key(int(std::floor(p.x)), int(std::floor(p.y))); if (q != last) ledge[q].push_back(uint32_t(k)); last = q; } }
    auto known = [&](vec2 p, vec2 d) { for (int j = -1; j < 2; j++) for (int i = -1; i < 2; i++) { auto it = ledge.find(Grid::key(int(std::floor(p.x + i * .03f)), int(std::floor(p.y + j * .03f)))); if (it == ledge.end()) continue; for (uint32_t k : it->second) { auto& e = w.edges[k]; vec2 ab = e.b - e.a; float L = length(ab); if (std::fabs(cross(ab, d)) > .2f * L) continue; float t = clampf(dot(p - e.a, ab) / (L * L), 0, 1); if (length(p - (e.a + ab * t)) < .03f) return true; } } return false; };      // the rim of a raised surface is an edge of the first kind already
    // feet: where an upright face comes down to the ground
    for (size_t k = 0; k + 2 < I.size(); k += 3) {
        const Vtx &a = V[I[k]], &b = V[I[k + 1]], &c = V[I[k + 2]]; if (std::fabs(a.p.x) > R || std::fabs(a.p.y) > R + 40 || a.mat == M_IVY || a.mat == M_HEDGE) continue; float lo = std::min({a.p.z, b.p.z, c.p.z}), hi = std::max({a.p.z, b.p.z, c.p.z}); if (hi - lo < .05f) continue; { auto it = G.top.find(Grid::key(int(std::floor(a.p.x / 4)), int(std::floor(a.p.y / 4)))); if (it == G.top.end() || lo > it->second + 1.f) continue; }
        vec3 N = cross(b.p - a.p, c.p - a.p); float l = length(N); if (l < 1e-5f) continue; N = N * (1 / l); if (std::fabs(N.z) > .35f) continue; vec2 n = normalize(vec2{N.x, N.y}), d{-n.y, n.x}; const vec3 q[3] = {a.p, b.p, c.p}; float s[3], s0 = 1e9f, s1 = -1e9f; for (int e = 0; e < 3; e++) { s[e] = q[e].x * d.x + q[e].y * d.y; s0 = std::min(s0, s[e]); s1 = std::max(s1, s[e]); } if (s1 - s0 < .04f) continue; float off = q[0].x * n.x + q[0].y * n.y;
        int m = std::max(1, int(std::ceil((s1 - s0) / .8f))); for (int i = 0; i < m; i++) {
            float u0 = mixf(s0, s1, float(i) / m), u1 = mixf(s0, s1, float(i + 1) / m), um = (u0 + u1) / 2, zl = 1e9f, zh = -1e9f; for (int e = 0; e < 3; e++) { int f = (e + 1) % 3; if ((s[e] - um) * (s[f] - um) > 0 || std::fabs(s[e] - s[f]) < 1e-5f) continue; float z = mixf(q[e].z, q[f].z, (um - s[e]) / (s[f] - s[e])); zl = std::min(zl, z); zh = std::max(zh, z); } if (zh < zl) continue;
            vec2 P = d * um + n * off; float g = 0; int o = G.at(P + n * .03f, zl - .05f, zh - .05f, g); if (o < 0 || zl > g + .04f) continue; if (known(P, d)) continue;
            float ga = g, gc = g, zz; vec2 P0 = d * u0 + n * off, P1 = d * u1 + n * off; if (G.at(P0 + n * .03f + d * .02f, zl - .3f, g + .3f, zz) >= 0) ga = zz; if (G.at(P1 + n * .03f - d * .02f, zl - .3f, g + .3f, zz) >= 0) gc = zz; auto& t = G.t[size_t(o)];
            put({P1, P0, gc, ga, clampf(zh - g, .05f, 3), t.m, a.mat, 1, t.t, {a.c[0], a.c[1], a.c[2]}});      // the ground lies to the left
        }
    }
    double L[2] = {0, 0}; for (auto& e : w.edges) L[e.kind] += length(e.b - e.a); fprintf(stderr, "edges: %zu ground triangles, %zu rims (%zu raw, %.1f km), %zu feet (%.1f km), %.2f + %.2f + %.2fs\n", G.t.size(), n0, raw, L[0] / 1000, w.edges.size() - n0, L[1] / 1000, t1 - t0, t2 - t1, nowSeconds() - t2);
    if (const char* f = getenv("EDGEDUMP")) if (FILE* o = fopen(f, "wb")) { for (auto& e : w.edges) { float v[12] = {e.a.x, e.a.y, e.b.x, e.b.y, e.za, e.zb, e.dz, float(e.ml), float(e.mr), float(e.kind), 0, 0}; fwrite(v, 4, 12, o); } fclose(o); }
}

std::string edgeIds() { char b[300]; snprintf(b, sizeof b, "const int E_GRAVEL=%d,E_MULCH=%d,E_SOIL=%d,E_JURA=%d;\n", M_GRAVEL, M_MULCH, M_SOIL, M_JURA); return b; }
// for the shader: every square metre lists the lines within REACH of it
void Renderer::loadEdges(World& w) {
    double t0 = nowSeconds(); const float REACH = .36f; const int X0 = -760, Y0 = -800, CW = 1520, CH = 1600; auto& E = w.edges; std::vector<std::pair<uint32_t, uint32_t>> ref; ref.reserve(E.size() * 4);
    for (size_t k = 0; k < E.size(); k++) {
        auto& e = E[k]; vec2 a = e.a, ab = e.b - e.a; float L2 = std::max(dot(ab, ab), 1e-8f); int i0 = std::max(X0, int(std::floor(std::min(e.a.x, e.b.x) - REACH))), i1 = std::min(X0 + CW - 1, int(std::floor(std::max(e.a.x, e.b.x) + REACH))), j0 = std::max(Y0, int(std::floor(std::min(e.a.y, e.b.y) - REACH))), j1 = std::min(Y0 + CH - 1, int(std::floor(std::max(e.a.y, e.b.y) + REACH)));
        for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) {      // distance from the line to the square, by its middle and its corners
            float best = 9; for (int q = 0; q < 9; q++) { vec2 c{i + (q % 3) * .5f, j + (q / 3) * .5f}; float t = clampf(dot(c - a, ab) / L2, 0, 1); vec2 p = a + ab * t, h{clampf(p.x, float(i), i + 1.f), clampf(p.y, float(j), j + 1.f)}; best = std::min(best, length(p - h)); } if (best < REACH) ref.push_back({uint32_t((j - Y0) * CW + (i - X0)), uint32_t(k)}); }
    }
    std::sort(ref.begin(), ref.end()); std::vector<uint32_t> cell(size_t(CW) * CH), list; list.reserve(ref.size()); size_t most = 0, cut = 0; const size_t CAP = 40;
    for (size_t k = 0; k < ref.size();) { size_t e = k; while (e < ref.size() && ref[e].first == ref[k].first) e++; size_t n = e - k; most = std::max(most, n); std::vector<uint32_t> q; for (size_t i = k; i < e; i++) q.push_back(ref[i].second); if (n > CAP) { cut += n - CAP; std::partial_sort(q.begin(), q.begin() + CAP, q.end(), [&](uint32_t a, uint32_t b) { return length(E[a].b - E[a].a) > length(E[b].b - E[b].a); }); q.resize(CAP); } cell[ref[k].first] = uint32_t(list.size()) << 8 | uint32_t(q.size()); list.insert(list.end(), q.begin(), q.end()); k = e; }
    auto pack = [](Tint t) { return uint32_t(t.r >> 3) << 11 | uint32_t(t.g >> 2) << 5 | uint32_t(t.b >> 3); }; auto mm = [](float x) { return uint32_t(uint16_t(int16_t(clampf(x * 1000, -32000, 32000)))); }; auto bits = [](float x) { uint32_t u; memcpy(&u, &x, 4); return u; };
    const int TW = 2048; auto rows = [&](size_t n) { return std::max(1, int((n + TW - 1) / TW)); }; int h1 = rows(list.size()), h2 = rows(E.size() * 2); list.resize(size_t(h1) * TW); std::vector<uint32_t> seg(size_t(h2) * TW * 4);
    for (size_t k = 0; k < E.size(); k++) { auto& e = E[k]; uint32_t v[8] = {bits(e.a.x), bits(e.a.y), bits(e.b.x), bits(e.b.y), bits(e.za), mm(e.dz) << 16 | mm(e.zb - e.za), uint32_t(e.ml) | uint32_t(e.mr) << 7 | uint32_t(e.kind) << 14, pack(e.tr) << 16 | pack(e.tl)}; memcpy(&seg[k * 8], v, 32); }
    glGenTextures(3, texEd); auto up = [&](int k, GLenum in, GLenum fmt, int w, int h, const void* d) { glBindTexture(GL_TEXTURE_2D, texEd[k]); glTexImage2D(GL_TEXTURE_2D, 0, in, w, h, 0, fmt, GL_UNSIGNED_INT, d); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, p, GL_NEAREST); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, p, GL_CLAMP_TO_EDGE); };
    up(0, GL_R32UI, GL_RED_INTEGER, CW, CH, cell.data()); up(1, GL_R32UI, GL_RED_INTEGER, TW, h1, list.data()); up(2, GL_RGBA32UI, GL_RGBA_INTEGER, TW, h2, seg.data()); edR = {float(X0), float(Y0), float(CW), float(CH)};
    fprintf(stderr, "edges: %zu lines, %zu entries, at most %zu in a square (%zu left out), %.1f MB, %.2fs\n", E.size(), ref.size(), most, cut, (cell.size() * 4 + list.size() * 4 + seg.size() * 4) / 1e6, nowSeconds() - t0);
}
void Renderer::edgeUniforms(Prog& p, int u) { bind(u, GL_TEXTURE_2D, texEd[0], p, "uEdC"); bind(u + 1, GL_TEXTURE_2D, texEd[1], p, "uEdI"); bind(u + 2, GL_TEXTURE_2D, texEd[2], p, "uEdS"); glUniform4f(p.u("uEdR"), edR.x, edR.y, getenv("NOEDGES") ? 0 : edR.z, edR.w); }
