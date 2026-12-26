// Surrounding Manhattan: every surveyed building near campus, dressed by age, use and material.
#include "cook.h"
#include "kept.h"
#include "world.h"
#include <cstring>
#include "skyline.h"
#include "chapel_inside.h"
#include "inside.h"
#include "roads.h"
struct Foot { std::vector<vec2> p; float z1; int b; vec2 lo, hi; };
static std::vector<Foot> gFoot; static std::vector<std::vector<int>> gCell; static const float FC = 24, FX = -2000, FY = -2400; static const int FW = 180, FH = 200;
static bool inPoly(const std::vector<vec2>& p, vec2 q) { bool in = false; for (size_t i = 0, j = p.size() - 1; i < p.size(); j = i++) if ((p[i].y > q.y) != (p[j].y > q.y) && q.x < (p[j].x - p[i].x) * (q.y - p[i].y) / (p[j].y - p[i].y) + p[i].x) in = !in; return in; }
void footprints(World& w) {
    gFoot.clear(); gCell.assign(FW * FH, {});
    for (size_t k = 0; k < w.bld.size(); k++) { auto& b = w.bld[k]; for (auto& s : b.surf) if (s.t == 'R') { Foot f; f.b = int(k); f.z1 = -1e9f; f.lo = {1e9f, 1e9f}; f.hi = {-1e9f, -1e9f}; for (auto& p : s.p) { f.p.push_back({p.x, p.y}); f.z1 = std::max(f.z1, p.z); f.lo = {std::min(f.lo.x, p.x), std::min(f.lo.y, p.y)}; f.hi = {std::max(f.hi.x, p.x), std::max(f.hi.y, p.y)}; } int id = int(gFoot.size());
        for (int j = std::max(0, int((f.lo.y - FY) / FC)); j <= std::min(FH - 1, int((f.hi.y - FY) / FC)); j++) for (int i = std::max(0, int((f.lo.x - FX) / FC)); i <= std::min(FW - 1, int((f.hi.x - FX) / FC)); i++) gCell[j * FW + i].push_back(id); gFoot.push_back(std::move(f)); } }
}
static void fields(kept::File& f, Foot& t) { auto& [p, z1, b, lo, hi] = t; f(p, z1, b, lo, hi); }
void keepsRoofs(kept::File& f) { f(gFoot, gCell); }
float roofAt(vec2 q, int skip) { int i = int((q.x - FX) / FC), j = int((q.y - FY) / FC); float z = -1e9f; if (i < 0 || j < 0 || i >= FW || j >= FH) return z; for (int id : gCell[j * FW + i]) { auto& f = gFoot[id]; if (f.b == skip || q.x < f.lo.x || q.x > f.hi.x || q.y < f.lo.y || q.y > f.hi.y) continue; if (inPoly(f.p, q)) z = std::max(z, f.z1); } return z; }
// Rooms have no walls to bump into behind their doors and glass. What lies more than 1.5 m under a surveyed roof is indoors (its roof in decimetres, per half metre). The height of the ceiling tells an empty shell from a porch: shellAt(), main.cpp.
static std::vector<int16_t> gRoom; static const float RC = .5f, RX = -600, RY = -700; static const int RW = 2400, RH = 2800;
bool roomAt(vec3 p) { if (chapel::within(p)) return false; /* it has an inside */ if (const int h = inside::hollow(p)) return h < 0; /* and so have others (inside.cpp), once their pack is here */ const float x = p.x, y = p.y; const int i = int((x - RX) / RC), j = int((y - RY) / RC); return !gRoom.empty() && x > RX && y > RY && i < RW && j < RH && gRoom[size_t(j) * RW + i] * .1f > p.z + 3; }
void findRooms() {
    std::vector<int16_t> in(size_t(RW) * RH, 0), out(in.size(), 0); parallelFor(RH, [&](int j) { for (int i = 0; i < RW; i++) { const vec2 q{RX + (i + .5f) * RC, RY + (j + .5f) * RC}; in[size_t(j) * RW + i] = overDeck(q.x, q.y) ? 0 : int16_t(std::max(0.f, roofAt(q, -1) * 10)); } });
    parallelFor(RH, [&](int j) { for (int i = 0; i < RW; i++) { int16_t deep = in[size_t(j) * RW + i]; for (int y = -3; deep && y <= 3; y++) for (int x = -3; deep && x <= 3; x++) if (x * x + y * y <= 10) deep = i + x >= 0 && j + y >= 0 && i + x < RW && j + y < RH ? std::min(deep, in[size_t(j + y) * RW + i + x]) : int16_t(0); if (!deep) continue; out[size_t(j) * RW + i] = deep; } });
    gRoom.swap(out);
}
Tint roofCoat(int bin, float z);      // area_roofs.cpp
struct Style { int kind; Tint t; float bay, floor; bool shops; Mat near; Tint nt; };
static Style styleOf(const World& w, const Building& b, uint32_t h) {
    Style s; float H = b.z1 - b.z0; int yr = b.year ? b.year : 1910; auto R = [&](int n) { h = h * 1664525u + 1013904223u; return int((h >> 8) % uint32_t(n)); }; bool ave = b.c.x < -120 && b.c.x > -175; (void)ave; const std::string& m = b.mat;
    if (m.find("limestone") != std::string::npos || m.find("stone") != std::string::npos) s.kind = 2; else if (m.find("terra") != std::string::npos) s.kind = 5; else if (m.find("concrete") != std::string::npos) s.kind = 4; else if (m.find("brick") != std::string::npos) s.kind = yr < 1935 ? (R(3) ? 1 : 3) : 0;
    else if (yr < 1935) { int r = R(10); s.kind = H > 24 ? (r < 5 ? 1 : r < 8 ? 3 : r < 9 ? 5 : 2) : (r < 4 ? 3 : r < 7 ? 2 : r < 9 ? 1 : 0); } else { int r = R(10); s.kind = r < 5 ? 0 : r < 7 ? 1 : r < 9 ? 3 : 4; }
    s.floor = yr < 1935 ? (H > 24 ? 3.35f : 3.6f) : 2.95f; if (b.levels > 1) s.floor = clampf(H / b.levels, 2.7f, 4.6f); int fl = std::max(1, int(H / s.floor + .5f)); s.floor = H / fl; s.bay = yr < 1935 ? 2.5f + R(8) * .1f : 3.3f + R(10) * .1f; s.shops = false; int v = 205 + R(50); s.t = {uint8_t(v), uint8_t(v - R(16)), uint8_t(v - R(24))}; static const Mat M[8] = {M_BRICK_RED, M_BRICK_BUFF, M_LIMESTONE, M_BRICK_MIXED, M_CONCRETE, M_TERRACOTTA, M_BRICK_HALL, M_ASHLAR}; s.near = M[s.kind];
    if (Skyline::ready()) {      // the tone seen in the drone films, or one like it: the kind of wall nearest in hue that is not darker, then the tint for the rest
        vec3 a; if (!Skyline::tone(b.bin, a)) { static const vec3 P[8] = {{.145f, .085f, .068f}, {.22f, .18f, .138f}, {.28f, .25f, .205f}, {.125f, .092f, .078f}, {.19f, .175f, .16f}, {.24f, .205f, .165f}, {.115f, .078f, .068f}, {.16f, .145f, .125f}}; a = P[s.kind] * (.82f + R(36) * .01f); a = {a.x * .98f, a.y, a.z * 1.06f}; }
        static const vec3 C[8] = {{.111f, .081f, .054f}, {.319f, .256f, .164f}, {.278f, .249f, .181f}, {.166f, .075f, .045f}, {.279f, .215f, .198f}, {.317f, .251f, .165f}, {.157f, .095f, .062f}, {.12f, .09f, .07f}};      // as the finished picture shows the sheets, soot and weather included (36 drone pictures)
        float best = 1e9f; for (int k = 0; k < 7; k++) { const vec3 r{a.x / C[k].x, a.y / C[k].y, a.z / C[k].z}; const float hi = std::max(r.x, std::max(r.y, r.z)), lo = std::min(r.x, std::min(r.y, r.z)), e = std::log(hi / lo) + std::max(0.f, std::log(hi)) * 2 + (k == 4 && m.find("concrete") == std::string::npos ? yr < 1945 ? 1.2f : .5f : 0) /* few houses here are of bare concrete, however grey the haze paints their brick */ - (k == s.kind ? .12f : 0); if (e < best) best = e, s.kind = k; }
        vec3 r{a.x / C[s.kind].x, a.y / C[s.kind].y, a.z / C[s.kind].z}; if (const float hi = std::max(r.x, std::max(r.y, r.z)); hi > 1) r = r * (1 / hi); /* brighter than the sheet can be: at least the right hue */ auto q = [](float v) { const float y = clampf(v, .04f, 1); float x = std::sqrt(y); for (int i = 0; i < 4; i++) x -= (x * x * (.7f + .3f * x) - y) / (1.4f * x + .9f * x * x + 1e-4f); return uint8_t(clampf(x * 255 + .5f, 0, 255)); }; s.t = {q(r.x), q(r.y), q(r.z)};
    }
    s.nt = s.t; return s;
}
void shell(World& w, const Building& b, Mat wm, Tint wt, Mat rm, Tint rt) { auto& m = w.st; m.frame({0, 0, 0}); for (auto& s : b.surf) { if (s.t == 'W') { m.tint = wt; m.poly(s.p, wm); } else if (s.t == 'R') { m.tint = rt; m.poly(s.p, rm); } } m.tint = {}; }
// a flat roof as pale as the orthophoto shows it; old: the tint where it shows nothing (shadow, or too small)
void roofSkin(MeshBuilder& m, const Building::Surf& s, Tint old) {
    if (!s.tone[0]) { m.tint = old; m.poly(s.p, M_CITYROOF); m.tint = {}; return; }
    float a[3]; for (int k = 0; k < 3; k++) { a[k] = s.tone[k] / 255.f; a[k] *= a[k]; } uint8_t t[3]; const float d = length(vec2{s.p[0].x, s.p[0].y}), far = smoothstep(300.f, 700.f, d), base = mixf(1.10f, 1.25f, far), knee = mixf(.30f, .18f, far), hi = mixf(.35f, .22f, far);      // brought to the drone films: the roofs there are a sixth duller than on the orthophoto, the pale ones more so and the more the farther from the campus (r4 measurement, 36 frames); flatRoof() in rears.glsl takes the tint as the coat's albedo and wears, patches and stains it
    const float top = std::max({a[0], a[1], a[2]}) / base, own = top > .15f ? .74f + .34f * float(hash2(int(s.p[0].x * 3) + 9000, int(s.p[0].y * 3) + 9000) % 101) / 100 : 1.f /* no two coats equally fresh */, dim = top > knee ? (knee + (top - knee) * hi) / top : 1;      // the whole colour, so that no hue shifts
    for (int k = 0; k < 3; k++) { float y = std::min(a[k] / base, 1.f); y *= dim * own; float x = std::sqrt(y); for (int i = 0; i < 4; i++) x -= (x * x * (.7f + .3f * x) - y) / (1.4f * x + .9f * x * x + 1e-4f); t[k] = uint8_t(clampf(x * 255 + .5f, 0, 255)); }      // the shader's own curve from tint to light, backwards
    m.tint = {t[0], t[1], t[2]}; m.poly(s.p, M_CITYROOF); m.tint = {};
}
#include "city_fronts.inl"
bool groundAt(const World& w, float x, float y, float& z);      // world.cpp
void buildCity(World& w) {
    auto& m = w.st; m.frame({0, 0, 0});
    for (size_t k = 0; k < w.bld.size(); k++) {
        auto& b = w.bld[k]; if (b.hero) continue; float dc = length(vec2{std::max(0.f, std::fabs(b.c.x) - 120), std::max(0.f, std::fabs(b.c.y + 30) - 230)}); if (dc > w.cityRadius || Skyline::mine(b.c)) continue; uint32_t h = hash2(b.bin, 77); Style st = styleOf(w, b, h);
        for (auto& s : b.surf) {
            if (s.t == 'R') { bool flat = true; vec3 n{0, 0, 0}; for (size_t i = 0; i < s.p.size(); i++) n += cross(s.p[i], s.p[(i + 1) % s.p.size()]); n = normalize(n); flat = n.z > .97f; if (flat) roofSkin(m, s, roofCoat(b.bin, s.p[0].z)); else { m.tint = {170, 165, 165}; m.poly(s.p, M_SLATE); } continue; }
            if (s.t != 'W' || s.p.size() < 3) continue; vec3 n{0, 0, 0}; for (size_t i = 0; i < s.p.size(); i++) n += cross(s.p[i], s.p[(i + 1) % s.p.size()]); n = normalize(n); if (std::fabs(n.z) > .3f) { m.tint = st.t; m.poly(s.p, M_CONCRETE); continue; }
            vec2 t = normalize(vec2{-n.y, n.x}); float u0 = 1e9f, u1 = -1e9f, zt = -1e9f, zb = 1e9f; for (auto& p : s.p) { float u = p.x * t.x + p.y * t.y; u0 = std::min(u0, u); u1 = std::max(u1, u); zt = std::max(zt, p.z); zb = std::min(zb, p.z); } float L = u1 - u0; int nb = std::max(1, int(L / st.bay)); vec2 mid{(s.p[0].x + s.p[1].x) / 2, (s.p[0].y + s.p[1].y) / 2}; { vec3 c{0, 0, 0}; for (auto& p : s.p) c += p; mid = {c.x / s.p.size(), c.y / s.p.size()}; }
            bool party = L < 1.6f || roofAt({mid.x + n.x * .8f, mid.y + n.y * .8f}, int(k)) > zb + 3; size_t i0 = m.v.size(); m.tint = st.t; m.poly(s.p, M_CITYWALL); float low = zb; if (zb < b.z0 + .3f && L > .3f) { const float c = mid.x * n.x + mid.y * n.y + .15f; for (int q = 0, e = int(L) + 2; q <= e; q++) { const float u = mixf(u0, u1, float(q) / e), x = t.x * u + n.x * c, y = t.y * u + n.y * c; float z; if (groundAt(w, x, y, z)) low = std::min(low, z - .15f); } low = low > zb - .4f ? zb : std::max(low, zb - 3); /* smaller gaps are closed by the floors */ }      // where the ground falls below the foot in the city's model the wall goes down with it
            for (size_t i = i0; i < m.v.size(); i++) { auto& v = m.v[i]; if (low < zb && v.p.z < zb + .02f) v.p.z = low; v.u = (v.p.x * t.x + v.p.y * t.y - u0) / L * nb; v.v = (v.p.z - b.z0) / st.floor; v.ex[0] = uint8_t(clampf(L / nb * 40, 1, 255)); v.ex[1] = uint8_t(clampf(st.floor * 40, 1, 255)); v.ex[3] = uint8_t(st.kind | (st.shops ? 8 : 0) | (party ? 16 : 0)); }
            if (!party && Skyline::ready()) cityFront(w, b, st, t * u0 + vec2{n.x, n.y} * (mid.x * n.x + mid.y * n.y), t, {n.x, n.y}, L, zb, zt, hash2(b.bin, 78));
        }
    }
    m.tint = {};
}
// Back walls that a house with a file of its own left out: assets/world/walls.txt, written by --walls (holes.cpp); number and register of the house, one end and the other, foot and top. Brick and windows as the city round about has them.
void cityWalls(World& w) {
    std::vector<uint8_t> d; if (!readFile(assetPath("assets/world/walls.txt"), d)) return; d.push_back(0); auto& m = w.st; m.frame({0, 0, 0});
    for (char* c = reinterpret_cast<char*>(d.data()); c && *c; c = std::strchr(c, '\n'), c = c ? c + 1 : c) { int k, bin; float x0, y0, x1, y1, z0, z1; if (std::sscanf(c, "%d %d %f %f %f %f %f %f", &k, &bin, &x0, &y0, &x1, &y1, &z0, &z1) != 8 || k < 0 || size_t(k) >= w.bld.size() || w.bld[size_t(k)].bin != bin) continue;
        auto& b = w.bld[size_t(k)]; const Style st = styleOf(w, b, hash2(b.bin, 77)); const float L = length(vec2{x1 - x0, y1 - y0}); const int nb = std::max(1, int(L / st.bay)); const size_t i0 = m.v.size(); m.tint = st.t; m.quad({x0, y0, z0}, {x1, y1, z0}, {x1, y1, z1}, {x0, y0, z1}, M_CITYWALL);
        for (size_t i = i0; i < m.v.size(); i++) { auto& v = m.v[i]; v.u = length(vec2{v.p.x - x0, v.p.y - y0}) / L * nb; v.v = (v.p.z - b.z0) / st.floor; v.ex[0] = uint8_t(clampf(L / nb * 40, 1, 255)); v.ex[1] = uint8_t(clampf(st.floor * 40, 1, 255)); v.ex[3] = uint8_t(st.kind | (L < 1.6f ? 16 : 0)); } }
    m.tint = {};
}
void indoorsArk(Ark& a) { a(gRoom); }
