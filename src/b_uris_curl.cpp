// Clement Meadmore, Curl (1968), on the lawn before Uris Hall
#include "uris.h"
namespace uris {
// One square bar of steel, 1.22 m thick and 14 m long: a stub to the south-east, one full ring, and an arm rising to the west. The bar is carried
// along from its south-east end: K holds, at equal steps, how much it bends in its own two directions and how much it turns about itself (radians
// a metre). Both end faces were triangulated; the bends were fitted to outline and shading in ten views at once (tour 372 to 382, drone2 388 to
// 396, drone1 222, kid 1284), outline within 10 %.
void curl(World& w) {
    const vec3 K[] = {{.533f, .008f, -.003f}, {.091f, .073f, .045f}, {-.334f, .105f, .091f}, {-.761f, .034f, .138f}, {-1.071f, -.033f, .185f}, {-1.044f, .163f, .23f}, {-.626f, .677f, .28f}, {-.149f, 1.082f, .218f}, {.045f, .96f, .151f}, {.049f, .526f, .086f}, {.154f, .305f, .019f}, {.424f, .439f, -.045f}, {.665f, .637f, -.114f}, {.723f, .686f, -.096f}, {.66f, .615f, -.076f}, {.574f, .514f, -.055f}, {.515f, .374f, -.034f}, {.52f, .109f, -.014f}, {.583f, -.276f, .007f}, {.593f, -.573f, .006f}, {.45f, -.572f, .005f}, {.217f, -.353f, .004f}, {.041f, -.129f, .002f}, {-.025f, .017f, .001f}, {-.041f, .131f, 0}};
    const int nk = int(sizeof(K) / sizeof(K[0])) - 1, n = 96; const float len = 14.268f, h = .612f, ds = len / n; auto& m = w.st; m.frame({0, 0, 0}); m.tint = {34, 38, 49};      // dull dark paint: M_PAINT would lay pale dust on the upper sides
    auto turn = [](vec3 v, vec3 a, float t) { const float c = std::cos(t), s = std::sin(t); return v * c + cross(a, v) * s + a * (dot(a, v) * (1 - c)); };
    struct St { vec3 c, d, u, v; }; std::vector<St> st; vec3 p{3.536f, 52.197f, 48.111f}, d = normalize(vec3{-.727f, .523f, -.444f}), u{.627f, .769f, -.12f}; u = normalize(u - d * dot(u, d)); st.push_back({p, d, u, cross(u, d)});
    for (int i = 0; i < n; i++) {
        const float s = (i + .5f) / n * nk; const int j = std::min(int(s), nk - 1); const float f = s - j; const vec3 q = K[j] * (1 - f) + K[j + 1] * f, om = cross(d, u) * q.x + cross(d, cross(u, d)) * q.y + d * q.z; const float a = length(om) * ds; const vec3 ax = normalize(om);
        p = p + turn(d, ax, a / 2) * ds; d = normalize(turn(d, ax, a)); u = turn(u, ax, a); u = normalize(u - d * dot(u, d)); st.push_back({p, d, u, cross(u, d)});
    }
    const float c[5][2] = {{1, 1}, {-1, 1}, {-1, -1}, {1, -1}, {1, 1}}; auto P = [&](const St& q, int k) { return q.c + q.u * (c[k][0] * h) + q.v * (c[k][1] * h); };
    for (int f = 0; f < 4; f++) {      // each side a strip of its own, so that the four edges stay sharp
        const uint32_t b = uint32_t(m.v.size()); auto N = [&](const St& q) { return f == 0 ? q.v : f == 1 ? q.u * -1.f : f == 2 ? q.v * -1.f : q.u; };
        for (int i = 0; i <= n; i++) for (int e = 0; e < 2; e++) m.vert(P(st[i], f + e), N(st[i]), i * ds, e * 2 * h, M_FABRIC);
        const bool cw = dot(cross(P(st[1], f + 1) - P(st[0], f), P(st[0], f + 1) - P(st[1], f)), N(st[0])) < 0;
        for (uint32_t i = 0; i < uint32_t(n); i++) { const uint32_t q = b + 2 * i; if (cw) for (uint32_t t : {q, q + 1, q + 3, q, q + 3, q + 2}) m.i.push_back(t); else for (uint32_t t : {q, q + 3, q + 1, q, q + 2, q + 3}) m.i.push_back(t); }
    }
    for (int e = 0; e < 2; e++) { const St& a = e ? st.back() : st.front(); const vec3 out = e ? a.d : a.d * -1.f; if (dot(cross(P(a, 1) - P(a, 0), P(a, 2) - P(a, 0)), out) > 0) m.quad(P(a, 0), P(a, 1), P(a, 2), P(a, 3), M_FABRIC); else m.quad(P(a, 3), P(a, 2), P(a, 1), P(a, 0), M_FABRIC); }
    m.tint = {216, 214, 210}; m.box({-2.75f, 51.65f, 46.0f}, {2.7f, 54.65f, 46.455f}, M_CONCRETE, 16); m.tint = {};      // the pale slab it stands on
}
}
