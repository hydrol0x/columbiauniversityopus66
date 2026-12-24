// What stands on the flat roofs of the halls and houses north of 120th Street that have files of their own: lead-flashed vents, fans, hatches, runs of sheet-metal duct on feet, pipes on blocks,
// skylights over the older ones. The coats themselves are M_CITYROOF (shaders/rears.glsl); un::deck() lays them and notes where they are.
#include "campus.h"
#include "union_roofs.h"
namespace {
bool in(const std::vector<vec2>& p, vec2 q) { bool c = false; for (size_t i = 0, j = p.size() - 1; i < p.size(); j = i++) if ((p[i].y > q.y) != (p[j].y > q.y) && q.x < (p[j].x - p[i].x) * (q.y - p[i].y) / (p[j].y - p[i].y) + p[i].x) c = !c; return c; }
void build(World& w) {
    const size_t t0 = w.st.i.size(); int parts = 0; auto& b = w.st; auto& D = un::decks();
    for (size_t k = 0; k < D.size(); k++) {
        const auto& r = D[k]; Rng g(uint64_t(k) * 71 + 9); vec2 lo{1e9f, 1e9f}, hi{-1e9f, -1e9f}; float A = 0; for (size_t i = 0; i < r.p.size(); i++) { const vec2 q = r.p[i]; lo = {std::min(lo.x, q.x), std::min(lo.y, q.y)}; hi = {std::max(hi.x, q.x), std::max(hi.y, q.y)}; A += cross(q, r.p[(i + 1) % r.p.size()]) / 2; } A = std::fabs(A); if (A < 25) continue;
        std::vector<vec4> busy; for (auto& e : D) if (&e != &r && e.z > r.z + .5f && e.z < r.z + 60) { vec4 q{1e9f, 1e9f, -1e9f, -1e9f}; for (vec2 v : e.p) q = {std::min(q.x, v.x), std::min(q.y, v.y), std::max(q.z, v.x), std::max(q.w, v.y)}; busy.push_back(q); } for (vec4 q : r.keep) busy.push_back(q);      // upper storeys and lift houses
        auto free = [&](vec2 c, float hx, float hy) { for (int e = 0; e < 9; e++) if (!in(r.p, c + vec2{(e % 3 - 1) * (hx + .5f), (e / 3 - 1) * (hy + .5f)})) return false; for (vec4 q : busy) if (c.x + hx > q.x && c.x - hx < q.z && c.y + hy > q.y && c.y - hy < q.w) return false; return true; };
        auto spot = [&](float hx, float hy, vec2& q) { for (int t = 0; t < 24; t++) { q = {g.range(lo.x, hi.x), g.range(lo.y, hi.y)}; if (free(q, hx, hy)) { busy.push_back({q.x - hx - .3f, q.y - hy - .3f, q.x + hx + .3f, q.y + hy + .3f}); return true; } } return false; };
        auto put = [&](const char* n, float rad) { vec2 q; if (w.proto(n) < 0 || !spot(rad, rad, q)) return; w.put(n, {q.x, q.y, r.z}, g.i(4) * PI / 2, 0, 0, {}, g.range(.9f, 1.12f)); parts++; };
        b.frame({0, 0, 0}); if (A > 150) for (int n = 0; n < 1 + int(A > 500); n++) {      // duct: a long run, a leg down through the roof, straps and feet
            const bool x = g.i(2) != 0; const float L = g.range(2.2f, 5.f), h = .27f + .08f * g.i(3); vec2 q; if (!spot(x ? L : h + .1f, x ? h + .1f : L, q)) continue; const vec2 u = x ? vec2{1, 0} : vec2{0, 1}, s = x ? vec2{0, 1} : vec2{1, 0}; const float z = r.z + .45f; auto bx = [&](float a0, float a1, float hw, float z0, float z1, Mat m, int skip) { const vec2 p = q + u * a0 - s * hw, e = q + u * a1 + s * hw; b.box({p.x, p.y, z0}, {e.x, e.y, z1}, m, skip); };
            b.tint = {158, 162, 164}; bx(-L, L, h, z, z + 2 * h, M_ALU, 0); bx(L - 2 * h, L, h, r.z, z, M_ALU, 48); b.tint = {118, 122, 124}; for (float a = -L + 1.2f; a < L - .4f; a += 1.2f) bx(a - .025f, a + .025f, h + .025f, z - .025f, z + 2 * h + .025f, M_ALU, 0); b.tint = {70, 68, 64}; for (float a = -L + .3f; a < L - 1; a += 1.8f) for (float e : {-h, h - .06f}) { const vec2 p = q + u * a + s * e, v = p + vec2{.06f, .06f}; b.box({p.x, p.y, r.z}, {v.x, v.y, z}, M_IRON, 48); } parts++; }
        for (int n = 0; n < std::min(3, 1 + int(A / 350)); n++) { const bool x = g.i(2) != 0; vec2 q; const float L = g.range(2.f, 6.f); if (!spot(x ? L : .15f, x ? .15f : L, q)) continue; b.tint = g.i(2) ? Tint{156, 158, 156} : Tint{92, 76, 62}; const float hx = x ? L : .035f, hy = x ? .035f : L; b.box({q.x - hx, q.y - hy, r.z + .13f}, {q.x + hx, q.y + hy, r.z + .20f}, M_PAINT, 16); b.tint = {110, 88, 66}; for (float a = -L + .4f; a < L; a += 2) { const vec2 c = q + (x ? vec2{a, 0} : vec2{0, a}); b.box({c.x - .11f, c.y - .11f, r.z}, {c.x + .11f, c.y + .11f, r.z + .13f}, M_WOOD, 16 | 32); } }
        b.tint = {}; const int nv = std::min(10, 2 + int(A / 60)); for (int n = 0; n < nv; n++) put("rf_stack", .2f); for (int n = 0; n < std::min(4, int(A / 200) + g.i(2)); n++) put(g.i(3) ? "rf_fan" : "rf_goose", .55f); if (g.i(3)) put("rf_hatch", .7f); if (r.old) for (int n = 0; n < std::min(3, int(A / 180)); n++) put("rf_sky", 1.3f); if (A > 420 && g.i(3)) put("rf_frame", 2.4f); }
    b.tint = {}; fprintf(stderr, "roofs north of 120th Street: %zu decks, %d parts, %zu static triangles\n", D.size(), parts, (w.st.i.size() - t0) / 3);
}
Own reg({}, build, 2);
}
