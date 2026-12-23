// Edgings, brick borders, drains and beds of the walks south of Low: College Walk, the walks east and west of South Lawn, the south-east quadrangle.
// Places and sizes from the film of 27 December 2021 (cameras solved again on the lidar ground), the 2018 aerials and the 2017 lidar.
#include "campus.h"
#include <functional>
namespace {
using Height = std::function<float(vec2)>;
// Granite edging laid in stones of `len` metres with their own tones. P: the edge on the side of the walk, the stone lying to its left; h: height above the paving there,
// 0 for a band level with it. The paving's height is read just outside the edge.
void stones(World& w, const std::vector<vec2>& P, float t, const Height& hf, float len, Tint c, bool ends = false) {
    auto& m = w.st; m.frame({0, 0, 0}); const Tint keep = m.tint; std::vector<float> S{0}; for (size_t k = 1; k < P.size(); k++) S.push_back(S.back() + length(P[k] - P[k - 1])); const float L = S.back(); if (L < .05f) return;
    auto at = [&](float s, vec2& n) { size_t k = 1; while (k + 1 < P.size() && s > S[k]) k++; vec2 d = normalize(P[k] - P[k - 1]); n = {-d.y, d.x}; return P[k - 1] + d * clampf(s - S[k - 1], 0, S[k] - S[k - 1]); };
    int n = std::max(1, int(L / len + .5f)); Rng g(uint32_t(std::fabs(P[0].x * 91 + P[0].y * 17)) + 7); const float e = .004f, lip = .012f;
    for (int i = 0; i < n; i++) {
        float s0 = L * i / n + e, s1 = L * (i + 1) / n - e, v = .90f + .16f * g.f(); m.tint = {uint8_t(clampf(c.r * v, 0, 255)), uint8_t(clampf(c.g * v * (.985f + .03f * g.f()), 0, 255)), uint8_t(clampf(c.b * v * (.97f + .05f * g.f()), 0, 255))};
        std::vector<float> cut{s0}; for (float s : S) if (s > s0 + .02f && s < s1 - .02f) cut.push_back(s); cut.push_back(s1); size_t v0 = m.v.size();
        for (size_t k = 0; k + 1 < cut.size(); k++) {
            vec2 na, nb, nm, p = at(cut[k], na), q = at(cut[k + 1], nb); at((cut[k] + cut[k + 1]) / 2, nm); na = nb = nm; float zp = w.groundZ(p.x - na.x * .05f, p.y - na.y * .05f), zq = w.groundZ(q.x - nb.x * .05f, q.y - nb.y * .05f), hp = std::max(hf(p), .007f), hq = std::max(hf(q), .007f); const bool up = std::max(hp, hq) > .02f; const float l = up ? lip : 0;
            auto V = [&](vec2 o, vec2 nn, float f, float z) { return vec3{o.x + nn.x * f, o.y + nn.y * f, z}; };
            if (up) { m.quad(V(p, na, 0, zp - .2f), V(q, nb, 0, zq - .2f), V(q, nb, 0, zq + hq - l), V(p, na, 0, zp + hp - l), M_GRANITE); m.quad(V(p, na, 0, zp + hp - l), V(q, nb, 0, zq + hq - l), V(q, nb, l, zq + hq), V(p, na, l, zp + hp), M_GRANITE); m.quad(V(q, nb, t, zq - .2f), V(p, na, t, zp - .2f), V(p, na, t, zp + hp), V(q, nb, t, zq + hq), M_GRANITE); }
            m.quad(V(p, na, l, zp + hp), V(q, nb, l, zq + hq), V(q, nb, t, zq + hq), V(p, na, t, zp + hp), M_GRANITE);
            if (ends && up && k == 0 && i == 0) m.quad(V(p, na, t, zp - .2f), V(p, na, 0, zp - .2f), V(p, na, 0, zp + hp - l), V(p, na, t, zp + hp), M_GRANITE);
            if (ends && up && i == n - 1 && k + 2 == cut.size()) m.quad(V(q, nb, 0, zq - .2f), V(q, nb, t, zq - .2f), V(q, nb, t, zq + hq), V(q, nb, 0, zq + hq - l), M_GRANITE);
        }
        for (size_t k = v0; k < m.v.size(); k++) m.v[k].ex[1] = 255;      // the model draws its joints itself
    }
    m.tint = keep;
}
void stones(World& w, const std::vector<vec2>& P, float t, float h, float len, Tint c, bool ends = false) { stones(w, P, t, [h](vec2) { return h; }, len, c, ends); }
// Brick border along a kerb, lying to the left of a-b: a course of bricks set across it (soldiers), then one laid along it, before the herringbone begins (tour 1696, 1720, 1848).
// along > 0: that many courses laid along the kerb and nothing else, as on the walks of the quadrangle (tour 1520).
void courses(World& w, vec2 a, vec2 b, int along = 0) {
    auto& m = w.st; m.frame({0, 0, 0}); const vec2 d = normalize(b - a), n{-d.y, d.x}; const float L = length(b - a), B = .203f, T = .0695f; const int seg = std::max(1, int(L / 1.6f + .5f));
    auto strip = [&](float o0, float o1, bool across, float shift) { for (int i = 0; i < seg; i++) { const float s0 = L * i / seg, s1 = L * (i + 1) / seg; uint32_t id[4]; int k = 0; for (vec2 q : {vec2{s0, o1}, vec2{s0, o0}, vec2{s1, o0}, vec2{s1, o1}}) { const vec2 p = a + d * q.x + n * q.y; const float u = (q.y - o0) / (o1 - o0); id[k] = m.vert({p.x, p.y, w.groundZ(p.x, p.y) + .004f}, {0, 0, 1}, across ? u * B : q.x + shift, across ? q.x : u * T, M_DECKBRICK); m.v[id[k]].ex[1] = 128; k++; }
        m.i.insert(m.i.end(), {id[1], id[2], id[3], id[1], id[3], id[0]}); } };
    if (along) for (int k = 0; k < along; k++) strip(k * T, (k + 1) * T, false, .1f * float(k % 2) + .03f * k); else { strip(0, B, true, 0); strip(B, B + T, false, 0); }
}
// flat stone or iron plate let into the brick
void slab(World& w, float x0, float y0, float x1, float y1, Mat m, Tint t, float up = .008f) { auto& b = w.st; b.frame({0, 0, 0}); const Tint k = b.tint; b.tint = t; auto Z = [&](float x, float y) { return vec3{x, y, w.groundZ(x, y) + up}; }; size_t v0 = b.v.size(); b.quad(Z(x0, y0), Z(x1, y0), Z(x1, y1), Z(x0, y1), m); if (m == M_GRANITE) for (size_t i = v0; i < b.v.size(); i++) b.v[i].ex[1] = 255; b.tint = k; }
// College Walk (tour 78, 102, 120 and 1290): a raised kerb round the four planted beds, bands level with the paving round the four lawns below Low Plaza and across
// both mouths of each cross walk.
void collegeWalk(World& w) {
    auto ring = [&](float x0, float y0, float x1, float y1, float r, float t, float h, Tint c) {        // four sides; the raised kerb turns its corners on a small curve
        const vec2 C[4] = {{x0, y0}, {x1, y0}, {x1, y1}, {x0, y1}};
        for (int k = 0; k < 4; k++) { vec2 a = C[k], b = C[(k + 1) & 3], d = normalize(b - a), n{-d.y, d.x}; std::vector<vec2> P; if (r > 0) for (int i = 0; i <= 5; i++) { float q = i * PI / 10; P.push_back(a + d * (r - r * std::cos(q)) + n * (r - r * std::sin(q))); } else P.push_back(a + d * t); P.push_back(b - d * r); stones(w, P, t, h, 1.85f, c); } };
    const Tint K{226, 214, 200}, B{232, 224, 212};
    for (float y : {-101.5f, -115.f}) {
        ring(-113, y, -49, y + 7, .24f, .22f, .15f, K); ring(47.4f, y, 113, y + 7, .24f, .22f, .15f, K); ring(-42.3f, y, -5.3f, y + 7, 0, .30f, 0, B); ring(4.3f, y, 41.2f, y + 7, 0, .30f, 0, B); }
    for (auto& q : {vec2{-49, -42.3f}, {-5.3f, 4.3f}, {41.2f, 47.4f}}) { stones(w, {{q.y, -94.5f}, {q.x, -94.5f}}, .30f, 0, 1.6f, B); stones(w, {{q.x, -115.f}, {q.y, -115.f}}, .30f, 0, 1.6f, B); }
}
const Tint GREY{212, 204, 198}, PINK{206, 188, 182}, PALE{226, 218, 206};
// The walk west of South Lawn (tour 1848 to 1880): level with its kerbs where it leaves the steps, it sinks to a third of a metre between them at its southern end.
void westWalk(World& w) {
    auto h = [](vec2 p) { static const float Y[7] = {-190.f, -186.f, -183.5f, -180.5f, -178.f, -174.f, -172.f}, H[7] = {.34f, .32f, .27f, .14f, .08f, .015f, 0}; if (p.y <= Y[0]) return H[0]; for (int k = 1; k < 7; k++) if (p.y < Y[k]) return mixf(H[k - 1], H[k], (p.y - Y[k - 1]) / (Y[k] - Y[k - 1])); return 0.f; };
    stones(w, {{-50.35f, -190.0f}, {-50.35f, -138.3f}}, .45f, h, 2.3f, PINK, true); stones(w, {{-45.9f, -143.3f}, {-45.9f, -161.4f}}, .32f, h, 2.3f, PINK); stones(w, {{-45.9f, -163.3f}, {-45.9f, -189.6f}}, .32f, h, 2.3f, PINK, true);
    courses(w, {-50.30f, -143.1f}, {-50.30f, -190.f}); courses(w, {-45.95f, -190.f}, {-45.95f, -143.6f});
    slab(w, -50.35f, -143.50f, -45.6f, -143.16f, M_GRANITE, PALE); slab(w, -46.72f, -141.42f, -45.28f, -139.98f, M_CONCRETE, {226, 226, 224});
}
// The walk east of South Lawn from Hamilton Hall down to 114th Street, and the ramp up to the library (tour 1332 to 1350, 1602 to 1704).
void eastWalk(World& w) {
    const float xa = 44.85f, xb = 48.95f; auto bed = [](vec2) { return .11f; }; const float Y[] = {-254.6f, -229.4f, -222.95f, -208.34f, -204.45f, -192.75f, -189.0f, -143.85f};
    for (int k = 0; k < 8; k += 2) {
        const float a = Y[k], b = Y[k + 1]; const bool south = b < -205; if (k == 6) { stones(w, {{xa, a}, {xa, -159.8f}}, .36f, 0, 1.8f, GREY); stones(w, {{xa, -158.8f}, {xa, b}}, .36f, 0, 1.8f, GREY); } else if (k == 2) stones(w, {{xa, a}, {xa, b}}, .40f, bed, 1.8f, GREY, true); else stones(w, {{xa, a}, {xa, b}}, .40f, south ? .05f : 0.f, 1.8f, GREY, south);
        stones(w, {{xb, b}, {xb, k == 2 ? -224.6f : k == 0 ? -254.6f : a}}, .36f, south ? .04f : 0.f, 1.8f, GREY, south); courses(w, {xa, b - .02f}, {xa, a}, 0); courses(w, {xb, a}, {xb, b - .02f}, 0);
        courses(w, {xb - .28f, b}, {xa + .28f, b}); courses(w, {xa + .28f, a}, {xb - .28f, a});
    }
    for (float y : {-229.2f, -222.75f, -208.14f, -204.65f, -192.55f, -189.2f, -143.65f}) stones(w, {{xa, y - .2f}, {xb, y - .2f}}, .40f, 0, 1.4f, GREY);
    for (vec2 q : {vec2{-192.75f, -189.0f}, vec2{-208.34f, -204.45f}, vec2{-228.98f, -222.97f}}) { stones(w, {{xa, q.x}, {xa, q.y}}, .40f, 0, 1.25f, GREY); if (q.x > -200 || q.x < -220) stones(w, {{xb + .3f, q.y}, {xb + .3f, q.x < -220 ? -227.9f : q.x}}, .40f, 0, 1.25f, GREY); else stones(w, {{xb, q.y}, {xb, q.x}}, .36f, 0, 1.25f, GREY); }
    for (vec3 s : {vec3{47.0f, -250.4f, .70f}, vec3{47.05f, -225.9f, .74f}, vec3{47.0f, -206.35f, .72f}, vec3{47.0f, -190.88f, .72f}}) slab(w, s.x - .67f, s.y - s.z, s.x + .67f, s.y + s.z, M_CONCRETE, {206, 210, 204}, .010f);
    for (float x : {45.30f, 48.50f}) w.put("walk_drain", {x, -241.6f, w.groundZ(x, -241.6f) + .006f}, 0);
    // the ramp: brick with its border between two kerbs, a steel plate at its foot
    auto up = [](vec2 p) { return p.x > 43.4f ? mixf(.15f, .02f, clampf((p.x - 43.4f) / .9f, 0, 1)) : .15f; }; const float yn = -204.45f, ys = -208.02f;
    stones(w, {{44.40f, ys}, {24.2f, ys}}, .36f, up, 1.9f, GREY, true); stones(w, {{24.2f, yn}, {44.40f, yn}}, .36f, up, 1.9f, GREY, true);
    courses(w, {24.2f, ys}, {43.8f, ys}); courses(w, {43.8f, yn}, {24.2f, yn}); for (float x : {35.45f, 29.6f}) { courses(w, {x, ys + .28f}, {x, yn - .28f}); courses(w, {x, yn - .28f}, {x, ys + .28f}); }      // two courses back to back across it (tour 1720)
    slab(w, 43.86f, ys + .02f, 44.42f, yn - .02f, M_IRON, {74, 82, 92}, .012f);
}
// Low burlap over plants, fixed for the winter: with the covers of b_winter.cpp (T takes them off).
void wrap(World& w, const char* name, vec2 a, vec2 b, float wd, float h, uint64_t seed) {
    const vec2 c = (a + b) * .5f, d = normalize(b - a), n{-d.y, d.x}; const float L = length(b - a), z0 = w.groundZ(c.x, c.y); Proto p; p.name = name; p.nlod = 2; p.dist[0] = 26; p.dist[1] = p.dist[2] = 1e9f; p.radius = 0; p.day = true; Rng r(seed); float ph[8]; for (float& q : ph) q = r.range(0, 6.28f);
    for (int l = 0; l < 2; l++) {
        MeshBuilder m; m.tint = {214, 182, 132}; const int nu = std::max(6, int(L / (l ? .40f : .09f))), nv = l ? 7 : 20;
        auto P = [&](float u, float v) { const float s = L * u, t = PI * v, e = std::min(s, L - s), end = std::pow(clampf(e / std::min(.45f, L * .5f), 0, 1), .45f), k = 1 + .10f * std::sin(s * 4.3f + ph[0]) + .07f * std::sin(s * 9.1f + ph[1] + t * 1.5f) + .03f * std::sin(s * 23 + ph[2] + 4 * t) + .05f * std::sin(s * 1.7f + ph[3]);
            const float y = -std::cos(t) * (.38f + .62f * std::pow(std::max(0.f, std::sin(t)), .12f)) * wd * .5f * (.30f + .70f * end) * k, z = std::pow(std::max(0.f, std::sin(t)), .55f) * h * (.30f + .70f * end) * k; const vec2 q = a + d * s + n * y; return vec3{q.x - c.x, q.y - c.y, w.groundZ(q.x, q.y) - z0 + z - .02f}; };
        std::vector<uint32_t> id; for (int j = 0; j <= nv; j++) for (int i = 0; i <= nu; i++) { const float u = float(i) / nu, v = float(j) / nv, e = .012f; vec3 q = P(u, v), du = P(std::min(1.f, u + e), v) - P(std::max(0.f, u - e), v), dv = P(u, std::min(1.f, v + e)) - P(u, std::max(0.f, v - e)), N = cross(du, dv); N = length(N) > 1e-7f ? normalize(N) : vec3{0, 0, 1}; id.push_back(m.vert(q, N, L * u, v * (wd * .6f + 2 * h), M_BURLAP)); }
        for (int j = 0; j < nv; j++) for (int i = 0; i < nu; i++) { uint32_t A = id[size_t(j) * (nu + 1) + i], B = A + 1, C = id[size_t(j + 1) * (nu + 1) + i + 1], D = C - 1; for (uint32_t q : {A, B, C, A, C, D}) m.i.push_back(q); }
        p.lod[l] = m; for (auto& v : m.v) p.radius = std::max(p.radius, length(v.p));
    }
    w.addProto(std::move(p)); w.put(name, {c.x, c.y, z0});
}
void ivy(World& w, vec2 lo, vec2 hi, float n, uint64_t seed, const std::vector<vec3>& keep) {      // dark winter ivy, n tufts to the square metre
    if (w.proto("ivy_tuft") < 0) return; Rng r(seed); for (int k = 0; k < int((hi.x - lo.x) * (hi.y - lo.y) * n); k++) { const vec2 q{r.range(lo.x, hi.x), r.range(lo.y, hi.y)}; bool ok = true; for (auto& t : keep) ok &= length(q - vec2{t.x, t.y}) > t.z; const float s = r.range(.8f, 1.35f), a = r.f() * 6.28f, u = r.f(); const uint8_t g = uint8_t(96 + r.i(56)); if (ok) w.put("ivy_tuft", {q.x, q.y, w.groundZ(q.x, q.y)}, a, 0, 0, {uint8_t(g * (.95f + .25f * (u > .9f))), uint8_t(g * .94f), uint8_t(g * .92f)}, s, u); }
}
// The bed at the library's corner between its ramp and its side door (tour 1696, 1700, 1704, 1720): dark ivy inside a low hoop fence, broad evergreens, one bush of yellow-green leaves.
void cornerBed(World& w) {
    auto put = [&](const char* n, float x, float y, float s, Tint t, float up = 0) { if (w.proto(n) >= 0) w.put(n, {x, y, w.groundZ(x, y) - .05f + up}, x * 7 + y, 0, 0, t, s, .4f); };
    ivy(w, {40.7f, -222.6f}, {44.25f, -208.6f}, 30.f, 401, {{43.3f, -212.3f, .42f}, {40.6f, -210.3f, .7f}}); ivy(w, {24.6f, -211.2f}, {40.7f, -208.5f}, 14.f, 403, {});
    for (int k = 0; k < 13; k++) { const float y = -208.75f - 1.02f * k; w.put("se_hoop", {44.33f, y, w.groundZ(44.33f, y) - .02f}, PI / 2, 0, 0, {}, 1.05f); }
    put("shrub_loose", 40.72f, -209.0f, .52f, {250, 255, 150}); put("se_euleaf", 40.72f, -209.0f, .62f, {250, 255, 170}, .30f); put("se_rhodo", 40.55f, -210.45f, 1.05f, {150, 176, 150}); put("se_rhodo", 40.5f, -210.4f, .85f, {150, 176, 150}, .62f); put("se_rhodo", 41.75f, -213.7f, 1.15f, {214, 200, 150}); put("se_rhodo", 41.7f, -213.7f, 1.0f, {226, 196, 150}, .9f); put("se_rhodo", 41.9f, -216.4f, 1.0f, {180, 190, 160}); put("se_rhodo", 42.0f, -219.2f, .9f, {180, 190, 160});
    put("shrub_dome", 33.3f, -209.9f, 1.0f, {140, 168, 140}); put("shrub_dome", 33.3f, -209.9f, .95f, {140, 168, 140}, 1.1f); put("shrub_dome", 33.3f, -209.9f, .85f, {140, 168, 140}, 2.1f);
    put("shrub_loose", 37.0f, -209.7f, 1.0f, {176, 120, 84}); put("shrub_twig0", 37.4f, -209.6f, 1.2f, {150, 92, 70}); put("shrub_loose", 29.2f, -208.95f, .6f, {240, 250, 150});
    wrap(w, "burlap_n1", {41.05f, -203.52f}, {26.6f, -203.52f}, 1.10f, .66f, 11); wrap(w, "burlap_n2", {42.55f, -203.75f}, {43.35f, -203.75f}, .80f, .55f, 12); wrap(w, "burlap_s1", {37.6f, -208.85f}, {33.9f, -208.85f}, .85f, .62f, 13); wrap(w, "burlap_s2", {43.72f, -209.25f}, {44.18f, -209.65f}, .62f, .92f, 14); wrap(w, "burlap_s3", {28.4f, -208.8f}, {27.8f, -208.8f}, .66f, .60f, 15);
}
void protos(World& w) {
    // iron grate over a street drain: three rows of long slots in a square frame, laid flat in the paving (tour 1544, 1616, 1672)
    MeshBuilder m; m.tint = {116, 124, 128}; m.quad({-.31f, -.31f, 0}, {.31f, -.31f, 0}, {.31f, .31f, 0}, {-.31f, .31f, 0}, M_IRON); m.tint = {8, 8, 9}; for (int i = 0; i < 3; i++) for (int j = 0; j < 8; j++) { const float x = -.165f + .165f * i, y = -.228f + .065f * j; m.quad({x - .068f, y - .017f, .0015f}, {x + .068f, y - .017f, .0015f}, {x + .068f, y + .017f, .0015f}, {x - .068f, y + .017f, .0015f}, M_DARK); }
    m.tint = {92, 98, 100}; for (int s = -1; s <= 1; s += 2) { m.box({s * .30f - .012f, -.31f, 0}, {s * .30f + .012f, .31f, .006f}, M_IRON, 16); m.box({-.31f, s * .30f - .012f, 0}, {.31f, s * .30f + .012f, .006f}, M_IRON, 16); } Proto p; p.name = "walk_drain"; p.nlod = 1; p.dist[0] = 120; p.dist[1] = p.dist[2] = 120; p.radius = .45f; p.shadow = false; p.lod[0] = m; w.addProto(std::move(p));
}
void build(World& w) { protos(w); westWalk(w); eastWalk(w); }
void planting(World& w) { cornerBed(w); }
}  // namespace
void walkKerbs(World& w) { collegeWalk(w); }
static Own reg({}, build, 1), late({}, planting, 2);
