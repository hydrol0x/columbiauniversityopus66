// Area P4 (docs/flags/P4.md), where soft ground meets paving and rock: kerbs of granite round the beds before the white houses at 113th Street, strips of steel round their lawn, crumbled schist and grass along the
// foot of the bare rock of the close, leaves on its steep banks laid along the slope, undergrowth on the bank towards Morningside Drive. The lines are those of the ground itself; what the edges are made of is a guess.
#include "kit_p4_cath.h"
#include "tuft.h"
#include <set>
std::vector<std::pair<vec3, vec3>> gCloseRim;      // edges where rock of the close meets softer ground (b_parkway110.cpp)
std::vector<vec2> closeTurn(); std::vector<vec2> closePlaza();                        // area_closemouth.cpp
bool bankBare(float x, float y);                   // area_bankrock.cpp: rock, a path or the wall there
static std::vector<SurfTri> gLeafSlope;            // beds of leaves too steep for a texture that lies in the plan
void leafPiece(const SurfTri& t) { gLeafSlope.push_back(t); }
bool leafSlope(const SurfTri& t) {                 // asked by world.cpp while the ground is drawn
    const vec3 c = (t.a + t.b + t.c) * (1 / 3.f), n = cross(t.b - t.a, t.c - t.a); if (c.x < 330 || c.x > 372 || c.y < -512 || c.y > -386 || std::fabs(n.z) >= (c.y < -478 ? .92f : .985f) * length(n)) return false; gLeafSlope.push_back(t); return true;
}
namespace {
// stones of a kerb along a line, following the ground, each with a hair of its own height and tone
void kerb(World& w, vec2 a, vec2 c, float wd, float up, Tint t, Mat m, float len, int seed) {
    MeshBuilder& b = w.st; const float L = length(c - a); const vec2 d = (c - a) * (1 / L), o{-d.y, d.x}; const int n = std::max(1, int(L / len + .5f));
    for (int k = 0; k < n; k++) { const float x0 = L * k / n + .0015f, x1 = L * (k + 1) / n - .0015f, j = k && k + 1 < n ? .004f * (hashf(k, seed) - .5f) : 0, q = .92f + .14f * hashf(k * 7 + 1, seed), e = std::min(.012f, wd * .3f); const vec2 p = a + d * x0, r = a + d * x1;
        auto z = [&](vec2 s) { const vec2 i = s + o * (wd * .5f); return w.groundZ(i.x, i.y); }; const float z0 = z(p) + up + j, z1 = z(r) + up + j; const uint8_t R = uint8_t(std::min(255.f, t.r * q)), G = uint8_t(std::min(255.f, t.g * q)), B = uint8_t(std::min(255.f, t.b * q)); b.frame({0, 0, 0}); b.tint = {R, G, B};
        auto P = [&](bool far, float y, float h) { const vec2 s = (far ? r : p) + o * y; return vec3{s.x, s.y, (far ? z1 : z0) + h}; }; const float D = -up - .12f;
        b.quad(P(0, 0, D), P(1, 0, D), P(1, 0, -e), P(0, 0, -e), m); b.quad(P(1, wd, D), P(0, wd, D), P(0, wd, -e), P(1, wd, -e), m); b.quad(P(0, 0, -e), P(1, 0, -e), P(1, e, 0), P(0, e, 0), m); b.quad(P(1, wd, -e), P(0, wd, -e), P(0, wd - e, 0), P(1, wd - e, 0), m);
        b.quad(P(0, e, 0), P(1, e, 0), P(1, wd - e, 0), P(0, wd - e, 0), m); for (int f = 0; f < 2; f++) { const vec3 u = P(f, 0, D), v = P(f, wd, D), s = P(f, wd, -e), h = P(f, 0, -e); if (f) b.quad(u, v, s, h, m); else b.quad(v, u, h, s, m); } }
    b.tint = {};
}
void ring(World& w, float x0, float y0, float x1, float y1, float wd, float up, Tint t, Mat m, float len, int seed) { const vec2 q[4] = {{x0, y0}, {x1, y0}, {x1, y1}, {x0, y1}}; for (int k = 0; k < 4; k++) { const vec2 a = q[k], c = q[(k + 1) & 3], d = normalize(c - a); kerb(w, a, c - d * wd, wd, up, t, m, len, seed + k); } }
void enclaveBeds(World& w) {
    const Tint GR{196, 194, 190}; ring(w, 144.7f, -390.3f, 149.2f, -362.7f, .15f, .10f, GR, M_GRANITE_PALE, 1.5f, 11); ring(w, 161.f, -390.5f, 165.1f, -364.f, .15f, .10f, GR, M_GRANITE_PALE, 1.5f, 21); ring(w, 153.4f, -390.3f, 158.1f, -363.3f, .10f, .025f, {178, 176, 170}, M_CONCRETE, 1.2f, 31);
    // evergreen ground cover between the old oaks, thin near the trunks and along the pavement; leaves the wind has left in the corners
    Rng g(1130); for (int k = 0; k < 150; k++) { const float x = g.range(145.2f, 148.7f), y = g.range(-389.8f, -363.2f); bool bad = false; for (vec2 q : {vec2{146.6f, -367.2f}, vec2{146.5f, -377.2f}, vec2{146.5f, -386.6f}}) bad |= length(q - vec2{x, y}) < 1.0f; if (bad || fbm2(x * .5f, y * .22f + 3, 2) < .46f) continue; plant(w, g.f() < .8f ? "lilyturf" : "euonymus", x, y, g.range(.16f, .26f), g.range(.22f, .34f)); }
    const int lf = w.proto("leaf_drift"); if (lf >= 0) for (int k = 0; k < 70; k++) { const bool s = g.f() < .5f; const float x = s ? (g.f() < .5f ? g.range(144.9f, 145.3f) : g.range(148.6f, 149.f)) : g.range(144.9f, 149.f), y = s ? g.range(-390.f, -363.f) : (g.f() < .5f ? g.range(-390.1f, -389.6f) : g.range(-363.4f, -362.9f)); const uint8_t q = uint8_t(150 + g.i(80)); w.put(lf, {x, y, w.groundZ(x, y) + .004f}, g.f() * 6.283f, 0, 0, {q, uint8_t(q - 12), uint8_t(q - 24)}, g.range(.5f, 1.f), g.f()); }
}
// what lies and grows where the rock comes out of the ground, as along the rocks of the park (area_morningside_plant.cpp)
void rim(World& w) {
    const int id[3] = {w.proto("grass0"), w.proto("grass1"), w.proto("grass2")}; Rng g(1892); int n = 0, k = 0;
    for (auto& e : gCloseRim) { const vec3 d = e.second - e.first; const float L = length(d); if (L < .02f) continue; const vec2 o = normalize(vec2{d.y, -d.x});
        for (float s = g.f() * .3f; s < L; s += g.range(.12f, .34f)) { const float side = g.range(-.26f, .26f); const vec3 m = e.first + d * (s / L); vec3 p{m.x + o.x * side, m.y + o.y * side, 0}; p.z = w.groundZ(p.x, p.y); if (std::fabs(p.z - m.z) > .5f) continue; const float a = g.f() * 6.283f, c = g.f();
            if (c < .52f) { if (id[0] >= 0) tuft(w, id[g.i(3)], p, lieOf(w, p.x, p.y), {uint8_t(150 + g.i(44)), uint8_t(150 + g.i(34)), uint8_t(130 + g.i(16))}, g.range(.9f, 1.9f), a, g.f()); n++; }
            else if (c < .57f) { if (id[0] >= 0) tuft(w, id[g.i(3)], p, lieOf(w, p.x, p.y), {uint8_t(166 + g.i(40)), uint8_t(156 + g.i(34)), uint8_t(120 + g.i(20))}, g.range(2.0f, 2.9f), a, g.f()); }
            else if (c < .66f) { if (const int ld = w.proto("leaf_drift"); ld >= 0) { const uint8_t q = uint8_t(150 + g.i(70)); w.put(ld, p, a, 0, 0, {q, uint8_t(q - 12), uint8_t(q - 24)}, g.range(.3f, .8f), g.f()); } }
            else { const float r = .05f + .24f * g.f() * g.f(); const int q = 130 + g.i(70); if (w.proto("mp_rock_block0") >= 0) w.put("mp_rock_block" + std::to_string(g.i(6)), {p.x, p.y, p.z - .15f * r}, a, 0, 0, {uint8_t(q), uint8_t(q), uint8_t(q - 6)}, r, g.f()); k++; } } }
    fprintf(stderr, "close: %zu edges of rock, %d tufts, %d stones\n", gCloseRim.size(), n, k); gCloseRim.clear();
}
// where the lawns of the close meet its drives and paths the turf does not stop at a ruled line: tufts lean over the edge, thin where it is trodden
void turfEdge(World& w) {
    const int id[3] = {w.proto("grass0"), w.proto("grass1"), w.proto("grass2")}; if (id[0] < 0) return; auto key = [](vec3 p) { return (int64_t(std::lround(p.x * 50)) << 32) ^ int64_t(uint32_t(int32_t(std::lround(p.y * 50)))); }; std::set<int64_t> hard; for (const char* n : {"closedrive", "concrete", "brick", "greywalk"}) for (auto& t : w.ground[n]) for (vec3 p : {t.a, t.b, t.c}) if (p.x > 146 && p.x < 366 && p.y < -386 && p.y > -584) hard.insert(key(p));
    std::map<std::pair<int64_t, int64_t>, std::array<vec3, 3>> E; std::map<std::pair<int64_t, int64_t>, int> n; for (auto& t : w.ground["lawn"]) { const vec3 q[3] = {t.a, t.b, t.c}; if (t.a.x < 146 || t.a.x > 366 || t.a.y > -386 || t.a.y < -584) continue; for (int k = 0; k < 3; k++) { const vec3 a = q[k], c = q[(k + 1) % 3]; auto A = key(a), C = key(c); auto K = A < C ? std::make_pair(A, C) : std::make_pair(C, A); E[K] = {a, c, q[(k + 2) % 3]}; n[K]++; } }
    Rng g(1892); int put = 0; for (auto& [k, e] : E) { if (n[k] != 1 || !hard.count(k.first) || !hard.count(k.second)) continue; const vec3 a = e[0], c = e[1]; const float L = length(c - a); if (L < .05f) continue; vec2 o = normalize(vec2{c.y - a.y, a.x - c.x}); if (dot(o, vec2{e[2].x - a.x, e[2].y - a.y}) > 0) o = o * -1.f;      // o: out of the lawn
        // earth on the rim, some fingers wide: broader it lay on the asphalt like a ribbon
        { MeshBuilder& b = w.st; b.frame({0, 0, 0}); b.tint = {150, 138, 122}; const int m = std::max(1, int(L / .22f)); auto out = [&](vec3 p) { return .012f + .040f * fbm2(p.x * 1.3f + 3, p.y * 1.3f, 2) + .035f * fbm2(p.x * 7.f, p.y * 7.f + 5, 2); }; auto V = [&](vec3 p, float q) { vec3 r{p.x + o.x * q, p.y + o.y * q, 0}; r.z = w.groundZ(r.x, r.y); if (std::fabs(r.z - p.z) > .08f) r.z = p.z; r.z += .006f; return r; }; for (int q = 0; q < m; q++) { const vec3 p = a + (c - a) * (float(q) / m), s2 = a + (c - a) * (float(q + 1) / m); const vec3 A = V(p, -.03f), B = V(s2, -.03f), C = V(s2, out(s2)), D = V(p, out(p)); if (cross(B - A, C - A).z > 0) b.quad(A, B, C, D, M_SOIL); else b.quad(D, C, B, A, M_SOIL); } b.tint = {}; }
        for (float s = g.f() * .16f; s < L; s += g.range(.09f, .26f)) { const vec3 m = a + (c - a) * (s / L); if (fbm2(m.x * .7f, m.y * .7f + 9, 2) < .36f) continue; const float d = g.range(-.07f, .035f); vec3 p{m.x + o.x * d, m.y + o.y * d, 0}; p.z = w.groundZ(p.x, p.y) - .012f; if (std::fabs(p.z - m.z) > .12f) continue; tuft(w, id[g.i(3)], p, lieOf(w, p.x, p.y), {uint8_t(150 + g.i(40)), uint8_t(152 + g.i(30)), uint8_t(128 + g.i(16))}, g.range(.55f, 1.05f), g.f() * 6.283f, g.f()); put++; } }
    fprintf(stderr, "close: %d tufts along the edges of its lawns\n", put);
}
// steep beds of leaves: the sheet follows the slope, not the plan, so that no leaf is drawn out
void slopes(World& w) {
    MeshBuilder& b = w.st; b.frame({0, 0, 0}); b.tint = {}; std::map<std::array<int, 3>, vec3> N; auto key = [](vec3 p) { return std::array<int, 3>{int(std::lround(p.x * 100)), int(std::lround(p.y * 100)), int(std::lround(p.z * 25))}; }; std::map<std::array<int, 3>, uint32_t> at; const vec2 d = normalize(vec2{.255f, -1}), up{d.y, -d.x};
    for (auto& t : gLeafSlope) { vec3 n = cross(t.b - t.a, t.c - t.a); if (n.z < 0) { std::swap(t.b, t.c); n = -n; } for (vec3 p : {t.a, t.b, t.c}) N[key(p)] += n; }
    for (auto& t : gLeafSlope) for (vec3 p : {t.a, t.b, t.c}) { auto k = key(p); auto f = at.find(k); if (f == at.end()) { const vec2 q{p.x, p.y}; f = at.emplace(k, b.vert(p, normalize(N[k]), dot(q, d), dot(q, up) + .8f * p.z, M_LEAFBED)).first; } b.i.push_back(f->second); }
    fprintf(stderr, "close: %zu steep pieces of leaves\n", gLeafSlope.size());
    // brush on the bank between the apse and the pavement (what grows there is a guess): in drifts, low towards the pavement
    Rng g(1941); double A = 0; std::vector<double> cum; for (auto& t : gLeafSlope) cum.push_back(A += length(cross(t.b - t.a, t.c - t.a)) * .5); int n = 0; if (A > 0) for (int k = 0; k < int(A * 1.5); k++) { const auto& t = gLeafSlope[size_t(std::min<long>(long(cum.size()) - 1, std::lower_bound(cum.begin(), cum.end(), g.f() * A) - cum.begin()))]; float u = g.f(), v = g.f(); if (u + v > 1) u = 1 - u, v = 1 - v; const vec3 p = t.a + (t.b - t.a) * u + (t.c - t.a) * v;
        const float f = fbm2(p.x * .16f + 9, p.y * .16f, 3); if (f < .52f || bankBare(p.x, p.y) || length(vec2{p.x - 358.f, p.y + 471.5f}) < 2.7f) continue; const float who = fbm2(p.x * .23f + 40, p.y * .23f + 7, 2), low = smoothstep(.52f, .62f, f); const char* s = who < .42f ? "euonymus" : who < .50f ? "yew" : who < .58f ? "rhodo" : "euonymus"; if (g.f() < .10f) s = "holly"; const float r = mixf(.30f, .74f, low) * g.range(.75f, 1.2f); const uint8_t q = uint8_t(196 + g.i(44)); plant(w, s, p.x, p.y, r, r * g.range(.8f, 1.4f), {q, q, uint8_t(q - 8)}, p.z - .06f); n++; }      // one kind to a drift, high in its middle and low at its rim
    // whole leaves on the sheet: they give the slope its grain and relief
    const int lf = w.proto("leaf_drift"); if (lf >= 0 && A > 0) for (int k = 0; k < int(A * .7); k++) { const auto& t = gLeafSlope[size_t(std::min<long>(long(cum.size()) - 1, std::lower_bound(cum.begin(), cum.end(), g.f() * A) - cum.begin()))]; float u = g.f(), v = g.f(); if (u + v > 1) u = 1 - u, v = 1 - v; const vec3 p = t.a + (t.b - t.a) * u + (t.c - t.a) * v, m = normalize(cross(t.b - t.a, t.c - t.a)); if (m.z < .72f || (p.y < -466 && p.x < 351.1f)) continue; const float yaw = g.f() * 6.283f, c = std::cos(yaw), q = std::sin(yaw), gx = -m.x / m.z, gy = -m.y / m.z; const uint8_t h = uint8_t(120 + g.i(110)); w.put(lf, p + m * .012f, yaw, std::atan(gx * c + gy * q), std::atan(-gx * q + gy * c), {h, uint8_t(h * .88f), uint8_t(h * .74f)}, g.range(.55f, 1.25f), g.f()); }
    fprintf(stderr, "close: %d shrubs on the banks\n", n); gLeafSlope.clear();
}
// the railing of the close stopped at the corner of 110th Street with its last post in the lawn: it turns the corner and runs up to Synod House (a guess; no picture of this corner shows it clearly)
void corner(World& w) { auto run = [&](vec2 a, vec2 c) { const vec2 d = c - a; const float L = length(d), y = std::atan2(d.y, d.x); const int n = std::max(1, int(L / 2.4f + .5f)); for (int k = 0; k < n; k++) { const vec2 p = a + d * (float(k) / n), q = a + d * (float(k + 1) / n); w.put("cl_fence", {p.x, p.y, std::max(w.groundZ(p.x, p.y), w.groundZ(q.x, q.y) - .06f) + .01f}, y, 0, 0, {}, L / n / 2.4f); } { const float z = w.groundZ(c.x, c.y); MeshBuilder& b = w.st; b.frame({c.x, c.y, z}, y); b.tint = {52, 54, 52}; b.box({-.035f, -.035f, -.1f}, {.035f, .035f, 2.12f}, M_IRON, 16); b.sphere({0, 0, 2.17f}, {.055f, .055f, .055f}, 8, M_IRON); b.tint = {}; b.frame({0, 0, 0}); } }; run({146.5f, -576.75f}, {146.5f, -574.5f}); run({146.5f, -576.75f}, {169.0f, -577.0f}); }
// stone edge of the garden round which the southern drive turns to the avenue: pale and a hand high in the orthophotos (the height is a guess)
void turn(World& w) { const auto C = closeTurn(); kerb(w, {147.05f, -557.56f}, C[0], .16f, .12f, {206, 202, 192}, M_GRANITE_PALE, 1.1f, 60); for (size_t k = 0; k + 1 < C.size(); k++) { kerb(w, C[k], C[k + 1], .16f, .12f, {206, 202, 192}, M_GRANITE_PALE, 1.1f, 61 + int(k)); } }
// round the plaza of the fountain: a low wall on both sides of the way in from the avenue, elsewhere a pale edging (seen from above; the heights are guessed), and evergreens in the beds behind them
void plazaRim(World& w) {
    const auto P = closePlaza(); const vec2 O{164.2f, -509.4f}; for (size_t k = 0; k < P.size(); k++) { const vec2 a = P[(k + 1) % P.size()], c = P[k]; const float t = (float(k) + .5f) * 10; const bool way = t > 152 && t < 212, wall = t > 105 && t < 152; if (way) continue; kerb(w, a, c, wall ? .42f : .14f, wall ? .52f : .09f, wall ? Tint{170, 166, 156} : Tint{198, 192, 182}, M_GRANITE_PALE, wall ? .8f : 1.2f, 81 + int(k)); }
    kerb(w, {153.9f, -516.7f}, {151.2f, -517.8f}, .42f, .52f, {170, 166, 156}, M_GRANITE_PALE, .8f, 121); kerb(w, {151.2f, -517.8f}, {147.2f, -518.35f}, .42f, .52f, {170, 166, 156}, M_GRANITE_PALE, .8f, 122);
    // the old rim of the plan runs through the beds now, its pieces some millimetres apart: earth just under it
    { MeshBuilder& b = w.st; b.frame({0, 0, 0}); b.tint = {150, 138, 122}; auto V = [&](int k, float r) { const float a = k * PI / 96, x = 163.8f + r * std::cos(a), y = -510.f + r * std::sin(a); return vec3{x, y, w.groundZ(x, y) - .012f}; }; for (int k = 0; k < 192; k++) if (163.8f + 14.2f * std::cos(k * PI / 96) > 150.8f) b.quad(V(k, 14.12f), V(k, 14.28f), V(k + 1, 14.28f), V(k + 1, 14.12f), M_SOIL);
      std::vector<vec2> L{{177.f, -504.9f}, {184.9f, -504.19f}}; for (int k = 11; k >= -11; k--) { const float a = k * 10 * PI / 180; L.push_back({187.f + 4.4f * std::cos(a), -508.f + 4.4f * std::sin(a)}); } L.push_back({186.f, -512.36f}); L.push_back({177.f, -515.64f});
      for (size_t k = 0; k + 1 < L.size(); k++) { const vec2 d = normalize(L[k + 1] - L[k]), n{-d.y * .08f, d.x * .08f}; const int N = std::max(1, int(length(L[k + 1] - L[k]) / .8f)); auto P = [&](int i, float e) { const vec2 q = L[k] + (L[k + 1] - L[k]) * (float(i) / float(N)) + n * e; return vec3{q.x, q.y, w.groundZ(q.x, q.y) - .012f}; }; for (int i = 0; i < N; i++) b.quad(P(i, -1), P(i + 1, -1), P(i + 1, 1), P(i, 1), M_SOIL); }
      b.tint = {}; }
    Rng g(1985); for (int k = 0; k < 64; k++) { const float t = g.range(-160.f, 142.f) * PI / 180, r = g.range(.45f, .85f), d = 12.2f + r + .5f + g.range(0.f, 2.4f); const vec2 p{O.x + d * std::cos(t), O.y + d * std::sin(t) * .96f}; if (p.x < 152.6f || length(p - vec2{189.8f, -507.6f}) < 3.6f || fbm2(p.x * .3f + 5, p.y * .3f, 2) < .40f) continue; static const char* S[] = {"rhodo", "yew", "holly", "euonymus"}; plant(w, S[g.i(4)], p.x, p.y, r, r * g.range(1.1f, 1.7f)); }
}
void all(World& w) { turn(w); plazaRim(w); corner(w); enclaveBeds(w); rim(w); slopes(w); turfEdge(w); }
}
static Own reg({}, all, 2);
