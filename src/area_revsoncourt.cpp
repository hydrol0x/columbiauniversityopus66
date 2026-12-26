// Revson Plaza before the School of International Affairs: the sunken court with its garden lounge, the raised lawn, and the lane that lies two metres lower beside
// Casa Italiana. Measured with cameras solved on the building behind (drone 278 and 282, tour 1098 to 1112, walk with children 1942), in the city's lidar and in the aerial.
// The floor of the lane (46.46) comes from three things in one picture: the foot of its end wall, Casa's window axes and the lidar on the ivy of its beds.
#include "campus.h"
#include "seasons.h"
#include "masonry.h"
#include "railkit.h"
#include "revson_tubs.h"
void plantRow(World& w, const char* species, vec2 a, vec2 b, float wd, float h, Tint t = {}, float z = -1e9f);      // area_shrubs.cpp
void stairFlight(MeshBuilder& b, float x0, float y0, float x1, float y1, char d, float a0, float a1, float b0, float b1, Mat m, float rise);
namespace {
const float D = 48.4f, LF = 46.46f, CF = 43.1f;                                   // plaza, lane, floor of the court
const float LX = 168.30f, LN = 23.30f, LS_ = -14.40f;                             // lane: face of its long wall, of the wall at its head, of the wall under the plaza's edge
const float X0 = 181.1f, X1 = 199.0f, Y0 = -2.0f, Y1 = 11.6f, SOF = 46.95f, LIP = 48.56f, GD = .60f, RIM = 1.28f, RIMN = 1.55f;      // court: faces of its rim, soffit, top of the rim, how far the glass stands back, width of the planting (wider on the north side, 866 to 872)
const float WX = 175.95f, EX = 203.10f, NY = -9.40f, SY = -17.95f, TR = .45f, RS = .295f;      // raised lawn: first risers, face of the wall in its back, tread, rise
const Tint CON{246, 243, 238}, LOW{255, 253, 250}, WALL{212, 203, 214}, FOOT{240, 231, 242}, DJ{120, 116, 110}, PINK{206, 189, 176}, STEP{124, 112, 105}, BZ{60, 54, 50}, BLACK{26, 27, 30};
void ground(World& w, const char* s, float x0, float y0, float x1, float y1, float z) { auto& g = w.ground[s]; const float M = 12; const int n = std::max(1, int(std::ceil((y1 - y0) / M))); for (int k = 0; k < n; k++) { const float a = mixf(y0, y1, float(k) / n), b = mixf(y0, y1, float(k + 1) / n); g.push_back({{x0, a, z}, {x1, a, z}, {x1, b, z}}); g.push_back({{x0, a, z}, {x1, b, z}, {x0, b, z}}); } }
// ---- the two planted islands of the lane: three tiers of the same outline, a prow at either end and a bay cut out of every corner ----
struct Plan { float y0, ya, yb, y1, hw, he, R; };                                  // prow, front and back of the wings, tail; half widths of prow and wings; radius of the bays
Plan grow(const Plan& p, float d) { return {p.y0 - d, p.ya - d, p.yb + d, p.y1 + d, p.hw + d, p.he + d, p.R}; }      // the next tier down: the same bays, moved outwards
Plan inset(const Plan& p, float d) { Plan q = grow(p, -d); q.R += d; return q; }
const int ARC = 16;
std::vector<vec2> chain(const Plan& p, bool top) {                                 // half of the outline, from the middle to the side: x is the distance from the axis
    std::vector<vec2> c{{p.hw, top ? p.y1 : p.y0}}; const float s = top ? 1.f : -1.f, e = top ? p.yb : p.ya; for (int k = 0; k <= ARC; k++) { const float a = PI / 2 * k / ARC; c.push_back({p.hw + p.R - p.R * std::cos(a), e + s * (p.R - p.R * std::sin(a))}); } c.push_back({p.he, e}); return c;
}
std::vector<vec2> ring(const Plan& p, float cx) {
    std::vector<vec2> o; auto a = chain(p, false), b = chain(p, true); for (size_t k = a.size(); k--;) o.push_back({cx - a[k].x, a[k].y}); for (auto& q : a) o.push_back({cx + q.x, q.y}); for (size_t k = b.size(); k--;) o.push_back({cx + b[k].x, b[k].y}); for (auto& q : b) o.push_back({cx - q.x, q.y}); return o;
}
struct Island { float cx; Plan p; };
const Island ISLE[2] = {{164.20f, {-7.55f, -5.75f, -2.40f, -.65f, .68f, 1.80f, 1.08f}}, {164.30f, {9.95f, 11.65f, 14.75f, 16.45f, .70f, 1.82f, 1.08f}}};
const Tint REST{196, 186, 174};
const float TIER = .335f, GO = .40f, COPING = .29f;
void bedSoil(World& w, const Island& s) {
    const Plan q = inset(s.p, COPING - .03f); auto a = chain(q, false), b = chain(q, true); const float z = LF + 3 * TIER - .026f; auto& g = w.ground["ivy"]; auto Q = [&](vec3 p0, vec3 p1, vec3 p2, vec3 p3) { g.push_back({p0, p1, p2}); g.push_back({p0, p2, p3}); };
    Q({s.cx - a[0].x, a[0].y, z}, {s.cx + a[0].x, a[0].y, z}, {s.cx + b[0].x, b[0].y, z}, {s.cx - b[0].x, b[0].y, z});
    for (size_t k = 1; k + 1 < a.size(); k++) for (int e = 0; e < 2; e++) { const float S = e ? -1.f : 1.f; vec3 p[4] = {{s.cx + S * a[k].x, a[k].y, z}, {s.cx + S * a[k + 1].x, a[k + 1].y, z}, {s.cx + S * b[k + 1].x, b[k + 1].y, z}, {s.cx + S * b[k].x, b[k].y, z}}; if (e) std::swap(p[0], p[1]), std::swap(p[2], p[3]); Q(p[0], p[1], p[2], p[3]); }
}
void island(World& w, const Island& s) {
    // Blocks as a mason sets them: the arris eased by 16 mm, joints open by a few millimetres, the tone running from the bleached nosing over the worn middle to the grime that rain leaves where a tread meets the next riser;
    // the foot of each riser dark with splashes, thin runs below the joints, a breath of green in the hollows that lie in shade.
    auto& m = w.st; m.frame({0, 0, 0}); Rng g(uint64_t(s.cx * 100) + uint64_t(s.p.y0 + 50)); const float R = .016f;
    auto dull = [](Tint t, float k, float green) { auto c = [](float v) { return uint8_t(clampf(v, 0, 255)); }; return Tint{c(t.r * k * (1 - .10f * green)), c(t.g * k), c(t.b * k * (1 - .14f * green))}; };
    auto grime = [](vec3 p, float a) { return .5f * noise2(p.x * 1.9f + 3, p.y * 1.9f + a) + .5f * noise2(p.x * 7.1f + a, p.y * 7.1f + p.z * 5); };
    auto set = [&](size_t v0, int c, Tint t) { auto& v = m.v[v0 + size_t(c)]; v.c[0] = t.r; v.c[1] = t.g; v.c[2] = t.b; };
    // a tread from ring to ring; k: tone at either ring
    auto flat = [&](const std::vector<vec2>& o, const std::vector<vec2>& i, float zo, float zi, Mat t, Tint c, float amt, float ko, float ki) { for (size_t k = 0; k < o.size(); k++) { const size_t q = (k + 1) % o.size(); const float L = length(o[q] - o[k]); const int n = std::max(1, int(L / .34f + .5f)), bl = std::max(1, int(L / 1.35f + .5f)); const uint32_t h = uint32_t(int(zo * 100) * 131 + int(k) * 17 + int(s.cx * 10)); for (int j = 0; j < n; j++) { const float u = float(j) / n, v = float(j + 1) / n; const Tint b = mas::vary(c, h + uint32_t(L > .5f ? j * bl / n : 5), amt); const vec3 A{o[k].x + (o[q].x - o[k].x) * u, o[k].y + (o[q].y - o[k].y) * u, zo}, B{o[k].x + (o[q].x - o[k].x) * v, o[k].y + (o[q].y - o[k].y) * v, zo}, C{i[k].x + (i[q].x - i[k].x) * v, i[k].y + (i[q].y - i[k].y) * v, zi}, E{i[k].x + (i[q].x - i[k].x) * u, i[k].y + (i[q].y - i[k].y) * u, zi};
            const size_t v0 = m.v.size(); m.quad(A, B, C, E, t); auto T = [&](vec3 p, float kk) { const float d = grime(p, 11), wet = smoothstep(.45f, .75f, d); return dull(b, kk * (1.03f - .13f * d), (kk < .8f ? .9f : .25f) * wet); }; set(v0, 0, T(A, ko)); set(v0, 1, T(B, ko)); set(v0, 2, T(C, ki)); set(v0, 3, T(E, ki)); } } };
    for (int t = 0; t < 3; t++) {                                                 // t = 0 the uppermost
        const Plan p = grow(s.p, GO * t); const auto o = ring(p, s.cx); const float z1 = LF + TIER * (3 - t), z0 = z1 - TIER - .02f; float run = 0; Tint base = PINK;
        const float zr[6] = {z0, z0 + .05f, z0 + .10f, z0 + .19f, z1 - .06f, z1 - R}, kr[6] = {.62f, .76f, .89f, .98f, 1.02f, 1.05f};
        for (size_t k = 0; k < o.size(); k++) { const vec2 a = o[k], b = o[(k + 1) % o.size()], d = b - a; const float L = length(d); if (L < .01f) continue; m.frame({a.x, a.y, 0}, std::atan2(d.y, d.x)); const int n = std::max(1, int(L / 1.35f + .5f)); for (int j = 0; j < n; j++) { const float u0 = L * j / n, u1 = L * (j + 1) / n; if (L > .5f && !j) run = L / n * .5f; const bool jointHere = L > .5f ? j > 0 : run > 1.1f; if (jointHere || !k) base = mas::vary(PINK, uint32_t(g.i(1 << 20)), .030f);      // a stone keeps its tone round the corner and through the bay; joints never on an arris
                const int cuts = std::max(1, int((u1 - u0) / .22f + .5f)); auto T = [&](float u, int r) { const vec3 q = m.xf({u, 0, zr[r]}); const float d = grime(q, 40), drip = smoothstep(.60f, .85f, noise2((q.x + q.y * 1.3f) * 6.5f, 3)) * smoothstep(z0 + .02f, z1, zr[r]) * .16f, near = std::exp(-std::min(u - u0, u1 - u) * 16) * (jointHere ? .10f : 0.f); return dull(base, kr[r] * (1.04f - .16f * d) - drip - near, r < 3 ? .45f * smoothstep(.4f, .7f, d) : .08f); };
                for (int e = 0; e < cuts; e++) { const float x0 = mixf(u0, u1, float(e) / cuts), x1 = mixf(u0, u1, (e + 1.f) / cuts); for (int r = 0; r < 5; r++) { const size_t v0 = m.v.size(); m.quad({x0, 0, zr[r]}, {x1, 0, zr[r]}, {x1, 0, zr[r + 1]}, {x0, 0, zr[r + 1]}, M_GRANITE_PALE); set(v0, 0, T(x0, r)); set(v0, 1, T(x1, r)); set(v0, 2, T(x1, r + 1)); set(v0, 3, T(x0, r + 1)); }
                    m.tint = dull(base, 1.07f, 0); const float c = R * .2929f; m.quad({x0, 0, z1 - R}, {x1, 0, z1 - R}, {x1, c, z1 - c}, {x0, c, z1 - c}, M_GRANITE_PALE); m.quad({x0, c, z1 - c}, {x1, c, z1 - c}, {x1, R, z1}, {x0, R, z1}, M_GRANITE_PALE); }
                if (jointHere) { m.tint = {74, 70, 64}; m.quad({u0 - .004f, -.002f, z0}, {u0 + .004f, -.002f, z0}, {u0 + .004f, -.002f, z1 - .006f}, {u0 - .004f, -.002f, z1 - .006f}, M_CONCRETE); m.quad({u0 - .003f, .010f, z1 + .0012f}, {u0 + .003f, .010f, z1 + .0012f}, {u0 + .003f, COPING - .01f, z1 + .0012f}, {u0 - .003f, COPING - .01f, z1 + .0012f}, M_CONCRETE); run = 0; } run += u1 - u0; } }
        m.frame({0, 0, 0}); m.tint = {}; const auto e = ring(inset(p, R), s.cx), n1 = ring(inset(p, .10f), s.cx), i = ring(inset(p, COPING), s.cx); flat(e, n1, z1, z1, M_GRANITE_PALE, PINK, .035f, 1.07f, 1.f);
        if (t) { flat(n1, i, z1, z1, M_GRANITE_PALE, PINK, .035f, 1.f, .90f); const auto u = ring(grow(s.p, GO * (t - 1)), s.cx), n2 = ring(grow(s.p, GO * (t - 1) + .045f), s.cx); flat(i, n2, z1 - .001f, z1 - .001f, M_GRANITE_PALE, REST, .02f, .97f, .84f); flat(n2, u, z1 - .001f, z1 + .004f, M_GRANITE_PALE, REST, .02f, .84f, .62f); }      // the coping of each tier is granite, the rest of the seat concrete, drawn with the same grain so that rain darkens both alike
        else { flat(n1, i, z1, z1, M_GRANITE_PALE, PINK, .035f, 1.f, .94f); for (size_t k = 0; k < i.size(); k++) { const vec2 a = i[(k + 1) % i.size()], b = i[k]; m.tint = dull(PINK, .8f, .6f); m.quad({a.x, a.y, z1 - .10f}, {b.x, b.y, z1 - .10f}, {b.x, b.y, z1}, {a.x, a.y, z1}, M_GRANITE_PALE); } }
    }
    const auto o = ring(grow(s.p, GO * 2 + .32f), s.cx), c = ring(grow(s.p, GO * 2 + .05f), s.cx), i = ring(grow(s.p, GO * 2), s.cx); flat(o, c, LF + .012f, LF + .012f, M_SLAB, {200, 194, 190}, .03f, .94f, .76f); flat(c, i, LF + .012f, LF + .016f, M_SLAB, {200, 194, 190}, .03f, .76f, .44f); m.tint = {};
}
float quietSeed(Rng& g) { auto h = [](float p) { auto fr = [](float x) { return x - std::floor(x); }; p = fr(p * .1031f); p *= p + 33.33f; p *= p + p; return fr(p); }; for (int k = 0; k < 400; k++) { const float s = g.f(), e = s * 911 + 1; if (h(e * 2.17f) >= .56f && h(e * 1.93f) < .55f) return s; } return g.f(); }      // a window without blind or lamps (shadeGlass in facade.glsl)
// ---- a long wall of poured concrete: x to the right seen from the front, y into the wall ----
struct Side {
    MeshBuilder& m; float L; Side(World& w, vec2 a, vec2 b) : m(w.st), L(length(b - a)) { m.frame({a.x, a.y, 0}, std::atan2(b.y - a.y, b.x - a.x)); }
    ~Side() { m.frame({0, 0, 0}); m.tint = {}; }
    void face(float a, float b, float z0, float z1, float y, Tint t, float wet = 0, Mat mt = M_PRECAST) {      // broad faces in cells whose corners take their own tone: clouds of the pour, runs that hang from the top, splashes along the foot
        m.tint = t; const size_t v0 = m.v.size(); if (mt != M_PRECAST || b - a < 1 || z1 - z0 < .4f) { m.quad({a, y, z0}, {b, y, z0}, {b, y, z1}, {a, y, z1}, mt); if (wet > 0) mas::rain(m, v0, wet); return; }
        const int n = std::max(1, int((b - a) / .30f + .5f)), k = std::max(2, int((z1 - z0) / .22f + .5f)); const bool low = z0 < LF + .05f; for (int i = 0; i < n; i++) for (int j = 0; j < k; j++) m.quad({mixf(a, b, float(i) / n), y, mixf(z0, z1, float(j) / k)}, {mixf(a, b, (i + 1.f) / n), y, mixf(z0, z1, float(j) / k)}, {mixf(a, b, (i + 1.f) / n), y, mixf(z0, z1, (j + 1.f) / k)}, {mixf(a, b, float(i) / n), y, mixf(z0, z1, (j + 1.f) / k)}, mt);
        for (size_t q = v0; q < m.v.size(); q++) { auto& v = m.v[q]; const float u = v.p.x * .8f + v.p.y, h = (v.p.z - z0) / (z1 - z0), cloud = .6f * noise2(u * .7f + 4, v.p.z * 1.1f) + .4f * noise2(u * 2.9f, v.p.z * 2.3f + 9), run = smoothstep(.58f, .84f, noise2(u * 3.7f + 50, v.p.z * .35f)) * smoothstep(.1f, 1.f, h), foot = low ? std::exp(-(v.p.z - z0) * 9) : 0, f = 1.04f - .13f * cloud - .17f * run - .34f * foot * (.6f + .4f * cloud), green = .25f * foot + .10f * run; v.c[0] = uint8_t(clampf(v.c[0] * f * (1 - .08f * green), 0, 255)); v.c[1] = uint8_t(clampf(v.c[1] * f, 0, 255)); v.c[2] = uint8_t(clampf(v.c[2] * f * (1 - .14f * green), 0, 255)); }
        if (wet > 0) mas::rain(m, v0, wet); }
    void top(float a, float b, float y0, float y1, float z, Tint t, Mat mt = M_PRECAST) { m.tint = t; m.quad({a, y0, z}, {b, y0, z}, {b, y1, z}, {a, y1, z}, mt); }
    void under(float a, float b, float y0, float y1, float z, Tint t, Mat mt = M_PRECAST) { m.tint = t; m.quad({a, y1, z}, {b, y1, z}, {b, y0, z}, {a, y0, z}, mt); }
    void vj(float x, float z0, float z1, float y, float h = .006f) { face(x - h, x + h, z0, z1, y - .003f, DJ); }
    void hj(float a, float b, float z, float y, float h = .006f) { face(a, b, z - h, z + h, y - .003f, DJ); }
    void hang(float a, float b, float z0, float z1, float y, float w) { m.tint = {118, 122, 96}; m.quad({a, y - .002f, z0}, {a + w * .4f, y - .002f, z0}, {b, y - .002f, z1}, {a, y - .002f, z1}, M_CONCRETE); }
};
// ---- the lane -------------------------------------------------------------------------------
void lane(World& w) {
    auto& m = w.st;
    { Side f(w, {LX, LN}, {LX, LS_}); const float J = 6.02f; int n = 0;             // upper part of the wall flush, the footing below it a little back and paler
        for (float a = 0; a < f.L; a += J, n++) { const float b = std::min(f.L, a + J); const Tint t = mas::vary(WALL, uint32_t(n * 77 + 5), .05f); f.face(a, b, 47.14f, 48.42f, 0, t, 48.9f); f.face(a, b, LF - .02f, 47.14f, -.03f, mas::vary(FOOT, uint32_t(n * 31 + 9), .04f)); if (n) { f.vj(a, 47.14f, 48.42f, 0); f.vj(a, LF, 47.14f, -.03f); } }
        f.top(0, f.L, -.03f, 0, 47.14f, {198, 188, 176}, M_PRECAST); f.hj(0, f.L, 48.285f, 0, .005f); f.top(0, f.L, 0, .14f, 48.42f, WALL);
        m.tint = {64, 66, 68}; const float c = LN + 3.9f; m.box({c - .11f, -.10f, 46.93f}, {c + .11f, 0, 47.09f}, M_SASH, 8); m.tube({{c, -.05f, 47.09f}, {c, -.05f, 47.30f}, {c - .02f, -.042f, 47.345f}, {c - .07f, -.03f, 47.365f}, {c - 2.14f, -.03f, 47.37f}, {c - 2.19f, -.024f, 47.37f}, {c - 2.215f, .03f, 47.37f}}, .014f, 8, M_SASH); for (float u : {.35f, 1.15f, 1.95f}) m.box({c - u - .012f, -.05f, 47.345f}, {c - u + .012f, .002f, 47.392f}, M_SASH, 8); m.cyl({c - 2.215f, -.012f, 47.37f}, {c - 2.215f, .002f, 47.37f}, .03f, .03f, 12, M_SASH); }      // the conduit is clipped to the wall and goes into it
    { Side f(w, {161.32f, LN}, {LX, LN}); f.face(0, f.L, LF - .02f, 48.36f, 0, WALL, 48.8f); f.vj(f.L / 2, LF, 48.36f, 0); f.face(0, f.L, 48.36f, 48.46f, -.04f, FOOT); f.under(0, f.L, -.04f, 0, 48.36f, FOOT); f.top(0, f.L, -.04f, .30f, 48.46f, FOOT); }
    { Side f(w, {LX, LS_}, {158.4f, LS_}); f.face(0, f.L, LF - .02f, 48.40f, 0, WALL, 48.8f); f.vj(f.L / 2, LF, 48.4f, 0); f.top(0, f.L, -.02f, .34f, 48.44f, {222, 214, 204}, M_GRANITE_PALE); f.face(0, f.L, 48.38f, 48.44f, -.02f, {222, 214, 204}, 0, M_GRANITE_PALE); }
    // the stair down from the plaza, its cheek and the wall beside its head
    m.tint = {150, 146, 138}; stairFlight(m, 158.4f, LS_ + .05f, 162.4f, -12.60f, 'W', LF, LF, D, D, M_GRANITE_PALE, .163f); m.frame({0, 0, 0}); m.tint = WALL; m.poly({{158.4f, -12.596f, LF}, {158.4f, -12.596f, D}, {162.4f, -12.596f, LF}}, M_PRECAST);
    { Side f(w, {158.4f, -12.60f}, {158.4f, -10.3f}); f.face(0, f.L, LF, 48.42f, 0, WALL, 48.8f); f.top(0, f.L, 0, .3f, 48.42f, WALL); }
    // the area before Casa's front, west of its door: older and deeper
    m.tint = WALL; m.box({158.10f, -14.5f, 44.9f}, {158.4f, -10.3f, D + .02f}, M_PRECAST, 2 | 16); m.box({153.8f, -14.5f, 44.9f}, {154.2f, -10.3f, D + .02f}, M_PRECAST, 16); m.box({149, -14.7f, 44.9f}, {153.9f, -14.4f, D + .10f}, M_PRECAST, 16); m.tint = {};
    for (auto& s : ISLE) { island(w, s); w.lights.push_back({{s.cx + 1.6f, .5f * (s.p.y0 + s.p.y1) - 3.2f, LF + 2.6f}, 8, {1.f, .80f, .56f}, 34, 0, 5}); w.lights.push_back({{s.cx + 1.6f, .5f * (s.p.y0 + s.p.y1) + 3.2f, LF + 2.6f}, 8, {1.f, .80f, .56f}, 34, 0, 5}); }      // what the long pale wall throws back of the lanterns' light
    // pots with clipped cones beside the wall, round balls behind the northern island, a white bench
    for (vec3 q : {vec3{167.05f, 1.55f, .38f}, vec3{167.0f, 7.2f, .34f}}) { m.tint = {168, 160, 156}; const float r = q.z; m.lathe({{r * .66f, 0}, {r * .92f, .42f}, {r, .43f}, {r, .52f}, {r * .88f, .52f}, {r * .84f, .47f}, {0, .47f}}, 20, {q.x, q.y, LF}, M_PRECAST); }
    for (vec2 q : {vec2{162.6f, 19.9f}, vec2{164.6f, 20.4f}, vec2{166.3f, 20.0f}}) { m.tint = {150, 118, 104}; m.lathe({{.20f, 0}, {.27f, .34f}, {.30f, .35f}, {.30f, .42f}, {.26f, .42f}, {.25f, .38f}, {0, .38f}}, 18, {q.x, q.y, LF}, M_TERRACOTTA); }
    m.tint = {178, 173, 165}; m.box({166.95f, 4.6f, LF + .38f}, {167.4f, 6.1f, LF + .46f}, M_GRANITE_PALE); for (float y : {4.82f, 5.68f}) m.box({167.02f, y, LF}, {167.33f, y + .2f, LF + .38f}, M_GRANITE_PALE, 48); m.tint = {};
}
// ---- the court ------------------------------------------------------------------------------
void railing(World& w, const std::vector<vec2>& p, float z, float H) {              // flat bar on square posts with a second bar at the foot (1098, drone 282)
    auto& m = w.st; for (size_t k = 0; k + 1 < p.size(); k++) { const vec2 a = p[k], d = p[k + 1] - a; const float L = length(d); m.frame({a.x, a.y, z}, std::atan2(d.y, d.x)); m.tint = {74, 67, 63}; { const float c = .085f, q = .018f; const vec2 P[] = {{-c, H - .042f}, {-c, H - q}, {-c + q, H}, {c - q, H}, {c, H - q}, {c, H - .042f}}; for (int i = 0; i < 5; i++) m.quad({L + c, P[i].x, P[i].y}, {-c, P[i].x, P[i].y}, {-c, P[i + 1].x, P[i + 1].y}, {L + c, P[i + 1].x, P[i + 1].y}, M_CONCRETE); m.quad({-c, -c, H - .042f}, {L + c, -c, H - .042f}, {L + c, c, H - .042f}, {-c, c, H - .042f}, M_CONCRETE); }      // a broad board, its brown paint worn to the grain (sept 866 to 872)
        m.tint = {60, 57, 56}; m.box({0, -.022f, .15f}, {L, .022f, .20f}, M_SASH, 3); const int n = std::max(1, int(L / 1.95f + .5f)); for (int i = 0; i < n; i++) m.box({L * i / n - .022f, -.022f, 0}, {L * i / n + .022f, .022f, H - .028f}, M_SASH, 48); } m.frame({0, 0, 0}); m.tint = {};
}
void court(World& w) {
    auto& m = w.st; Rng g(4310); const Tint SOOT{186, 186, 194};      // the rim and its piers are far dirtier than the building: (38,38,37) in the shade where ours stood at (63,61,51) (866, 870)
    struct Q { vec2 a, b; std::vector<float> pier; }; const Q S[4] = {{{X0, Y1}, {X1, Y1}, {186.5f, 192.7f}}, {{X1, Y1}, {X1, Y0}, {4.8f}}, {{X1, Y0}, {X0, Y0}, {192.7f, 186.5f}}, {{X0, Y0}, {X0, Y1}, {4.8f}}};      // north, east, south, west: seen from inside, left to right
    for (int s = 0; s < 4; s++) {
        const bool ns = !(s & 1); const float sg = s == 0 || s == 3 ? 1.f : -1.f; const vec2 a = S[s].a; Side f(w, a, S[s].b); const float L = f.L; auto X = [&](float c) { return sg * (c - (ns ? a.x : a.y)); };
        std::vector<float> e{0}; for (float c : S[s].pier) e.push_back(X(c)); e.push_back(L);
        for (size_t k = 0; k + 1 < e.size(); k++) { const Tint t = mas::vary(SOOT, uint32_t(s * 10 + int(k)), .07f); f.face(e[k], e[k + 1], SOF, LIP, 0, t, LIP + .15f); if (k) f.vj(e[k], SOF, LIP, 0); }
        f.top(0, L, 0, .12f, LIP, CON); m.tint = CON; m.quad({0, .12f, LIP - .12f}, {L, .12f, LIP - .12f}, {L, .12f, LIP}, {0, .12f, LIP}, M_PRECAST);      // the lip; its back is hidden by the ivy
        f.under(-GD, L + GD, 0, GD + .1f, SOF, mas::vary(CON, uint32_t(s + 90), .04f));
        // panes between the piers: three to a bay, a pale panel at their head, a sill of concrete at the foot
        const float zs = CF + .10f, zh = 46.16f, y = GD; std::vector<float> p{-GD}; for (float c : S[s].pier) p.push_back(X(c)); p.push_back(L + GD);
        for (size_t k = 0; k + 1 < p.size(); k++) {
            const float x0 = p[k] + (k ? .31f : 0), x1 = p[k + 1] - (k + 2 < p.size() ? .31f : 0); f.face(x0, x1, CF - .02f, zs, y - .02f, LOW); f.top(x0, x1, y - .02f, y + .14f, zs, LOW); f.face(x0, x1, zh, SOF, y + .06f, {168, 182, 184}, 0, M_PAINT);
            std::vector<float> c; const bool door = s == 0 && k == 1; if (door) c = {x0, 188.63f - X0, 190.37f - X0, x1}; else { const int n = std::max(1, int((x1 - x0) / 1.95f + .5f)); for (int i = 0; i <= n; i++) c.push_back(mixf(x0, x1, float(i) / n)); }
            m.tint = {40, 38, 37}; for (float q : c) m.box({q - .035f, y - .01f, zh - .03f}, {q + .035f, y + .06f, SOF}, M_SASH, 48); m.box({x0, y, zh - .035f}, {x1, y + .06f, zh + .035f}, M_SASH, 3);      // the panels at the head are .8 m high and divided like the panes (870)
            for (size_t i = 0; i + 1 < c.size(); i++) { const bool d = door && i == 1; const float u = (c[i] + c[i + 1]) / 2, z0 = d ? CF + .02f : zs; const vec3 q = m.xf({u, y, (z0 + zh) / 2}); const char* n = d ? "si_door" : "si_tall"; w.put(n, q, m.yaw, (c[i + 1] - c[i]) / 2, (zh - z0) / 2, BZ, 1, quietSeed(g)); }
        }
        for (float c : S[s].pier) { const float x = X(c); m.tint = mas::vary(SOOT, uint32_t(int(c * 7) + s), .05f); size_t v0 = m.v.size(); m.box({x - .31f, .04f, CF - .02f}, {x + .31f, GD + .1f, SOF}, M_PRECAST, 8 | 48); mas::rain(m, v0, SOF + 1.5f); }
    }
    for (float x : {X0 - .30f, X1 + .30f}) for (float y : {Y0 - .30f, Y1 + .30f}) { m.frame({0, 0, 0}); m.tint = SOOT; m.box({x - .3f, y - .3f, CF - .02f}, {x + .3f, y + .3f, SOF}, M_PRECAST, 48); }
    // garden: beds along the west and east sides, a round one in the middle within a step, eight stone seats turned towards it
    const Tint SE{216, 208, 202}; for (vec2 q : {vec2{181.4f, 182.9f}, vec2{196.4f, 197.9f}}) { m.frame({0, 0, 0}); m.tint = CON; const float a = Y0 + .5f, b = Y1 - .6f, t = .12f, z = 43.85f; m.box({q.x, a, CF - .02f}, {q.x + t, b, z}, M_PRECAST, 16); m.box({q.y - t, a, CF - .02f}, {q.y, b, z}, M_PRECAST, 16); m.box({q.x + t, a, CF - .02f}, {q.y - t, a + t, z}, M_PRECAST, 19); m.box({q.x + t, b - t, CF - .02f}, {q.y - t, b, z}, M_PRECAST, 19); }
    const vec3 C{189.9f, 4.7f, CF}; m.tint = SE; m.lathe({{2.62f, -.02f}, {2.62f, .33f}, {2.59f, .36f}, {2.02f, .36f}, {2.02f, .96f}, {1.98f, 1.0f}, {1.80f, 1.0f}, {1.80f, .85f}}, 48, C, M_PRECAST);
    for (int k = 0; k < 8; k++) { const float a0 = k * PI / 4 - .195f, r0 = 3.6f, r1 = 5.0f, z = .42f; m.frame(C); m.tint = mas::vary(SE, uint32_t(k * 91 + 3), .05f); auto V = [&](float a, float r, float h) { return vec3{r * std::cos(a), r * std::sin(a), h}; }; const int n = 4; for (int i = 0; i < n; i++) { const float a = a0 + .39f * i / n, b = a0 + .39f * (i + 1) / n; m.quad(V(a, r0, z), V(a, r1, z), V(b, r1, z), V(b, r0, z), M_GRANITE_PALE); m.quad(V(b, r0, -.02f), V(a, r0, -.02f), V(a, r0, z), V(b, r0, z), M_GRANITE_PALE); m.quad(V(a, r1, -.02f), V(b, r1, -.02f), V(b, r1, z), V(a, r1, z), M_GRANITE_PALE); } const float b = a0 + .39f; m.quad(V(a0, r0, -.02f), V(a0, r1, -.02f), V(a0, r1, z), V(a0, r0, z), M_GRANITE_PALE); m.quad(V(b, r1, -.02f), V(b, r0, -.02f), V(b, r0, z), V(b, r1, z), M_GRANITE_PALE); }
    m.frame({188.3f, 8.6f, CF}); m.tint = BLACK; m.cyl({0, 0, 0}, {0, 0, .82f}, .045f, .045f, 10, M_SASH, false); m.lathe({{.11f, 0}, {.11f, .02f}, {.05f, .05f}}, 12, {0, 0, 0}, M_SASH); m.tint = {}; m.lathe({{.07f, .82f}, {.07f, 1.04f}}, 12, {0, 0, 0}, M_LAMPGLOW); m.tint = BLACK; m.lathe({{.09f, 1.04f}, {.09f, 1.07f}, {0, 1.09f}}, 12, {0, 0, 0}, M_SASH); m.frame({0, 0, 0}); m.tint = {}; w.lights.push_back({{188.3f, 8.6f, CF + .95f}, 7, {1.f, .84f, .62f}, 500});
    // the kerb round the planting and the rail on it; on the north the rail stands on the pavement, half a metre from the kerb
    { const float a = X0 - RIM, b = X1 + RIM, c = Y0 - RIM, d = Y1 + RIMN, z = D + .165f /* a flat pale stone 18 cm wide, the ivy level with it (866, 870) */; m.tint = {218, 212, 202}; m.sweep({{a - .18f, c - .18f}, {b + .18f, c - .18f}, {b + .18f, d + .18f}, {a - .18f, d + .18f}}, true, {{0, D - .02f}, {0, z - .012f}, {-.012f, z}, {-.18f, z}, {-.18f, z - .1f}}, 0, M_PRECAST); m.tint = {}; const float e = .09f, n = d + .50f; railing(w, {{a - e, n}, {a - e, c - e}, {b + e, c - e}, {b + e, n}}, z, .755f); railing(w, {{b + e, n}, {a - e, n}}, D, .92f); }
}
// ---- the raised lawn ------------------------------------------------------------------------
void lawn(World& w) {
    auto& m = w.st; m.frame({0, 0, 0}); std::vector<Prof> p{{.42f, D + .006f}, {0, D + .006f}}; for (int k = 0; k < 3; k++) { const float o = -TR * k, z = D + RS * (k + 1); p.push_back({o, z - RS - .01f}); p.push_back({o, z - .018f}); p.push_back({o - .018f, z}); if (k < 2) p.push_back({o - TR, z}); } p.push_back({-2 * TR - .50f, D + 3 * RS}); p.push_back({-2 * TR - .50f, D + 3 * RS - .10f});
    m.tint = STEP; m.sweep({{EX, SY}, {EX, NY}, {WX, NY}, {WX, SY}}, false, p, 0, M_GRANITE_PALE);
    // upright joints of the risers, long stones as in 1100
    for (int s = 0; s < 3; s++) for (int k = 0; k < 3; k++) { const float o = TR * k; const vec2 a = s == 0 ? vec2{EX - o, SY} : s == 1 ? vec2{EX - o, NY - o} : vec2{WX + o, NY - o}, b = s == 0 ? vec2{EX - o, NY - o} : s == 1 ? vec2{WX + o, NY - o} : vec2{WX + o, SY}; Side f(w, a, b); const int n = int(f.L / 1.52f); for (int i = 1; i < n; i++) f.vj(f.L * i / n + (k & 1 ? .35f : 0), D + RS * k, D + RS * (k + 1) - .02f, 0, .004f); }
    // the wall in its back: slabs of dark brown granite under a coping hardly paler, grey at its ends (kid 1950, 1968)
    const float T = D + 1.36f, B = SY - .52f; { Side f(w, {WX - .05f, B}, {EX + .05f, B}); const int n = 32; for (int k = 0; k < n; k++) { const float a = .40f + (f.L - .8f) * k / n, b = .40f + (f.L - .8f) * (k + 1) / n; f.face(a, b, D - .02f, T - .10f, .02f, mas::vary({104, 92, 87}, uint32_t(k * 37 + 11), .06f), T + .4f, M_GRANITE_PALE); if (k) f.vj(a, D, T - .10f, .02f, .0035f); } }
    m.frame({0, 0, 0}); for (float x : {WX - .05f, EX - .35f}) { m.tint = {188, 184, 182}; m.box({x, B, D - .02f}, {x + .40f, SY, T - .10f}, M_GRANITE_PALE, 48); } m.tint = {176, 164, 158}; m.quad({EX - .35f, SY, D + .8f}, {WX + .35f, SY, D + .8f}, {WX + .35f, SY, T - .1f}, {EX - .35f, SY, T - .1f}, M_GRANITE_PALE);
    m.tint = {214, 206, 198}; const int n = 18; for (int k = 0; k < n; k++) { const float a = WX - .08f + (EX - WX + .16f) * k / n, b = WX - .08f + (EX - WX + .16f) * (k + 1) / n; m.tint = mas::vary({158, 148, 141}, uint32_t(k * 53 + 1), .04f); m.box({a + .002f, B - .03f, T - .10f}, {b - .002f, SY + .03f, T}, M_GRANITE_PALE, 16); }
    for (int k = 0; k < 13; k++) { const float a = WX - .1f + 2.1f * k; m.tint = mas::vary({142, 137, 134}, uint32_t(k * 29 + 4), .06f); m.quad({a + .004f, B - .62f, D + .004f}, {std::min(a + 2.1f, EX + .1f) - .004f, B - .62f, D + .004f}, {std::min(a + 2.1f, EX + .1f) - .004f, B + .03f, D + .004f}, {a + .004f, B + .03f, D + .004f}, M_GRANITE_PALE); }
    // along the foot of its seats lies the flush strip that the sweep above begins with, here with its cross joints; before it on the north side a row of slate-blue units on end (autumn film, 956, 960)
    { const float y0 = NY + .42f, y1 = y0, xa = 175.6f, xe = 203.45f; m.tint = {62, 56, 52}; for (float x = WX + .6f; x < EX; x += 1.75f) m.quad({x, NY + .004f, D + .0095f}, {x + .007f, NY + .004f, D + .0095f}, {x + .007f, y0, D + .0095f}, {x, y0, D + .0095f}, M_CONCRETE);
      m.tint = {46, 45, 45}; m.quad({xa, y1, D + .0025f}, {xe, y1, D + .0025f}, {xe, y0 + .215f, D + .0025f}, {xa, y0 + .215f, D + .0025f}, M_CONCRETE); const int nb = int((xe - xa) / .102f); for (int k = 0; k < nb; k++) { const float a = xa + .102f * k; m.tint = mas::vary(hash2(k, 3) % 7 ? Tint{112, 116, 128} : Tint{128, 119, 115}, uint32_t(k * 17 + 5), .13f); m.quad({a + .003f, y0 + .004f, D + .005f}, {a + .099f, y0 + .004f, D + .005f}, {a + .099f, y0 + .208f, D + .005f}, {a + .003f, y0 + .208f, D + .005f}, M_CONCRETE); } }
    // a folded blade of polished steel on a plinth of grey granite
    { const vec3 o{195.83f, -14.25f, D + 3 * RS}; m.frame(o); m.tint = {150, 150, 152}; m.box({-.62f, -.36f, -.05f}, {.62f, .36f, .44f}, M_GRANITE, 16); m.tint = {214, 214, 216}; m.box({-.58f, -.32f, .44f}, {.58f, .32f, .475f}, M_ALU, 16); m.frame(o); const vec2 q[4] = {{-.45f, .475f}, {-.34f, .475f}, {.86f, 2.26f}, {.37f, 3.55f}}; const float h = .105f; m.tint = {226, 226, 228}; m.poly({{q[0].x, -h, q[0].y}, {q[1].x, -h, q[1].y}, {q[2].x, -h, q[2].y}, {q[3].x, -h, q[3].y}}, M_CHROME); m.poly({{q[3].x, h, q[3].y}, {q[2].x, h, q[2].y}, {q[1].x, h, q[1].y}, {q[0].x, h, q[0].y}}, M_CHROME); for (int k = 1; k < 4; k++) { const vec2 a = q[k], b = q[(k + 1) & 3]; m.quad({a.x, -h, a.y}, {a.x, h, a.y}, {b.x, h, b.y}, {b.x, -h, b.y}, M_ALU); } m.frame({0, 0, 0}); m.tint = {}; }
}
// ---- things that stand about ------------------------------------------------------------------
const vec2 BOWLS[] = {{178.6f, 4.3f}, {201.2f, 4.4f}};
void furnish(World& w) {
    auto& m = w.st; for (auto& q : REVSON_TUBS) w.put("rv_tub", {q.x, q.y, D}, q.deg * PI / 180, 0, 0, {}, 1, .5f);
    for (vec2 q : BOWLS) { m.tint = BLACK; m.lathe({{.26f, 0}, {.42f, .16f}, {.50f, .40f}, {.47f, .62f}, {.46f, .66f}, {.50f, .67f}, {.50f, .70f}, {.43f, .70f}, {.42f, .62f}, {0, .62f}}, 28, {q.x, q.y, D}, M_SASH); } m.tint = {};
    for (vec2 q : {vec2{188.55f, -4.02f}, vec2{189.4f, -4.06f}}) if (w.proto("rv_bin") >= 0) w.put("rv_bin", {q.x, q.y, D}, q.x * 3, 0, 0);
    // the long yew block at the head of the lane grows in a black trough; two benches of pale stone before the hedge (drone 282, walk with children 1942; places after 844 to 848)
    m.tint = {40, 42, 47}; m.box({170.42f, 9.92f, D + .03f}, {170.50f, 17.08f, D + .62f}, M_SASH); m.box({173.30f, 9.92f, D + .03f}, {173.38f, 17.08f, D + .62f}, M_SASH); m.box({170.50f, 9.92f, D + .03f}, {173.30f, 10.0f, D + .62f}, M_SASH, 3); m.box({170.50f, 17.0f, D + .03f}, {173.30f, 17.08f, D + .62f}, M_SASH, 3);
    // panels of dull grey sheet between black posts 1.15 m apart, a pale rail a third of the way up and one at the lip (sept 848, 850, 858)
    { auto run = [&](bool alongX, float at, float out, float a, float b) { auto B = [&](float p, float q, float z0, float z1, float o, Tint t) { m.tint = t; const float u = std::min(at, at + out * o), v = std::max(at, at + out * o); if (alongX) m.box({p, u, D + z0}, {q, v, D + z1}, M_SASH, 16); else m.box({u, p, D + z0}, {v, q, D + z1}, M_SASH, 16); };
        const int n = int((b - a) / 1.15f + .5f); for (int k = 0; k <= n; k++) { const float c = clampf(a + (b - a) * k / n, a + .012f, b - .012f); B(c - .014f, c + .014f, .02f, .61f, .012f, {22, 23, 25}); } B(a, b, .215f, .232f, .010f, {140, 143, 148}); B(a, b, .605f, .622f, .008f, {84, 87, 92}); };
      run(true, 9.92f, -1, 170.42f, 173.38f); run(true, 17.08f, 1, 170.42f, 173.38f); run(false, 173.38f, 1, 9.92f, 17.08f); run(false, 170.42f, -1, 9.92f, 17.08f); } m.tint = {};
    if (w.proto("rv_stonebench") >= 0) { w.put("rv_stonebench", {170.76f, 2.35f, D}, 0, 0, 0, {172, 160, 150}, 1, .3f); w.put("rv_stonebench", {170.86f, 8.55f, D}, 0, 0, 0, {178, 166, 155}, 1, .7f); }
    for (vec2 q : {vec2{174.88f, 5.73f}, vec2{203.57f, 5.5f}, vec2{175.25f, 15.6f}, vec2{190.06f, 15.57f}}) {      // floor drains: a square steel frame of 30 cm with a round slotted grate in it, dull as the brick about it (sept 856, 862, 870, 894)
        m.tint = {118, 118, 112}; m.box({q.x - .152f, q.y - .152f, D - .01f}, {q.x + .152f, q.y + .152f, D + .0035f}, M_IRON, 16); m.tint = {96, 97, 94}; m.lathe({{.132f, .004f}, {0, .0045f}}, 24, {q.x, q.y, D}, M_IRON); m.tint = {20, 20, 20}; m.lathe({{.138f, .0045f}, {.132f, .0045f}}, 24, {q.x, q.y, D}, M_DARK);
        for (int k = -7; k <= 7; k++) { const float y = k * .016f, h = std::sqrt(.122f * .122f - y * y); for (float s : {-1.f, 1.f}) { const float x0 = s > 0 ? .006f : -h, x1 = s > 0 ? h : -.006f; if (x1 > x0) m.quad({q.x + x0, q.y + y - .0045f, D + .0055f}, {q.x + x1, q.y + y - .0045f, D + .0055f}, {q.x + x1, q.y + y + .0045f, D + .0055f}, {q.x + x0, q.y + y + .0045f, D + .0055f}, M_DARK); } } } m.tint = {};
}
void joints(World& w) {      // open seams across the brick, ten metres apart, narrow and filled (drone 278, 282); none on the strip along the lawn (autumn film 956 to 964)
    auto& m = w.st; m.frame({0, 0, 0}); m.tint = {62, 60, 60}; const float h = .008f, z = D + .003f; auto S = [&](float x0, float y0, float x1, float y1) { m.quad({x0, y0, z}, {x1, y0, z}, {x1, y1, z}, {x0, y1, z}, M_CONCRETE); };
    for (vec3 q : {vec3{172.0f, -22.4f, 22.0f}, vec3{181.75f, 13.2f, 16.4f}, vec3{191.8f, -22.4f, -19.2f}, vec3{181.75f, -22.4f, -19.2f}, vec3{201.7f, -22.4f, -19.2f}}) S(q.x - h, q.y, q.x + h, q.z); for (vec3 q : {vec3{170.7f, 179.6f, -2.45f}, vec3{200.6f, 208.4f, -2.45f}, vec3{200.6f, 208.4f, 7.5f}}) S(q.x, q.z - h, q.y, q.z + h); m.tint = {};
}
// before the hedge: a broad flat bar on square posts every 1.55 m, a second bar low down (walk with children 1942: posts at y -11.85, -10.18, -8.73, -7.07, -5.65, -3.97)
void hedgeRail(World& w) {
    rk::Rail r; r.m = M_SASH; r.t = {70, 66, 62}; r.tPost = {88, 82, 76}; r.tTop = {74, 67, 63}; r.mTop = M_CONCRETE; r.tMid = {76, 71, 66}; r.h = .89f; r.top = rk::bar(.092f, .034f, .005f, 2); r.post = rk::bar(.050f, .050f, .005f, 2); r.mid = rk::bar(.030f, .040f, .004f); r.mids = {.225f}; r.bend = .012f; r.foot = 3; r.footR = .058f;
    std::vector<float> at{0, .60f}; for (int k = 1; k <= 24; k++) at.push_back(.60f + 1.53f * k); rk::rail(w, {{168.70f, -14.58f, D}, {169.28f, -14.58f, D}, {169.28f, 22.9f, D}}, r, at);
}
void build(World& w) { joints(w); hedgeRail(w); lane(w); court(w); lawn(w); furnish(w); }
}  // namespace
static Own reg({}, build);
void revsonCourtGround(World& w) {      // from revsonGround (area_revson.cpp), which leaves the holes
    ground(w, "lanebrick", 158.4f, LS_, 161.32f, -10.2f, LF); ground(w, "lanebrick", 161.32f, LS_, LX - .37f, LN, LF); ground(w, "sett", LX - .37f, LS_, LX, LN, LF - .006f);
    for (auto& s : ISLE) bedSoil(w, s); ground(w, "ivy", LX + .14f, LS_ + .34f, 169.20f, LN, D + .02f);
    ground(w, "courtpav", X0 - GD - .02f, Y0 - GD - .02f, X1 + GD + .02f, Y1 + GD + .02f, CF);
    const float z = LIP - .01f, o = RIM + .14f, on = RIMN + .14f, i0 = .015f; ground(w, "ivy", X0 - o, Y0 - o, X0 - i0, Y1 + on, z); ground(w, "ivy", X1 + i0, Y0 - o, X1 + o, Y1 + on, z); ground(w, "ivy", X0 - i0, Y0 - o, X1 + i0, Y0 - i0, z); ground(w, "ivy", X0 - i0, Y1 + i0, X1 + i0, Y1 + on, z);      // the beds run on a hand's breadth under their kerbs (cover.cpp)
    ground(w, "mulch", 170.50f, 10.0f, 173.30f, 17.0f, D + .55f);      // earth in the trough of the yew block
    for (vec2 q : {vec2{181.4f, 182.9f}, vec2{196.4f, 197.9f}}) ground(w, "mulch", q.x + .02f, Y0 + .52f, q.y - .02f, Y1 - .62f, 43.76f);
    { auto& g = w.ground["ivy"]; const vec3 c{189.9f, 4.7f, CF + .92f}; for (int k = 0; k < 24; k++) { const float a = k * PI / 12, b = (k + 1) * PI / 12; g.push_back({c, c + vec3{1.8f * std::cos(a), 1.8f * std::sin(a), 0}, c + vec3{1.8f * std::cos(b), 1.8f * std::sin(b), 0}}); } }
    const float i = 2 * TR + .50f; ground(w, "lawn", WX + i, SY, EX - i, NY - i, D + 3 * RS - .03f);
}
static Tint leaf(Rng& g, Tint t = {250, 252, 250}) { const int v = 205 + g.i(50); return {uint8_t(v * t.r / 255), uint8_t(v * t.g / 255), uint8_t(v * t.b / 255)}; }      // the ivy here is fresher than that of the tubs
static void runners(World& w, vec3 a, vec3 b, float hang, float dens, uint64_t seed, Tint t = {250, 252, 250}) {      // ivyRim of b_planting.cpp in another green
    if (w.proto("rv_run0") < 0) for (const char* n : {"run0", "run1", "run2", "mat0", "mat1"}) {      // the common ivy with the light green leaves it has here (1112)
        const int i = w.proto(std::string("ivy_") + n); if (i < 0) return; Proto P = w.protos[size_t(i)]; P.name = std::string("rv_") + n; for (auto& l : P.lod) for (auto& v : l.v) if (v.ex[1]) { const float f = std::pow(clampf(v.c[1] / 42.f, .4f, 1.8f), .7f); const vec3 c = v.c[0] > v.c[1] ? vec3{104, 92, 60} : vec3{80, 112, 72}; v.c[0] = uint8_t(c.x * f); v.c[1] = uint8_t(c.y * f); v.c[2] = uint8_t(c.z * f); v.ex[0] = 129; /* gbuffer.frag turns what has 128 there into winter brown */ } w.addProto(std::move(P)); }
    Rng g(seed); const float L = length(b - a); const vec3 d = (b - a) * (1 / L); const float yaw = std::atan2(d.y, d.x), ph = g.f() * 40; const char* N[3] = {"rv_run0", "rv_run1", "rv_run2"};
    for (int k = 0; k < int(L * dens); k++) { const float x = g.f() * L, h = .5f + .5f * std::sin(x * 1.9f + ph) * std::sin(x * .77f + ph * 2); if (h < g.range(-.3f, .5f)) continue; w.put(N[g.i(3)], a + d * x + vec3{0, 0, g.range(-.02f, .03f)}, yaw + g.gauss() * .12f, 0, 0, leaf(g, t), clampf(hang / .38f * (.35f + .9f * h) * g.range(.75f, 1.2f), .55f, 1.7f), g.f()); }
}
static Tint dull(Rng& g) { const int v = 118 + g.i(46); return {uint8_t(v * .92f), uint8_t(v), uint8_t(v)}; }      // the darker, older ivy of the tubs (1008, 282)
// ivy in a square black tub (rv_planter) on the ground at p: a thin mat inside, runners over the rim between which its ribs show
void greenTub(World& w, vec3 p, uint64_t seed, vec2 h, float yaw) {      // h: half sides of its rim
    runners(w, p, p + vec3{0, .1f, 0}, .1f, 0, seed); if (w.proto("rv_mat0") < 0) return; const float s = 1.8f * std::min(h.x, h.y), c = std::cos(yaw), e = std::sin(yaw); auto at = [&](float x, float y, float z) { return p + vec3{x * c - y * e, x * e + y * c, z}; };
    Rng g(seed * 31 + 7); for (int k = 0; k < 6; k++) { const float x = g.range(-.6f, .6f) * h.x, y = g.range(-.6f, .6f) * h.y; w.put(g.i(2) ? "rv_mat0" : "rv_mat1", at(x, y, .77f), g.f() * 6.283f, 0, 0, dull(g), g.range(.7f, .95f) * s, g.f()); }
    const float z = .83f; const vec3 q[4] = {at(-h.x, -h.y, z), at(h.x, -h.y, z), at(h.x, h.y, z), at(-h.x, h.y, z)}; for (int k = 0; k < 4; k++) runners(w, q[k], q[(k + 1) & 3], .40f, 15, seed * 7 + uint64_t(k), {126, 136, 134});
}
void greenTub(World& w, vec3 p, uint64_t seed, float s) { greenTub(w, p, seed, {.55f * s, .55f * s}, 0); }
void greenTub(World& w, vec3 p, uint64_t seed) { greenTub(w, p, seed, 1); }
static void fringe(World& w, vec3 a, vec3 b, float step, uint64_t seed, float s0 = .9f, float s1 = 1.2f) {      // low evergreen cover that leans out over an edge, seen from its right: narrow yellow-green leaves (drone 278, 282)
    if (w.proto("rv_fringe0") < 0) for (int q = 0; q < 2; q++) { Proto P; P.name = "rv_fringe" + std::to_string(q); for (int l = 0; l < 3; l++) { Rng g(uint64_t(q) + 2780); MeshBuilder m; const int n = l == 0 ? 120 : l == 1 ? 62 : 26, K = l == 2 ? 2 : 3; for (int k = 0; k < n; k++) {
            const float x = g.range(-.5f, .5f), L = g.range(.17f, .36f), h = g.range(.013f, .021f) * (l == 2 ? 2.1f : l ? 1.4f : 1), yaw = g.gauss() * .45f, up = g.range(.25f, .75f), r = g.f(); const vec3 o{std::sin(yaw), -std::cos(yaw), 0}, e{std::cos(yaw), std::sin(yaw), 0}, p0{x, g.range(-.01f, .16f), g.range(-.02f, .05f)}; const float v = g.range(.80f, 1.15f);
            const vec3 c = (r < .62f ? vec3{116, 138, 62} : r < .86f ? vec3{92, 116, 56} : r < .95f ? vec3{148, 156, 84} : vec3{150, 118, 70}) * v; auto P0 = [&](float t) { return p0 + o * (L * .62f * t) + vec3{0, 0, L * (up * t - 1.15f * t * t)}; }; const uint32_t v0 = uint32_t(m.v.size());
            for (int i = 0; i <= K; i++) { const float t = float(i) / K, wd = h * (i == K ? .12f : i == 0 ? .5f : 1); const vec3 d = normalize(P0(t + .02f) - P0(t)), nn = normalize(cross(d, e) + vec3{0, 0, .35f}); for (int f = -1; f <= 1; f += 2) { Vtx u{}; u.p = P0(t) + e * (wd * f); u.n = packN(nn); const float dk = .62f + .38f * t; u.c[0] = uint8_t(std::min(255.f, c.x * dk)); u.c[1] = uint8_t(std::min(255.f, c.y * dk)); u.c[2] = uint8_t(c.z * dk); u.mat = M_LEAF; u.ex[0] = 128; u.ex[1] = 5; u.ex[2] = uint8_t(150 + 90 * t); u.ex[3] = 255; m.v.push_back(u); } }
            for (int i = 0; i < K; i++) { const uint32_t a0 = v0 + uint32_t(i) * 2; for (uint32_t j : {a0, a0 + 1, a0 + 3, a0, a0 + 3, a0 + 2}) m.i.push_back(j); for (uint32_t j : {a0, a0 + 3, a0 + 1, a0, a0 + 2, a0 + 3}) m.i.push_back(j); } }
        P.lod[l].v = m.v; P.lod[l].i = m.i; } P.tree = true; P.shadow = true; P.nlod = 3; P.dist[0] = 8; P.dist[1] = 26; P.dist[2] = 150; P.radius = .75f; w.addProto(std::move(P)); }
    Rng g(seed); const float L = length(b - a); const vec3 d = (b - a) * (1 / L); const float yaw = std::atan2(d.y, d.x); const int n = std::max(1, int(L / step + .5f)); for (int k = 0; k < n; k++) { const uint8_t v = uint8_t(215 + g.i(41)); w.put(g.i(2) ? "rv_fringe0" : "rv_fringe1", a + d * (L * (k + .5f) / n + g.range(-.1f, .1f)), yaw + g.gauss() * .05f, 0, 0, {v, v, v}, g.range(s0, s1), g.f()); }
}
void revsonCourtPlants(World& w) {      // from revsonPlants, once the shrubs exist
    Rng h(1942); ivyMat(w, {181.0f, -2.6f, LIP - .03f}, .8f, 5); const Tint YEW{206, 222, 200};
    plantRow(w, "yewblock", {168.78f, -13.4f}, {168.78f, 22.9f}, .82f, 1.10f, YEW, D); for (float x : {171.23f, 172.57f}) plantRow(w, "yewblock", {x, 10.1f}, {x, 16.9f}, 1.36f, 1.32f, YEW, D + .55f);
    // ivy over the edge of the long wall: thick at its southern end, thin towards the head of the lane; round the rim of the court a short fringe
    const float e = .02f; runners(w, {LX - e, 23.0f, 48.45f}, {LX - e, LS_ + .3f, 48.45f}, .24f, 14, 1941); for (vec3 q : {vec3{-12.2f, 3.4f, .66f}, vec3{-8.6f, 2.0f, .44f}, vec3{-3.0f, 2.6f, .30f}, vec3{4.5f, 3.0f, .32f}, vec3{12.0f, 3.0f, .28f}}) runners(w, {LX - e, q.x + q.y / 2, 48.45f}, {LX - e, q.x - q.y / 2, 48.45f}, q.z, 16, uint64_t(500 + q.x));
    { Rng h(1113); for (float y = LS_ + .2f; y < 23; y += .17f) { const uint8_t v = uint8_t(200 + h.i(55)); const float u = h.f(); w.put(h.i(2) ? "rv_mat0" : "rv_mat1", {LX + .06f + .50f * u, y + h.range(-.1f, .1f), 48.41f + .05f * u}, h.f() * 6.283f, 0, 0, {uint8_t(v * (1 - .30f * u)), uint8_t(v * (1 - .16f * u)), v}, h.range(.8f, 1.15f), h.f()); } }      // the mat of it between hedge and edge, bluer under the hedge
    for (float y = LS_ + .4f; y < 22.9f; y += .24f) for (int k = 0; k < 2; k++) w.put(h.i(2) ? "rv_mat0" : "rv_mat1", {LX + .10f + k * .30f + h.range(-.05f, .05f), y + h.range(-.08f, .08f), 48.43f}, h.f() * 6.283f, 0, 0, leaf(h), h.range(.8f, 1.1f), h.f());
    { const vec3 a{X0 + e, Y0 + e, LIP}, b{X1 - e, Y0 + e, LIP}, c{X1 - e, Y1 - e, LIP}, d{X0 + e, Y1 - e, LIP}; const vec3 q[4][2] = {{a, d}, {d, c}, {c, b}, {b, a}}; for (int k = 0; k < 4; k++) fringe(w, q[k][0], q[k][1], .62f, 700 + uint64_t(k)); }
    for (vec2 q : {vec2{181.4f, 182.9f}, vec2{196.4f, 197.9f}}) for (int k = 0; k < 5; k++) { const float x = q.x + .16f + k * .29f; const vec3 a{x, Y0 + .62f, 43.80f}, b{x, Y1 - .72f, 43.80f}; if (k < 2) fringe(w, b, a, .8f, 720 + uint64_t(q.x) + uint64_t(k), 1.f, 1.35f); else fringe(w, a, b, .8f, 720 + uint64_t(q.x) + uint64_t(k), 1.f, 1.35f); }
// two slender young trees, open enough to see the building through them (1112)
    { struct T { const char* n; vec3 p; float yaw, k, sd; }; for (const T& t : {T{"upright0", {164.12f, -3.6f, LF + 3 * TIER - .05f}, 1.3f, .64f, .3f}, T{"upright1", {164.5f, 13.0f, LF + 3 * TIER - .05f}, .4f, .52f, .6f}}) putTree(w, t.n, t.p, t.yaw, {255, 252, 248}, {225, 235, 220}, t.k, t.sd, leafKind("hornbeam")); }
    for (vec2 q : {vec2{167.05f, 1.55f}, vec2{167.0f, 7.2f}}) plant(w, "arbor", q.x, q.y, .30f, 1.55f, {214, 226, 210}, LF + .45f); for (vec2 q : {vec2{162.6f, 19.9f}, vec2{164.6f, 20.4f}, vec2{166.3f, 20.0f}}) plant(w, "box", q.x, q.y, .36f, .66f, {190, 200, 186}, LF + .36f);
    int n = 0; for (auto& q : REVSON_TUBS) { plant(w, "open", q.x, q.y, .45f * q.r, .62f * q.h, {190, 180, 175}, D + .73f); if (q.ivy) greenTub(w, {q.x, q.y, D}, uint64_t(900 + n), {.585f, .35f}, q.deg * PI / 180); n++; }
    for (vec2 q : BOWLS) { const vec3 o{q.x, q.y, D + .60f}; for (const char* n : {"tree_fan0", "trefar_fan0", "bole_fan0"}) w.put(n, o, q.x, 0, 0, {255, 252, 248}, .35f, .4f); for (const char* n : {"leaf_fan0", "leaffar_fan0"}) w.put(n, o, q.x, 0, 0, {225, 235, 220}, .35f, .4f, leafKind("crab-apple"));      // a pale stem that opens into a loose fan, the front of the building showing through (1112)
         ivyMat(w, {q.x, q.y, D + .64f}, .9f, uint64_t(q.x)); }
}
