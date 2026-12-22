// Winter planting of the campus: shrubs wrapped in burlap along South Field's walks, and the rings of bark mulch round the trees that stand in grass.
// Seen in the footage at 144 to 168 s and 1808 s (burlap) and at 76 and 420 s (mulch).
#include "campus.h"
// a row of low shrubs under one length of burlap: half-round section, a hump for each plant, slack folds between them, hem pegged to the soil
static void wrapped(World& w, vec2 a, vec2 b, float wd, float h, uint64_t seed) {
    MeshBuilder& m = w.st; Rng g(seed); float L = length(b - a); vec2 d = (b - a) * (1 / L), s{-d.y, d.x}; struct Hump { float t, o, r, h; }; std::vector<Hump> hp; for (float t = wd * .42f; t < L - wd * .3f; t += g.range(.60f, .95f)) hp.push_back({t, g.gauss() * wd * .06f, g.range(.40f, .60f), g.range(.74f, 1.06f)});
    const int K = 9; int n = std::max(4, int(L / .16f)); float ph = g.f() * 6; std::vector<vec3> P(size_t(n + 1) * K);
    for (int i = 0; i <= n; i++) for (int k = 0; k < K; k++) {
        float t = L * i / n, u = 2.f * k / (K - 1) - 1, end = clampf(std::min(t, L - t) / (wd * .55f), 0, 1); end = std::sqrt(end * (2 - end)); float o = u * wd * .5f * (.35f + .65f * end); float top = 0; for (auto& q : hp) { float e = (t - q.t) / q.r, f = (o - q.o) / (wd * .52f); top = std::max(top, q.h * std::sqrt(std::max(0.f, 1 - e * e * .62f - f * f * .9f))); }
        float sec = std::sqrt(std::max(0.f, 1 - u * u * .97f)), z = h * end * sec * (.42f + .58f * top); z += .013f * std::sin(t * 17 + u * 5 + ph) * sec * end + .010f * std::sin(t * 31 - u * 9 + ph * 2) * sec * end; vec2 q = a + d * t + s * (o + .014f * std::sin(t * 23 + ph)); P[size_t(i) * K + k] = {q.x, q.y, w.groundZ(q.x, q.y) + (k == 0 || k == K - 1 ? -.03f : z)};
    }
    m.frame({0, 0, 0}); { int t = g.i(16); m.tint = {uint8_t(136 + t), uint8_t(127 + t), uint8_t(103 + t)}; } uint32_t base = uint32_t(m.v.size());
    for (int i = 0; i <= n; i++) for (int k = 0; k < K; k++) { auto at = [&](int x, int y) { return P[size_t(std::min(n, std::max(0, x))) * K + size_t(std::min(K - 1, std::max(0, y)))]; }; vec3 N = normalize(cross(at(i + 1, k) - at(i - 1, k), at(i, k + 1) - at(i, k - 1))); if (N.z < 0) N = -N; vec3 p = at(i, k); m.vert(p, N, a.y + L * i / n, wd * 1.2f * k / (K - 1), M_BURLAP); }
    for (int i = 0; i < n; i++) for (int k = 0; k + 1 < K; k++) { uint32_t o = base + uint32_t(i * K + k); m.i.insert(m.i.end(), {o, o + K, o + K + 1, o, o + K + 1, o + 1}); } m.tint = {};
}
static void build(World& w) {
    // bench to bench along the two strips, hedge behind and walk in front; a short one at the gate
    const float by[6] = {-130.6f, -136.6f, -152.f, -167.6f, -182.6f, -201.6f}; uint64_t sd = 11;
    for (float x : {-10.1f, 9.1f}) for (int k = 0; k < 5; k++) {
        float y = by[k] - (k ? 1.35f : .1f), e = by[k + 1] + (k < 4 ? 1.35f : .2f); while (y - e > 1.f) { Rng g(sd * 7); float l = std::min(y - e, g.range(2.6f, 5.2f)); if (y - e - l < 1.2f) l = y - e; float y1 = y - l; bool gate = false; for (float gy : {-132.5f, -160.1f}) { if (y > gy - 1.25f && y1 < gy + 1.25f) { if (y > gy + 2.f) { y1 = gy + 1.25f; } else { y = gy - 1.25f; gate = true; } } } if (gate) continue; if (y - y1 > .8f) wrapped(w, {x + g.gauss() * .04f, y1 + .04f}, {x + g.gauss() * .04f, y - .04f}, g.range(.80f, .95f), g.range(.40f, .52f), sd++); else sd++; y = y1; }
    }
    // mulch rings
    MeshBuilder& m = w.st; int cnt = 0;
    for (auto& t : w.trees) {
        if (std::fabs(t.p.x) > 190 || t.p.y < -330 || t.p.y > 330) continue; vec2 c{t.p.x, t.p.y}; bool in = false; for (const char* sf : {"lawn", "ivy"}) if (auto it = w.ground.find(sf); it != w.ground.end() && !in && (sf[0] == 'l' || !litterBed(c.x, c.y))) for (auto& s : it->second) { vec2 A{s.a.x, s.a.y}, B{s.b.x, s.b.y}, C{s.c.x, s.c.y}; float x0 = std::min(A.x, std::min(B.x, C.x)), x1 = std::max(A.x, std::max(B.x, C.x)); if (c.x < x0 || c.x > x1) continue; float q = cross(B - A, C - A), u = cross(B - c, C - c) / q, v = cross(C - c, A - c) / q; if (u >= 0 && v >= 0 && u + v <= 1) { in = true; break; } } if (!in) continue;
        Rng g(uint64_t(std::fabs(c.x * 91 + c.y * 37)) + 5); float R0 = g.range(.85f, 1.25f), z0 = w.groundZ(c.x, c.y); const int S = 14; m.frame({0, 0, 0}); m.tint = {uint8_t(128 + g.i(18)), uint8_t(96 + g.i(12)), uint8_t(92 + g.i(12))}; uint32_t b = m.vert({c.x, c.y, z0 + .09f}, {0, 0, 1}, c.x, c.y, M_GRAVEL); float ph = g.f() * 6;
        for (int r = 0; r < 2; r++) for (int k = 0; k < S; k++) { float a = 6.28318f * k / S, R = R0 * (r ? 1 + .07f * std::sin(a * 3 + ph) + .05f * std::sin(a * 5 + ph * 2) : .62f); vec2 q = c + vec2{std::cos(a), std::sin(a)} * R; m.vert({q.x, q.y, w.groundZ(q.x, q.y) + (r ? -.012f : .055f)}, normalize(vec3{std::cos(a) * (r ? .22f : .06f), std::sin(a) * (r ? .22f : .06f), 1}), q.x, q.y, M_GRAVEL); }
        for (uint32_t k = 0; k < uint32_t(S); k++) { uint32_t n = (k + 1) % S; m.i.insert(m.i.end(), {b, b + 1 + k, b + 1 + n, b + 1 + k, b + 1 + S + k, b + 1 + S + n, b + 1 + k, b + 1 + S + n, b + 1 + n}); } cnt++;
    }
    m.tint = {}; fprintf(stderr, "planting: %d mulch rings\n", cnt);
}
static Own reg({}, build, 1);
