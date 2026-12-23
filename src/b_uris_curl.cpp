// Clement Meadmore, Curl (1968), on the lawn before Uris Hall
#include "uris.h"
namespace uris {
// One square bar of steel, made of straight pieces and round bends. The numbers were fitted to the outline of the sculpture in ten
// views at once (tour 372 to 382, drone2 388, 394, 396, drone1 222, kid 1284): where the bar begins, its bearing, rise and roll, half
// its thickness; then for every piece the straight length, the angle and radius of the bend after it, and the side it bends to.
void curl(World& w) {
    const float X[] = {/*FIT*/3.891f, 52.445f, 47.865f, 3.207f, -.078f, .573f, .685f, 3.059f, -1.955f, .835f, -1.553f, .51f, 2.598f, .997f, 5.509f, .339f, 1.93f, -1.557f, -1.521f, 2.033f/*END*/};
    const int pieces = (int(sizeof(X) / sizeof(X[0])) - 8) / 4; const float h = X[6]; auto& m = w.st; m.frame({0, 0, 0}); m.tint = {25, 26, 35};
    auto turn = [](vec3 v, vec3 a, float t) { const float c = std::cos(t), s = std::sin(t); return v * c + cross(a, v) * s + a * (dot(a, v) * (1 - c)); };
    struct St { vec3 c, u, v; float s; }; std::vector<St> st; vec3 p{X[0], X[1], X[2]}, d{std::cos(X[4]) * std::cos(X[3]), std::cos(X[4]) * std::sin(X[3]), std::sin(X[4])}, u = normalize(cross(d, {0, 0, 1})), v = cross(u, d); float s = 0;
    u = turn(u, d, X[5]); v = turn(v, d, X[5]); st.push_back({p, u, v, s});
    for (int k = 0; k < pieces; k++) {
        const float L = std::max(0.f, X[7 + 4 * k]), th = X[8 + 4 * k], r = std::max(std::fabs(X[9 + 4 * k]), h), ph = X[10 + 4 * k]; if (L > .005f) { p = p + d * L; s += L; st.push_back({p, u, v, s}); }
        const vec3 n = u * std::cos(ph) + v * std::sin(ph), ax = cross(d, n), c = p + n * (th < 0 ? -r : r), p0 = p, d0 = d, u0 = u, v0 = v; const int N = std::max(4, int(std::fabs(th) / .065f)); const float s0 = s;
        for (int i = 1; i <= N; i++) { const float t = th * i / N; p = c + turn(p0 - c, ax, t); u = turn(u0, ax, t); v = turn(v0, ax, t); s = s0 + r * std::fabs(t); st.push_back({p, u, v, s}); }
        d = turn(d0, ax, th);
    }
    p = p + d * X[7 + 4 * pieces]; s += X[7 + 4 * pieces]; st.push_back({p, u, v, s});
    const float c[5][2] = {{1, 1}, {-1, 1}, {-1, -1}, {1, -1}, {1, 1}}; auto P = [&](const St& q, float a, float b) { return q.c + q.u * (a * h) + q.v * (b * h); };
    for (size_t i = 0; i + 1 < st.size(); i++) for (int f = 0; f < 4; f++) {
        auto N = [&](const St& q) { return f == 0 ? q.v : f == 1 ? q.u * -1.f : f == 2 ? q.v * -1.f : q.u; }; const St &a = st[i], &b = st[i + 1];
        const uint32_t q0 = m.vert(P(a, c[f][0], c[f][1]), N(a), a.s, 0, M_PAINT), q1 = m.vert(P(a, c[f + 1][0], c[f + 1][1]), N(a), a.s, 2 * h, M_PAINT), q2 = m.vert(P(b, c[f + 1][0], c[f + 1][1]), N(b), b.s, 2 * h, M_PAINT), q3 = m.vert(P(b, c[f][0], c[f][1]), N(b), b.s, 0, M_PAINT);
        const bool cw = dot(cross(P(b, c[f + 1][0], c[f + 1][1]) - P(a, c[f][0], c[f][1]), P(a, c[f + 1][0], c[f + 1][1]) - P(b, c[f][0], c[f][1])), N(a)) < 0;
        if (cw) for (uint32_t t : {q0, q1, q2, q0, q2, q3}) m.i.push_back(t); else for (uint32_t t : {q0, q2, q1, q0, q3, q2}) m.i.push_back(t);
    }
    for (int e = 0; e < 2; e++) { const St& a = e ? st.back() : st.front(); const vec3 A = P(a, -1, -1), B = P(a, 1, -1), C = P(a, 1, 1), D = P(a, -1, 1), out = e ? d : cross(st[0].u, st[0].v) * (dot(cross(st[0].u, st[0].v), st[1].c - st[0].c) > 0 ? -1.f : 1.f); if (dot(cross(B - A, C - A), out) > 0) m.quad(A, B, C, D, M_PAINT); else m.quad(D, C, B, A, M_PAINT); }
    m.tint = {};
}
}
