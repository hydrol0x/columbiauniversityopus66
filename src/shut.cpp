#include "shut.h"
#include "cook.h"
#include "inside.h"
#include <algorithm>
#include <cmath>
namespace {
// A side of the box: offset, and how much of a copy's half width and half height goes along with it (instXf)
struct Side { float o = 0, a = 0, c = 0; float at(const Inst& i, float h, float w) const { return o * i.scale + a * h + c * w; } };
struct Shut { uint32_t k = 0; Side x0, x1, z0, z1; float y0 = 0, y1 = 0; uint32_t slim = 0; }; std::vector<Shut> gShut;
struct Box { uint32_t s, j; vec3 p, lo, hi; float c, n; bool slim, off; }; std::vector<Box> gNear, gNext; vec3 gAt{1e9f, 0, 0}; size_t gS = 0, gJ = 0;      // gS, gJ: how far the search for the next ones has come
constexpr uint32_t DOOR = ~0u;      // Box::s of a shut door of a house one can enter: its leaves hang in no model of gShut, and the walls have a hole there. They stand at the end of gNear
const float REACH = 15;      // metres: farther than the camera ever is from the walker (Player::zoom), and what he goes until the next ones have been found
bool put(const World& w, Box& b) {
    const Shut& q = gShut[b.s]; if (b.j >= w.inst[q.k].size()) return false; const Inst& i = w.inst[q.k][b.j]; if (i.hw > 50 || std::fabs(i.p.x - b.p.x) + std::fabs(i.p.y - b.p.y) > 3) return false; /* the copies have been sorted anew, another one stands here now */ b.p = i.p; b.c = std::cos(i.yaw); b.n = std::sin(i.yaw); b.slim = q.slim; b.lo = {q.x0.at(i, i.hw, 0), q.y0 * i.scale, q.z0.at(i, i.hh, i.hw)}; b.hi = {q.x1.at(i, i.hw, 0), q.y1 * i.scale, q.z1.at(i, i.hh, i.hw)}; return b.hi.x > b.lo.x && b.hi.z > b.lo.z; }
vec3 own(const Box& b, vec3 p) { const vec3 d = p - b.p; return {d.x * b.c + d.y * b.n, d.y * b.c - d.x * b.n, d.z}; }
bool holds(const Box& b, vec3 p, float e) { const vec3 q = own(b, p); return q.x > b.lo.x - e && q.x < b.hi.x + e && q.y > b.lo.y - e && q.y < b.hi.y + e && q.z > b.lo.z - e && q.z < b.hi.z + e; }
}
void shut::make(const World& w) {
    std::vector<Shut> all(w.protos.size()); std::vector<uint8_t> does(all.size(), 0);
    parallelFor(int(all.size()), [&](int n) { const Proto& P = w.protos[size_t(n)]; const auto& I = w.inst[size_t(n)]; if (P.collide || P.foliage || P.tree || P.vehicle || P.day || P.eve || P.fair || P.snowy || P.veil || P.leafy || P.radius < .3f || I.empty() || P.name.rfind("in_", 0) == 0) return;
        const Mesh& g = P.lod[0];      // the finest: farther off a railing is one flat strip
        if (g.i.empty()) return;
        std::vector<std::pair<float, uint32_t>> size; for (uint32_t j = 0; j < I.size(); j++) size.push_back({I[j].hw + I[j].hh, j}); std::nth_element(size.begin(), size.begin() + long(size.size() / 2), size.end()); Inst t = I[size[size.size() / 2].second]; if (t.hw > 50) return; t.p = {0, 0, 0}; t.yaw = 0;      // a copy of middle size
        std::vector<vec3> v(g.v.size()); vec3 lo{1e9f, 1e9f, 1e9f}, hi{-1e9f, -1e9f, -1e9f}; Shut& q = all[size_t(n)]; q.k = uint32_t(n); for (uint32_t e : g.i) { const Vtx& x = g.v[e]; const vec3 p = v[e] = instXf(t, x); const float c = (x.ex[0] - 128) / 127.f; if (p.x < lo.x) lo.x = p.x, q.x0 = {x.p.x, x.u, 0}; if (p.x > hi.x) hi.x = p.x, q.x1 = {x.p.x, x.u, 0}; if (p.z < lo.z) lo.z = p.z, q.z0 = {x.p.z, x.v, c}; if (p.z > hi.z) hi.z = p.z, q.z1 = {x.p.z, x.v, c}; if (p.y < lo.y) lo.y = p.y, q.y0 = x.p.y; if (p.y > hi.y) hi.y = p.y, q.y1 = x.p.y; }
        const vec3 s = hi - lo; if (s.z < .7f || std::max(s.x, s.y) < .3f) return;
        auto share = [&](int way) {      // of a grid of rays through the box, how many meet something: 0 along y, 1 along x. An odd number of them, or every ray meets a bar of a railing with as many
            static const int N = 29; uint8_t hit[N][N] = {}; const float a0 = way ? lo.y : lo.x, da = (way ? s.y : s.x) / N, db = s.z / N; if (da < 1e-4f) return 1.f; for (size_t e = 0; e + 2 < g.i.size(); e += 3) { float a[3], b[3]; for (int c = 0; c < 3; c++) { const vec3& p = v[g.i[e + size_t(c)]]; a[c] = ((way ? p.y : p.x) - a0) / da - .5f; b[c] = (p.z - lo.z) / db - .5f; }
                const float det = (a[1] - a[0]) * (b[2] - b[0]) - (a[2] - a[0]) * (b[1] - b[0]); if (std::fabs(det) < 1e-9f) continue; const int i0 = std::max(0, int(std::ceil(std::min({a[0], a[1], a[2]})))), i1 = std::min(N - 1, int(std::floor(std::max({a[0], a[1], a[2]})))), j0 = std::max(0, int(std::ceil(std::min({b[0], b[1], b[2]})))), j1 = std::min(N - 1, int(std::floor(std::max({b[0], b[1], b[2]}))));
                for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) { const float u = ((float(i) - a[0]) * (b[2] - b[0]) - (a[2] - a[0]) * (float(j) - b[0])) / det, r = ((a[1] - a[0]) * (float(j) - b[0]) - (float(i) - a[0]) * (b[1] - b[0])) / det; if (u >= -1e-4f && r >= -1e-4f && u + r <= 1.0001f) hit[j][i] = 1; } }
            int n1 = 0; for (auto& r : hit) for (uint8_t h : r) n1 += h; return float(n1) / (N * N); };
        static const float MOST = .6f; const float thick = std::min(s.x, s.y), broad = std::max(s.x, s.y); const int front = s.x < s.y; if (share(front) < MOST || (thick > broad / 2 && share(1 - front) < MOST)) return;      // a window set deep into its wall is open at the sides, a column nowhere
        q.slim = std::max(s.x, s.y) < .5f; does[size_t(n)] = 1; }, 16);
    gShut.clear(); size_t copies = 0; for (size_t k = 0; k < all.size(); k++) if (does[k]) gShut.push_back(all[k]), copies += w.inst[k].size(); gAt = {1e9f, 0, 0}; fprintf(stderr, "shut: %zu of %zu models that stop nobody close the view, %zu copies, %.0f kB\n", gShut.size(), all.size(), copies, double(gShut.size() * sizeof(Shut)) / 1e3);
    if (getenv("SHUTLIST")) for (auto& q : gShut) fprintf(stderr, "shut %s%s, %zu copies\n", w.protos[q.k].name.c_str(), q.slim ? " (slim)" : "", w.inst[q.k].size());
}
void shut::ark(Ark& a) { a(gShut); gAt = {1e9f, 0, 0}; }
void shut::round(const World& w, vec3 feet, vec3 head) {
    while (!gNear.empty() && gNear.back().s == DOOR) gNear.pop_back();
    const bool leap = length(feet - gAt) > 12; if (leap) gNext.clear(), gS = gJ = 0; size_t left = leap ? ~size_t(0) : 5000;      // a hundred and forty thousand copies are looked through, some in each picture, round and round; after a leap all at once
    while (left && gS < gShut.size()) { const uint32_t k = gShut[gS].k; if (k >= w.inst.size() || gJ >= w.inst[k].size()) { gS++; gJ = 0; continue; } const auto& I = w.inst[k]; const size_t to = std::min(I.size(), gJ + std::min(left, I.size())); left -= to - gJ; for (; gJ < to; gJ++) if (const vec3 p = I[gJ].p; std::fabs(p.x - feet.x) < REACH && std::fabs(p.y - feet.y) < REACH && std::fabs(p.z - feet.z) < REACH) { Box b{}; b.s = uint32_t(gS); b.j = uint32_t(gJ); b.p = p; gNext.push_back(b); } }
    if (gS >= gShut.size()) gNear.swap(gNext), gNext.clear(), gS = gJ = 0, gAt = feet;
    for (auto& b : gNear) b.off = !put(w, b) || holds(b, head, .02f);      // doors turn
    for (auto& p : inside::plans()) if (p.all.has(feet, REACH)) for (auto& G : p.gate) if (G.kind != 'w' && G.leaves && std::hypot(G.at.x - feet.x, G.at.y - feet.y) < REACH && std::fabs(G.at.z - feet.z) < REACH && inside::shutBetween(G.to(0, G.in - .05f, 1), G.to(0, G.in + .05f, 1)) > .5f) {
        Box b{}; b.s = DOOR; b.p = G.at; b.c = std::cos(G.yaw); b.n = std::sin(G.yaw); b.lo = {-G.w / 2, G.in - .03f, 0}; b.hi = {G.w / 2, G.in + .03f, G.h}; b.off = holds(b, head, .02f); gNear.push_back(b); }
}
float shut::before(vec3 a, vec3 e, float most, bool slim) {
    for (auto& b : gNear) { if (b.off || (b.slim && !slim)) continue; const vec3 o = own(b, a), d{e.x * b.c + e.y * b.n, e.y * b.c - e.x * b.n, e.z}; float t0 = 0, t1 = most; bool from = true; /* each in a row of its own: read past .x, the browser's compiler took y and z for something else */ const float O[3] = {o.x, o.y, o.z}, D[3] = {d.x, d.y, d.z}, L[3] = {b.lo.x, b.lo.y, b.lo.z}, H[3] = {b.hi.x, b.hi.y, b.hi.z}; for (int c = 0; c < 3 && t0 <= t1; c++) { const float q = O[c], v = D[c], lo = L[c], hi = H[c]; if (std::fabs(v) < 1e-7f) { if (q < lo || q > hi) t1 = -1; continue; } float u0 = (lo - q) / v, u1 = (hi - q) / v; if (u0 > u1) std::swap(u0, u1); if (u0 > t0) t0 = u0, from = false; t1 = std::min(t1, u1); } if (t0 <= t1 && !from) most = t0; }
    return most; }
bool shut::in(vec3 p) { for (auto& b : gNear) if (!b.off && holds(b, p, .03f)) return true; return false; }
