// Where the plan of the city's streets meets that of Riverside Drive or Morningside Drive, the kerb of a corner came from one and the kerb along the Drive from the other. They ran past each other: a stub of stone out in the road, a metre without any,
// bare earth between. Here the kerb is drawn once more across each such join: from a point of the one, in its direction, to a point of the other, in an easy bend; the road, the strip under the stones and the pavement
// are cut out in a band along it and laid anew, at the heights they have at its rims.
#include "world.h"
#include <algorithm>
#include <array>
#include <cmath>
void riversideCut(World& w, const std::vector<vec2>& poly, bool sheets = false);      // area_riverside.cpp: the ground of the park has sheets of its own, with slivers under the kerb
const std::vector<std::array<float, 4>>& kerbRamps();      // area_ramps.cpp
namespace {
struct Join { vec2 a, b; const char* behind = "sidewalk"; bool clear = false; };      // the last good corner of the one kerb, the first of the other; what lies behind the stones; whether a spur of the old kerb is left on the road
const Join JOINS[] = {
    {{-319.37f, -115.19f}, {-318.22f, -114.19f}},      // Riverside Drive and 116th Street
    {{-335.30f, -181.57f}, {-334.85f, -183.55f}},      // 115th
    {{-337.67f, -197.90f}, {-336.743f, -195.535f}},
    {{-339.26f, -261.90f}, {-337.82f, -263.96f}},      // 114th
    {{-332.48f, -280.19f}, {-332.72f, -277.69f}},
    {{-318.11f, -91.09f}, {-317.36f, -93.39f}},        // 116th, its north side
    {{-317.14f, 133.41f}, {-316.30f, 135.82f}},        // 119th
    {{-317.20f, 150.65f}, {-316.42f, 147.37f}},
    {{-334.48f, -360.52f}, {-334.50f, -363.95f}, "parkgrass", true},      // the islands at 113th
    {{-317.22f, -341.74f}, {-316.71f, -342.83f}, "sidewalk", true},
    {{-323.72f, -339.81f}, {-324.33f, -340.52f}, "parkpath", true},
    {{-335.08f, -335.56f}, {-334.53f, -336.61f}, "parkgrass", true},
    {{302.31f, 55.19f}, {302.31f, 56.46f}},            // Morningside Drive and 117th Street: a step of the kerb was missing between two surveys
};
using Poly = std::vector<vec3>;
float turn(vec2 a, vec2 b, vec3 p) { return (b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x); }
// what is left of p outside the convex, counter-clockwise outline o
void outside(Poly p, const std::array<vec2, 4>& o, std::vector<Poly>& out) {
    const size_t was = out.size(); const Poly whole = p; for (size_t e = 0; e < 4; e++) { const vec2 a = o[e], b = o[(e + 1) % 4]; Poly in, off; for (size_t i = 0; i < p.size(); i++) { const vec3 q = p[i], r = p[(i + 1) % p.size()]; const float h = turn(a, b, q), g = turn(a, b, r); if (h >= 0) in.push_back(q); if (h <= 0) off.push_back(q); if (h * g < 0) { const vec3 x = q + (r - q) * (h / (h - g)); in.push_back(x); off.push_back(x); } }
        auto wide = [](const Poly& q) { float s = 0; for (size_t i = 1; i + 1 < q.size(); i++) s += std::fabs((q[i].x - q[0].x) * (q[i + 1].y - q[0].y) - (q[i].y - q[0].y) * (q[i + 1].x - q[0].x)); return s > 2e-6f; };
        if (off.size() > 2 && wide(off)) out.push_back(off); p = in; if (p.size() < 3 || !wide(p)) { out.resize(was); out.push_back(whole); return; } }
}
}
// within such a band everything is laid from rim to rim: no faces under single edges there (groundRims in area_patches.cpp)
bool kerbJoined(vec2 p) { for (const Join& J : JOINS) { const vec2 d = J.b - J.a; const float L = length(d), t = dot(p - J.a, d) / (L * L); if (t > -.8f / L && t < 1 + .8f / L && std::fabs(cross(d, p - J.a)) / L < .72f) return true; } return false; }
void kerbJoins(World& w) {
    int done = 0; auto& F = w.curbFaces; for (const Join& J : JOINS) {
        // the corners of the kerbs as they are, and which way each goes on
        auto end = [&](vec2 at, vec2 other, vec3& foot, float& high, vec2& dir) { float best = .12f; for (size_t k = 0; k + 3 < F.size(); k += 4) for (size_t e : {0, 1}) { const vec3 p = F[k + e], q = F[k + 1 - e], t = F[k + 3 - e]; const float d = std::hypot(p.x - at.x, p.y - at.y) + (std::hypot(q.x - other.x, q.y - other.y) < std::hypot(p.x - other.x, p.y - other.y) ? .06f : 0.f); if (d < best && std::hypot(p.x - q.x, p.y - q.y) > .01f) { best = d; foot = p; foot.z = std::min(p.z, t.z); high = std::fabs(t.z - p.z); dir = normalize(vec2{p.x - q.x, p.y - q.y}); } } return best < .12f; };
        vec3 a, b; float ha = 0, hb = 0; vec2 da, db; if (!end(J.a, J.b, a, ha, da) || !end(J.b, J.a, b, hb, db)) { fprintf(stderr, "kerb joins: nothing to join at %.2f %.2f\n", J.a.x, J.a.y); continue; }
        const float L = std::hypot(b.x - a.x, b.y - a.y); const int n = std::max(6, int(L / .16f)); std::vector<vec3> P(size_t(n) + 1); std::vector<vec2> N(size_t(n) + 1);
        for (int i = 0; i <= n; i++) { const float t = float(i) / n, u = t * t, v = u * t, h0 = 2 * v - 3 * u + 1, h1 = v - 2 * u + t, h2 = 3 * u - 2 * v, h3 = v - u; P[size_t(i)] = {a.x * h0 + b.x * h2 + L * (da.x * h1 - db.x * h3), a.y * h0 + b.y * h2 + L * (da.y * h1 - db.y * h3), mixf(a.z, b.z, t)}; }
        std::vector<SurfTri> road, walk; const float R = L + 3; auto near = [&](const SurfTri& t) { return std::max({t.a.x, t.b.x, t.c.x}) > a.x - R && std::min({t.a.x, t.b.x, t.c.x}) < a.x + R && std::max({t.a.y, t.b.y, t.c.y}) > a.y - R && std::min({t.a.y, t.b.y, t.c.y}) < a.y + R; };
        for (auto& t : w.ground["road"]) if (near(t)) road.push_back(t); for (auto& t : w.ground[J.behind]) if (near(t)) walk.push_back(t);
        auto zAt = [](const std::vector<SurfTri>& S, vec2 p, float else_) { float best = .5f, z = else_; for (auto& t : S) { const vec2 A{t.a.x, t.a.y}, B{t.b.x, t.b.y}, C{t.c.x, t.c.y}; const float D = cross(B - A, C - A); if (std::fabs(D) < 1e-8f) continue; const float u = cross(B - p, C - p) / D, v = cross(C - p, A - p) / D, q = 1 - u - v; if (u > -1e-4f && v > -1e-4f && q > -1e-4f) return u * t.a.z + v * t.b.z + q * t.c.z; for (vec3 k : {t.a, t.b, t.c}) { const float d = std::hypot(k.x - p.x, k.y - p.y); if (d < best) { best = d; z = k.z; } } } return z; };
        // the pavement lies on the side where its triangles are
        const size_t m = size_t(n / 2); auto side = [&](size_t i) { const vec3 &p = P[i ? i - 1 : 0], &q = P[std::min(i + 1, P.size() - 1)]; return normalize(vec2{-(q.y - p.y), q.x - p.x}); }; const vec2 s0 = side(m); auto isWalk = [&](vec2 p) { return zAt(walk, p, -1e9f) > -1e8f; }; int left = 0; for (float o : {.8f, 1.2f, 1.6f}) left += int(isWalk({P[m].x + s0.x * o, P[m].y + s0.y * o})) - int(isWalk({P[m].x - s0.x * o, P[m].y - s0.y * o})); const float way = left >= 0 ? 1.f : -1.f;
        for (size_t i = 0; i < P.size(); i++) N[i] = side(i) * way; N[0] = vec2{-da.y, da.x} * way; N[P.size() - 1] = vec2{db.y, -db.x} * way;
        const float OUT = .45f, IN = .60f, WIDE = .18f; auto at = [&](size_t i, float o) { return vec2{P[i].x + N[i].x * o, P[i].y + N[i].y * o}; };
        struct Row { vec3 out, foot, top, back, in, walk; }; std::vector<Row> Q; for (size_t i = 0; i < P.size(); i++) { const float t = float(i) / float(n), top = P[i].z + mixf(ha, hb, t); const vec2 o = at(i, -OUT), k = at(i, WIDE), e = at(i, IN); Q.push_back({{o.x, o.y, zAt(road, o, P[i].z)}, P[i], {P[i].x, P[i].y, top}, {k.x, k.y, top}, {e.x, e.y, zAt(walk, e, top)}, {}}); }
        // Along the Drive the survey's pavement lies up to a hand higher than its kerb (kerbstones.cpp makes the stones taller there): the new kerb is as high as the pavement behind it, in one easy line.
        // In the ramp of a crossing it lies lower, and the stones go down with it.
        { std::vector<float> h; for (size_t i = 0; i < Q.size(); i++) { const float high = Q[i].top.z - Q[i].foot.z, z = zAt(walk, at(i, .25f), Q[i].in.z); bool ramp = false; for (auto& r : kerbRamps()) ramp = ramp || std::hypot(r[0] - Q[i].foot.x, r[1] - Q[i].foot.y) < 1.7f; h.push_back(clampf(z, ramp ? Q[i].foot.z + std::min(.012f, high) : Q[i].top.z, Q[i].top.z + std::min(.14f, .28f - high))); }
          h.front() = std::max(h.front(), Q.front().top.z); h.back() = std::max(h.back(), Q.back().top.z);
          for (int k = 0; k < 6; k++) { auto o = h; for (size_t i = 1; i + 1 < h.size(); i++) h[i] = (o[i - 1] + o[i] * 2 + o[i + 1]) / 4; }
          for (size_t i = 0; i < Q.size(); i++) { Q[i].top.z = Q[i].back.z = h[i]; Q[i].walk = {Q[i].back.x, Q[i].back.y, h[i]}; } }
        // out with what lay there
        std::vector<std::array<vec2, 4>> band; for (size_t i = 0; i + 1 < P.size(); i++) { std::array<vec2, 4> q{at(i, -OUT), at(i + 1, -OUT), at(i + 1, IN), at(i, IN)}; if (way < 0) std::swap(q[1], q[3]); band.push_back(q); }
        for (auto& q : band) riversideCut(w, {q.begin(), q.end()}, true);
        for (size_t i : {size_t(0), P.size() - 1}) { const vec2 g = i ? vec2{-db.x, -db.y} : vec2{-da.x, -da.y}, p = at(i, -OUT), q = at(i, WIDE); riversideCut(w, {p, q, q + g * .7f, p + g * .7f}, true); }      // and half a metre on, under the old kerb
        for (auto& kv : w.ground) { std::vector<SurfTri> keep, cut; for (auto& t : kv.second) (near(t) ? cut : keep).push_back(t); if (cut.empty()) continue; for (auto& t : cut) { std::vector<Poly> cur{{t.a, t.b, t.c}}; for (auto& q : band) { std::vector<Poly> nx; for (auto& p : cur) outside(p, q, nx); cur.swap(nx); } auto same = [](vec3 p, vec3 q) { return p.x == q.x && p.y == q.y; }; if (cur.size() == 1 && cur[0].size() == 3 && same(cur[0][0], t.a) && same(cur[0][1], t.b) && same(cur[0][2], t.c)) { keep.push_back(t); continue; } for (auto& p : cur) for (size_t i = 1; i + 1 < p.size(); i++) { SurfTri s = t; s.a = p[0]; s.b = p[i]; s.c = p[i + 1]; if (length(cross(s.b - s.a, s.c - s.a)) > 1e-6f) keep.push_back(s); } } kv.second.swap(keep); }
        { std::vector<vec3> o; for (size_t k = 0; k + 3 < F.size(); k += 4) { const vec3 c = (F[k] + F[k + 1]) * .5f; bool in = false; for (auto& q : band) { bool i = true; for (size_t e = 0; e < 4; e++) i = i && turn(q[e], q[(e + 1) % 4], c) > -1e-4f; in = in || i; } if (!in) o.insert(o.end(), F.begin() + long(k), F.begin() + long(k) + 4); } F.swap(o); }
        // a spur of the old kerb out on the road becomes road
        if (J.clear) { auto off = [&](vec2 c) { size_t b = 0; float d = 1e9f; for (size_t i = 0; i < P.size(); i++) { const float q = std::hypot(P[i].x - c.x, P[i].y - c.y); if (q < d) { d = q; b = i; } } return d < 2.2f && dot(vec2{c.x - P[b].x, c.y - P[b].y}, N[b]) < -.02f && (b > 0 || dot(vec2{c.x - P[0].x, c.y - P[0].y}, J.b - J.a) > 0) && (b + 1 < P.size() || dot(vec2{c.x - P[b].x, c.y - P[b].y}, J.a - J.b) > 0); };
            for (const char* kind : {"curb", "yard", J.behind}) { auto& S = w.ground[kind]; std::vector<SurfTri> keep, gone; for (auto& t : S) (near(t) && off({(t.a.x + t.b.x + t.c.x) / 3, (t.a.y + t.b.y + t.c.y) / 3}) ? gone : keep).push_back(t); S.swap(keep); for (auto& t : gone) { for (vec3* p : {&t.a, &t.b, &t.c}) p->z = zAt(road, {p->x, p->y}, P[m].z) - .003f; w.ground["road"].push_back(t); } }
            std::vector<vec3> o; for (size_t k = 0; k + 3 < F.size(); k += 4) if (!off({(F[k].x + F[k + 1].x) / 2, (F[k].y + F[k + 1].y) / 2})) o.insert(o.end(), F.begin() + long(k), F.begin() + long(k) + 4); F.swap(o); }
        // and in with the new
        auto quad = [&](const char* kind, vec3 p, vec3 q, vec3 r, vec3 s) { if (way < 0) std::swap(q, s); w.ground[kind].push_back({p, q, r}); w.ground[kind].push_back({p, r, s}); }; auto low = [](vec3 p) { p.z -= .012f; return p; };
        for (size_t i = 0; i + 1 < Q.size(); i++) { const Row &p = Q[i], &q = Q[i + 1]; quad("road", p.out, q.out, q.foot, p.foot); quad("curb", p.top, q.top, q.back, p.back); quad(J.behind, p.walk, q.walk, q.in, p.in);
            const vec3 x{N[i].x * .07f, N[i].y * .07f, 0}, y{N[i + 1].x * .07f, N[i + 1].y * .07f, 0}; quad("road", low(p.out - x), low(q.out - y), low(q.out + y), low(p.out + x)); quad(J.behind, low(p.in - x), low(q.in - y), low(q.in + y), low(p.in + x));      // no sky through the hairlines along the rims
            if (way > 0) F.insert(F.end(), {p.foot, q.foot, q.top, p.top}); else F.insert(F.end(), {q.foot, p.foot, p.top, q.top}); }      // the pavement on the left on the way
        done++;
    }
    fprintf(stderr, "kerb joins: %d of %zu\n", done, sizeof JOINS / sizeof *JOINS);
}
// Beside the music school on Claremont Avenue the forecourt met the pavement in spikes, triangle by triangle: here in one straight line, in the flight of the house's front
void forecourts(World& w) {
    { const float X = -163.1f; std::vector<SurfTri> to[2]; for (int s : {0, 1}) { auto& S = w.ground[s ? "sidewalk" : "yard"]; std::vector<SurfTri> keep; for (auto& t : S) { const float y = (t.a.y + t.b.y + t.c.y) / 3, lo = std::min({t.a.x, t.b.x, t.c.x}), hi = std::max({t.a.x, t.b.x, t.c.x}); if (y < 396 || y > 453.9f || lo < -174 || hi > -155 || (s ? lo > X - .001f : hi < X + .001f)) { keep.push_back(t); continue; }
            const vec3 v[3] = {t.a, t.b, t.c}; for (int west : {0, 1}) { Poly p; for (int k = 0; k < 3; k++) { const vec3 a = v[k], b = v[(k + 1) % 3]; const float da = west ? X - a.x : a.x - X, db = west ? X - b.x : b.x - X; if (da >= 0) p.push_back(a); if ((da > 0 && db < 0) || (da < 0 && db > 0)) p.push_back(a + (b - a) * (da / (da - db))); } for (size_t k = 1; k + 1 < p.size(); k++) { SurfTri q = t; q.a = p[0]; q.b = p[k]; q.c = p[k + 1]; if (length(cross(q.b - q.a, q.c - q.a)) > 1e-6f) (west == 1 - s ? keep : to[1 - s]).push_back(q); } } }
            S.swap(keep); } for (int s : {0, 1}) { auto& S = w.ground[s ? "sidewalk" : "yard"]; S.insert(S.end(), to[s].begin(), to[s].end()); } }
}
