// Air conditioners: units in windows, cases of split systems, machines on roofs. The other files say where they stand (ac_window, dg_ac, ck_ac, ac_unit_roof, cl_split, cl_coil); here they get their shape, and every one
// its make, its age and its fit into the window it hangs in. The metal, its louvres seen from afar and all the dirt are painted by shaders/aircon.glsl.
// Sizes: the large unit is measured on the film of October 2023 (2290 s: 69 cm wide by the bricks beside it, 44 high, stands 40 out of the frame), the common ones follow the usual sizes of the trade for 5 to 24 thousand
// BTU an hour (41 x 31 to 66 x 44 cm). Makes, plates and letters are invented.
#include "campus.h"
#include "weather.h"
#include "bvh.h"
#include <algorithm>
#include <cmath>
#include <unordered_map>
namespace {
enum { CASE = 0, COIL, MESH, LOUVRE, PAN, LEAVES, SASHBAR, STRUT, BOARD, DARKNESS, SLAT, FAN = 11, PIPE = 13, FACE = 14 };      // parts, as in aircon.glsl
struct Body { float W, D, H, back; vec4 pn; }; const Body BODY[5] = {{.42f, .27f, .310f, .02f, {-.180f, .036f, .180f, .280f}}, {.48f, .33f, .330f, .02f, {-.215f, .026f, .215f, .304f}}, {.66f, .42f, .440f, .02f, {-.284f, .062f, .238f, .400f}}, {.60f, .38f, .390f, .02f, {-.272f, .040f, .272f, .358f}}, {.66f, .46f, .440f, .02f, {-.300f, .050f, .170f, .406f}}};      // as ALO, AHI, APN there
struct Maker {
    MeshBuilder b; int k = 0; bool dodge = false;
    uint32_t at(vec3 p, vec3 n, int part, float lit = 1, float u = 0, float v = 0) { const uint32_t i = b.vert(p, n, u, v, M_PAINT); auto& x = b.v[i]; x.ex[0] = 128; x.ex[1] = uint8_t(part * 8 + k); x.ex[2] = uint8_t(clampf(lit, .02f, 1) * 255); x.ex[3] = 246; x.u = u; x.v = v; return i; }
    void face(vec3 A, vec3 B, vec3 C, vec3 D, int part, float l0 = 1, float l1 = 1) { const vec3 n = normalize(cross(B - A, D - A)); const uint32_t i = at(A, n, part, l0); at(B, n, part, l0); at(C, n, part, l1); at(D, n, part, l1); b.i.insert(b.i.end(), {i, i + 1, i + 2, i, i + 2, i + 3}); }      // counter-clockwise from its front; l0 along A-B, l1 along D-C
    void fold(vec3 A, vec3 B, vec3 C, vec3 D, vec3 n0, vec3 n1, int part) { const uint32_t i = at(A, n0, part); at(B, n0, part); at(C, n1, part); at(D, n1, part); b.i.insert(b.i.end(), {i, i + 1, i + 2, i, i + 2, i + 3}); }      // a rounded fold between two faces
    void box(vec3 a, vec3 c, int part, int skip = 0, float lit = 1) {
        if (!(skip & 4)) face({a.x, a.y, a.z}, {c.x, a.y, a.z}, {c.x, a.y, c.z}, {a.x, a.y, c.z}, part, lit, lit); if (!(skip & 8)) face({c.x, c.y, a.z}, {a.x, c.y, a.z}, {a.x, c.y, c.z}, {c.x, c.y, c.z}, part, lit, lit); if (!(skip & 1)) face({a.x, c.y, a.z}, {a.x, a.y, a.z}, {a.x, a.y, c.z}, {a.x, c.y, c.z}, part, lit, lit);
        if (!(skip & 2)) face({c.x, a.y, a.z}, {c.x, c.y, a.z}, {c.x, c.y, c.z}, {c.x, a.y, c.z}, part, lit, lit); if (!(skip & 16)) face({a.x, c.y, a.z}, {c.x, c.y, a.z}, {c.x, a.y, a.z}, {a.x, a.y, a.z}, part, lit * .8f, lit * .8f); if (!(skip & 32)) face({a.x, a.y, c.z}, {c.x, a.y, c.z}, {c.x, c.y, c.z}, {a.x, c.y, c.z}, part, lit, lit); }
    void rod(std::vector<vec3> p, float r, int n, int part) { const uint32_t i0 = uint32_t(b.v.size()); b.tube(p, r, n, M_PAINT); for (size_t j = i0; j < b.v.size(); j++) { auto& x = b.v[j]; x.u = x.v = 0; x.ex[0] = 128; x.ex[1] = uint8_t(part * 8 + k); x.ex[2] = 255; x.ex[3] = 246; } }
    // the opening of an outer face at y = f, sunk by d: a ring of sheet round it and its folded edge
    void ring(float x0, float z0, float x1, float z1, vec4 q, float f, float d) {
        face({x0, f, z0}, {x1, f, z0}, {q.z, f, q.y}, {q.x, f, q.y}, CASE); face({x1, f, z0}, {x1, f, z1}, {q.z, f, q.w}, {q.z, f, q.y}, CASE); face({x1, f, z1}, {x0, f, z1}, {q.x, f, q.w}, {q.z, f, q.w}, CASE); face({x0, f, z1}, {x0, f, z0}, {q.x, f, q.y}, {q.x, f, q.w}, CASE);
        const float g = f + d; face({q.x, f, q.y}, {q.z, f, q.y}, {q.z, g, q.y}, {q.x, g, q.y}, CASE, 1, .6f); face({q.z, f, q.w}, {q.x, f, q.w}, {q.x, g, q.w}, {q.z, g, q.w}, CASE, .7f, .3f); face({q.x, f, q.w}, {q.x, f, q.y}, {q.x, g, q.y}, {q.x, g, q.w}, CASE, .9f, .5f); face({q.z, f, q.y}, {q.z, f, q.w}, {q.z, g, q.w}, {q.z, g, q.y}, CASE, .9f, .5f); }
};
void tilt(MeshBuilder& b) { for (auto& v : b.v) if (v.p.y < 0) v.p.z += v.p.y * .035f; }      // two degrees outwards: the water has to run off
void add(World& w, const char* n, const std::vector<float>& dist, const std::function<void(Maker&, int)>& f, int k, bool tilted, bool collide = false) {
    const int had = w.proto(n); Proto p; p.name = n; if (had >= 0) p = std::move(w.protos[size_t(had)]); p.nlod = int(dist.size()); p.collide = collide; p.ink.clear(); float r = .05f;
    for (int l = 0; l < 3; l++) { p.lod[l] = {}; if (l >= p.nlod) continue; Maker m; m.k = k; f(m, l); if (tilted) tilt(m.b); for (auto& v : m.b.v) r = std::max(r, length(v.p)); p.lod[l].v = std::move(m.b.v); p.lod[l].i = std::move(m.b.i); p.dist[l] = dist[size_t(l)]; }
    p.radius = r + (tilted ? .25f : 0); if (had >= 0) w.protos[size_t(had)] = std::move(p); else w.addProto(std::move(p));
}
// One in a window. y = 0 is the plane of the sash, z = 0 what it stands on. The leaves at its sides and the rail of the raised sash reach as far as the copy's half width says (none: 0); its half height moves that rail from the top of the unit under it.
void unit(Maker& m, int l) {
    const Body& B = BODY[m.k]; const float X = B.W / 2, f = -B.D, H = B.H, r = .007f; const vec4 q = m.dodge ? vec4{-.300f, .046f, .300f, .408f} : B.pn;
    if (l == 0) {
        m.ring(-X + r, r, X - r, H - r, q, f, m.k == 0 || m.k == 3 ? .024f : .013f); const vec3 F{0, -1, 0}, R{1, 0, 0}, U{0, 0, 1}, E{0, 0, -1}, Q{-1, 0, 0};
        m.fold({X - r, f, H - r}, {X - r, f, r}, {X, f + r, r}, {X, f + r, H - r}, F, R, CASE);
        m.fold({-X + r, f, r}, {-X + r, f, H - r}, {-X, f + r, H - r}, {-X, f + r, r}, F, Q, CASE);
        m.fold({-X + r, f, H - r}, {X - r, f, H - r}, {X - r, f + r, H}, {-X + r, f + r, H}, F, U, CASE); m.fold({X - r, f, r}, {-X + r, f, r}, {-X + r, f + r, 0}, {X - r, f + r, 0}, F, E, CASE);
        m.fold({X, f + r, H - r}, {X, B.back, H - r}, {X - r, B.back, H}, {X - r, f + r, H}, R, U, CASE); m.fold({-X, B.back, H - r}, {-X, f + r, H - r}, {-X + r, f + r, H}, {-X + r, B.back, H}, Q, U, CASE);
        m.b.tri({X - r, f, H - r}, {X, f + r, H - r}, {X - r, f + r, H}, M_PAINT); m.b.tri({-X + r, f, H - r}, {-X + r, f + r, H}, {-X, f + r, H - r}, M_PAINT); for (size_t j = m.b.v.size() - 6; j < m.b.v.size(); j++) { auto& v = m.b.v[j]; v.u = v.v = 0; v.ex[0] = 128; v.ex[1] = uint8_t(m.k); v.ex[2] = 255; v.ex[3] = 246; }
        m.face({X, f + r, 0}, {X, B.back, 0}, {X, B.back, H - r}, {X, f + r, H - r}, CASE); m.face({-X, B.back, 0}, {-X, f + r, 0}, {-X, f + r, H - r}, {-X, B.back, H - r}, CASE); m.face({-X + r, f + r, H}, {X - r, f + r, H}, {X - r, B.back, H}, {-X + r, B.back, H}, CASE);
        m.face({-X, B.back, 0}, {X, B.back, 0}, {X, f + r, 0}, {-X, f + r, 0}, PAN, .55f, .9f);
        if (m.k == 0 || m.k == 3) {      // louvres pressed out of the sheet, each a slope with its lip; the dark coil behind them
            const int n = m.k ? 9 : 11; const float P = (q.w - q.y) / float(n), d = m.k ? .018f : .013f; m.face({q.x, f + .024f, q.y}, {q.z, f + .024f, q.y}, {q.z, f + .024f, q.w}, {q.x, f + .024f, q.w}, DARKNESS);
            for (int j = 0; j < n; j++) { const float z = q.y + P * float(j), o = f - .003f, zl = z + P * .22f, zh = z + P * .92f; m.face({q.x, o, zl}, {q.z, o, zl}, {q.z, o + d, zh}, {q.x, o + d, zh}, SLAT, 1, .34f); m.face({q.x, o + .004f, zl - .003f}, {q.z, o + .004f, zl - .003f}, {q.z, o, zl}, {q.x, o, zl}, SLAT, .5f, .8f); }
            if (!m.k) for (float x : {-.062f, .062f}) m.box({x - .005f, f - .004f, q.y}, {x + .005f, f + .012f, q.w}, CASE, 8 | 16 | 32);
        } else if (m.k == 4) m.face({q.x, f + .013f, q.y}, {q.z, f + .013f, q.y}, {q.z, f + .013f, q.w}, {q.x, f + .013f, q.w}, DARKNESS); else m.face({q.x, f + .013f, q.y}, {q.z, f + .013f, q.y}, {q.z, f + .013f, q.w}, {q.x, f + .013f, q.w}, m.k == 2 ? MESH : COIL, .62f, .40f);
        if ((m.k == 2 || m.k == 4) && !m.dodge) { m.face({-X + .012f, f + .010f, -.030f}, {X - .012f, f + .010f, -.030f}, {X - .012f, f + .010f, .002f}, {-X + .012f, f + .010f, .002f}, PAN, .8f, .6f); m.face({X - .012f, f + .012f, -.030f}, {-X + .012f, f + .012f, -.030f}, {-X + .012f, f + .012f, .002f}, {X - .012f, f + .012f, .002f}, PAN, .4f, .4f); }      // the lip of its pan hangs below the case
    } else { m.face({-X, f, 0}, {X, f, 0}, {X, f, H}, {-X, f, H}, FACE); m.face({X, f, 0}, {X, B.back, 0}, {X, B.back, H}, {X, f, H}, CASE); m.face({-X, B.back, 0}, {-X, f, 0}, {-X, f, H}, {-X, B.back, H}, CASE); m.face({-X, f, H}, {X, f, H}, {X, B.back, H}, {-X, B.back, H}, CASE); m.face({-X, B.back, 0}, {X, B.back, 0}, {X, f, 0}, {-X, f, 0}, PAN, .6f, .9f); }
    if (m.k == 4 && l < 2) {      // before its mouth a scoop of sheet with four broad vanes, which turns the hot air away from the wall (October 2023, 2290 s, three times on one house)
        const float o = f - .085f, P = (q.w - q.y) / 4, e = .035f; for (float s : {-1.f, 1.f}) { const float x = s < 0 ? q.x : q.z, z0 = q.y - .01f, z1 = q.w + .004f; const vec3 a{x, f, z0}, b{x + s * e, o, z0 - .012f}, c{x + s * e * .5f, o + .012f, z1}, d{x, f, z1}; if (s < 0) { m.face(a, b, c, d, CASE, .8f, .9f); m.face(b, a, d, c, CASE, .5f, .4f); } else { m.face(b, a, d, c, CASE, .8f, .9f); m.face(a, b, c, d, CASE, .5f, .4f); } }
        for (int j = 0; j < 4; j++) { const float z = q.y + P * float(j), zl = z + .006f, zh = z + P * .86f, x0 = q.x - .018f, x1 = q.z + .018f, h0 = q.x - .004f, h1 = q.z + .004f; m.face({x0, o + .006f, zl}, {x1, o + .006f, zl}, {h1, f - .012f, zh}, {h0, f - .012f, zh}, SLAT, 1, .50f); m.face({x1, o + .008f, zl}, {x0, o + .008f, zl}, {h0, f - .010f, zh}, {h1, f - .010f, zh}, SLAT, .35f, .15f); if (l == 0) m.face({x0, o + .010f, zl - .010f}, {x1, o + .010f, zl - .010f}, {x1, o + .006f, zl}, {x0, o + .006f, zl}, SLAT, .7f, .9f); }
        if (l == 0) m.box({q.x - .012f, f - .010f, q.w}, {q.z + .012f, f + .001f, q.w + .012f}, CASE, 8);
    }
    // what carries it
    if (m.k >= 1 && l < 2 && !m.dodge) for (float s : {-1.f, 1.f}) { const float x = s * (X - .07f), e = f + .10f, zb = -.10f - .55f * B.D; if (l == 0) { m.box({x - .016f, e, -.034f}, {x + .016f, B.back, -.030f}, STRUT, 8, .7f); m.box({x + .012f, e, -.030f}, {x + .016f, B.back, -.002f}, STRUT, 8 | 16 | 32, .7f); if (m.k > 1) m.rod({{x, e + .02f, -.030f}, {x, .085f, zb}}, .010f, 6, STRUT); } else if (m.k > 1) m.face({x - .012f, .085f, zb}, {x + .012f, .085f, zb}, {x + .012f, e + .02f, -.03f}, {x - .012f, e + .02f, -.03f}, STRUT, .7f, .7f); }
    // the leaves and the rail of the sash over them (or under them)
    auto X_ = [&](float s, float t) { return s * X * (1 - t); };      // t: 0 at the case, 1 at the jamb
    auto leaf = [&](float s, float t0, float y0, float t1, float y1, float z0, float z1, int part, float l0, float l1) { const vec3 a{X_(s, t0), y0, 0}, c{X_(s, t1), y1, 0}; vec3 nn{s * (y1 - y0) * 30, -1, 0}; nn = normalize(nn); const uint32_t i = m.at(a + vec3{0, 0, z0}, nn, part, l0, s * t0); m.at(c + vec3{0, 0, z0}, nn, part, l1, s * t1); m.at(c + vec3{0, 0, z1}, nn, part, l1, s * t1); m.at(a + vec3{0, 0, z1}, nn, part, l0, s * t0); if (s > 0) m.b.i.insert(m.b.i.end(), {i, i + 1, i + 2, i, i + 2, i + 3}); else m.b.i.insert(m.b.i.end(), {i, i + 2, i + 1, i, i + 3, i + 2}); };
    for (float s : {-1.f, 1.f}) { if (l == 0 && m.k == 4) { leaf(s, 0, -.006f, 1, -.006f, 0, H, LEAVES, 1, 1); leaf(s, 0, -.012f, .16f, -.012f, .004f, H - .004f, LEAVES, 1, 1); } else if (l == 0) { for (int j = 0; j < 18; j++) leaf(s, j / 18.f, j & 1 ? -.008f : 0.f, (j + 1) / 18.f, j & 1 ? 0.f : -.008f, .012f, H - .012f, LEAVES, j & 1 ? 1.f : .45f, j & 1 ? .45f : 1.f); leaf(s, 0, -.013f, 1, -.013f, 0, .013f, LEAVES, 1, 1); leaf(s, 0, -.013f, 1, -.013f, H - .013f, H, LEAVES, 1, 1); } else if (l == 1) leaf(s, 0, -.004f, 1, -.004f, 0, H, LEAVES, .8f, .8f); }
    if (l == 2) { const uint32_t a = m.at({0, -.004f, 0}, {0, -1, 0}, LEAVES, .8f, -1); m.at({0, -.004f, 0}, {0, -1, 0}, LEAVES, .8f, 1); m.at({0, -.004f, H}, {0, -1, 0}, LEAVES, .8f, 1); m.at({0, -.004f, H}, {0, -1, 0}, LEAVES, .8f, -1); m.b.i.insert(m.b.i.end(), {a, a + 1, a + 2, a, a + 2, a + 3}); }
    const size_t rail = m.b.v.size();
    { const float y = -.022f, h = .046f; const uint32_t a = m.at({0, y, H}, {0, -1, 0}, SASHBAR, 1, -1, 1); m.at({0, y, H}, {0, -1, 0}, SASHBAR, 1, 1, 1); m.at({0, y, H + h}, {0, -1, 0}, SASHBAR, 1, 1, 1); m.at({0, y, H + h}, {0, -1, 0}, SASHBAR, 1, -1, 1); m.b.i.insert(m.b.i.end(), {a, a + 1, a + 2, a, a + 2, a + 3});
      if (l < 2) for (int t = 0; t < 2; t++) { const float z = H + h * float(t); const vec3 n{0, 0, t ? 1.f : -1.f}; const float ya = t ? y : .02f, yb = t ? .02f : y; const uint32_t c = m.at({0, ya, z}, n, SASHBAR, t ? 1 : .5f, -1, 1); m.at({0, ya, z}, n, SASHBAR, t ? 1 : .5f, 1, 1); m.at({0, yb, z}, n, SASHBAR, t ? 1 : .5f, 1, 1); m.at({0, yb, z}, n, SASHBAR, t ? 1 : .5f, -1, 1); m.b.i.insert(m.b.i.end(), {c, c + 1, c + 2, c, c + 2, c + 3}); } }
    for (size_t j = rail; j < m.b.v.size(); j++) { auto& v = m.b.v[j]; v.mat = M_SASH; v.c[0] = v.c[1] = v.c[2] = 255; v.ex[1] = v.ex[2] = 255; v.ex[3] = 0; }      // in the paint of its window
}
// Those over the doors of Dodge: a grille from edge to edge, the maker's plate in its middle, nothing under them (September film, 1612 to 1628 s)
void dodgeUnit(Maker& m, int l) { m.dodge = true; unit(m, l); }
float lot(const Inst& i, int n) { return float(hash2(int(std::floor(i.p.x * 20)) * 31 + int(std::floor(i.p.z * 20)), int(std::floor(i.p.y * 20)) * 17 + n * 7919) % 100003) / 100003.f; }
// Each unit that some file has put before a window finds this window, sits down between its jambs under the raised sash, and gets a make that fits, an age and its own number
void settleUnits(World& w) {
    struct Win { const Inst* i; int kind; }; std::unordered_map<uint64_t, std::vector<Win>> at; auto key = [](float x, float y) { return uint64_t(uint32_t(int(std::floor(x / 4)))) << 32 | uint32_t(int(std::floor(y / 4))); };
    for (size_t k = 0; k < w.protos.size(); k++) { const std::string& n = w.protos[k].name; const int kind = n == "win_dh" || n == "win_dh4" || n == "win_dh6" || n == "win_fixed" || n == "win_cas" ? 0 : n == "win_pair" ? 1 : n == "win_tri" ? 2 : -1; if (kind >= 0) for (auto& i : w.inst[k]) if (i.scale > .9f && i.scale < 1.1f) at[key(i.p.x, i.p.y)].push_back({&i, kind}); }
    std::vector<Inst> all; for (const char* n : {"ac_window", "dg_ac", "ck_ac"}) if (const int k = w.proto(n); k >= 0) { for (Inst i : w.inst[size_t(k)]) { i.ex[3] = n[0] == 'a' ? 0 : n[0] == 'd' ? 1 : 2; all.push_back(i); } w.inst[size_t(k)].clear(); }
    std::unordered_map<uint64_t, std::vector<vec3>> had; size_t fit = 0, twice = 0, count[5] = {}; int id[5]; for (int k = 0; k < 5; k++) id[k] = w.proto("air_" + std::to_string(k));
    const Building* white = w.byBin(1057032); const int sleeve = w.proto("air_sleeve"); size_t sl = 0;      // 1968, at 114th Street: dark grilles under some of its windows, cases in others (drone film, 20 s); its windows stand 13 cm behind the wall
    for (Inst i : all) {
        const float c = std::cos(i.yaw), s = std::sin(i.yaw); const int from = i.ex[3]; const Win* best = nullptr; float bd = .8f; for (int dx = -1; dx <= 1; dx++) for (int dy = -1; dy <= 1; dy++) if (auto f = at.find(key(i.p.x + 4.f * float(dx), i.p.y + 4.f * float(dy))); f != at.end()) for (auto& q : f->second) { const vec3 d = i.p - q.i->p; if (std::fabs(std::remainder(q.i->yaw - i.yaw, 2 * PI)) > .05f) continue; const float u = d.x * c + d.y * s, v = -d.x * s + d.y * c; if (std::fabs(u) > q.i->hw || std::fabs(v) > .6f || d.z < -q.i->hh - .15f || d.z > q.i->hh) continue; if (const float e = std::fabs(v) + .2f * std::fabs(u); e < bd) bd = e, best = &q; }
        float room = 9; bool upper = false; const Tint old{i.c[0], i.c[1], i.c[2]}; i.hw = i.hh = 0; if (from != 1 && !best) i.scale = 1; Tint sash{188, 188, 182};
        if (best && from != 2) { const Inst& q = *best->i; const vec3 d = i.p - q.p; float u = d.x * c + d.y * s, half; if (best->kind == 0) u = 0, half = q.hw - .062f; else if (best->kind == 1) half = (q.hw - .14f) / 2, u = (u < 0 ? -1.f : 1.f) * (q.hw + .02f) / 2; else { const float m = q.hw * .36f; if (std::fabs(u) < m) u = 0, half = m - .06f; else half = (q.hw - m - .12f) / 2, u = (u < 0 ? -1.f : 1.f) * (q.hw + m) / 2; }
            room = half; upper = d.z > -.25f; sash = {q.c[0], q.c[1], q.c[2]}; i.p = q.p + vec3{c * u - s * .002f, s * u + c * .002f, 0}; i.p.z = upper ? q.p.z + q.hh - .066f : q.p.z - q.hh + .070f; i.hw = half; i.scale = 1; fit++; }
        const float r = lot(i, 1), old_ = std::min(1.f, float(old.r - old.b) / 40.f + (old.r < 170 ? .4f : 0)); int k = from ? 2 : r < .30f ? 0 : r < .62f ? 1 : r < .83f ? 2 : r < .95f ? 3 : 4; while (k && BODY[k].W / 2 + .012f > room) k = k > 2 ? 1 : k - 1; if (BODY[k].W / 2 + .004f > room) { i.hw = 0; if (room < .16f) continue; }
        if (k < 1 && upper) k = BODY[1].W / 2 + .012f < room ? 1 : 0; if (upper) { i.p.z -= BODY[k].H; i.hh = -(BODY[k].H + .046f); } if (from == 1) i.scale = 1;
        auto& near = had[key(i.p.x, i.p.y)]; bool same = false; for (auto& p : near) same |= length(p - i.p) < .3f; if (same) { twice++; continue; } near.push_back(i.p);      // some windows were given one by two files
        if (white && best && !upper && lot(i, 21) < .6f && i.p.x > white->lo.x - .5f && i.p.x < white->hi.x + .5f && i.p.y > white->lo.y - .5f && i.p.y < white->hi.y + .5f) { i.p = i.p + vec3{s, -c, 0} * (.130f - BODY[4].D + .035f) - vec3{0, 0, .30f + BODY[4].H - .016f}; i.hw = i.hh = 0; i.seed = .002f + .995f * lot(i, 3); i.ex[0] = uint8_t(40 + 150 * lot(i, 2)); i.ex[1] = 60; i.ex[2] = 1; i.ex[3] = 0; w.inst[size_t(sleeve)].push_back(i); sl++; continue; }
        if (from == 1) { i.hw = i.hh = 0; i.seed = .002f + .995f * lot(i, 3); i.ex[0] = uint8_t(40 + 60 * lot(i, 2)); i.ex[1] = 200; i.ex[2] = 2; i.ex[3] = 0; w.inst[size_t(w.proto("air_dodge"))].push_back(i); continue; }
        const float a = lot(i, 2); i.seed = .002f + .995f * lot(i, 3); i.ex[0] = uint8_t(255 * clampf((k == 3 ? .36f : .16f) + (k == 3 ? .40f : .62f) * a * a + .15f * std::max(0.f, old_), 0, .84f)); i.ex[1] = uint8_t(255 * (upper ? .7f : .25f * lot(i, 4))); i.ex[2] = i.ex[3] = 0; i.c[0] = sash.r; i.c[1] = sash.g; i.c[2] = sash.b; i.c[3] = 255; w.inst[size_t(id[k])].push_back(i); count[k]++;
    }
    fprintf(stderr, "air conditioners: %zu, %zu fitted into their windows, %zu were there twice, %zu in sleeves through the wall; makes %zu %zu %zu %zu %zu\n", all.size() - twice, fit, twice, sl, count[0], count[1], count[2], count[3], count[4]);
}
// a round of n corners about c in the plane of a and b, with the fan the shader draws into it; its raised rim, seen from outside
void disc(Maker& m, vec3 c, vec3 a, vec3 b, vec3 n, float r, int N, float lip) {
    const uint32_t i0 = m.at(c, n, FAN, 1); auto P = [&](int j, float q, float h) { const float t = 2 * PI * float(j) / float(N); return c + a * (q * std::cos(t)) + b * (q * std::sin(t)) + n * h; };
    for (int j = 0; j <= N; j++) { const float t = 2 * PI * float(j) / float(N); m.at(P(j, r, 0), n, FAN, 1, std::cos(t), std::sin(t)); } for (int j = 0; j < N; j++) m.b.i.insert(m.b.i.end(), {i0, i0 + 1 + uint32_t(j), i0 + 2 + uint32_t(j)}); if (lip <= 0) return;
    for (int j = 0; j < N; j++) { m.face(P(j, r + .028f, 0), P(j + 1, r + .028f, 0), P(j + 1, r + .014f, lip), P(j, r + .014f, lip), CASE, .8f, 1); m.face(P(j, r + .014f, lip), P(j + 1, r + .014f, lip), P(j + 1, r, 0), P(j, r, 0), CASE, 1, .5f); }
}
void plain(Maker& m, vec3 a, vec3 c, int side, bool frontOnly = false) {      // a case without its bottom, its four sides of one kind
    m.face({a.x, a.y, a.z}, {c.x, a.y, a.z}, {c.x, a.y, c.z}, {a.x, a.y, c.z}, side); if (!frontOnly) m.face({c.x, c.y, a.z}, {a.x, c.y, a.z}, {a.x, c.y, c.z}, {c.x, c.y, c.z}, side); m.face({a.x, c.y, a.z}, {a.x, a.y, a.z}, {a.x, a.y, c.z}, {a.x, c.y, c.z}, side); m.face({c.x, a.y, a.z}, {c.x, c.y, a.z}, {c.x, c.y, c.z}, {c.x, a.y, c.z}, side);
}
// The machine of a flat roof: coils on four sides behind wires, a hood with the fan under its guard, on two sleepers; box of its switch and the lagged pipes
void roofUnit(Maker& m, int l) {
    const float X = .525f, z0 = .10f, z1 = .98f, h = .86f; const vec3 c{0, 0, z1 + .002f}, A{1, 0, 0}, B{0, 1, 0}, U{0, 0, 1};
    if (l < 2) for (float s : {-1.f, 1.f}) m.box({-X - .06f, s * .38f - .05f, 0}, {X + .06f, s * .38f + .05f, z0}, BOARD, l ? 16 | 32 : 16);
    if (l == 0) { const float d = .022f; plain(m, {-X + d, -X + d, z0 + .04f}, {X - d, X - d, h}, COIL); m.box({-X, -X, h}, {X, X, z1}, CASE, 0, 1); m.box({-X, -X, z0}, {X, X, z0 + .055f}, PAN); for (float x : {-1.f, 1.f}) for (float y : {-1.f, 1.f}) { const float w = .060f; m.box({std::min(x * X, x * (X - w)), std::min(y * X, y * (X - w)), z0 + .055f}, {std::max(x * X, x * (X - w)), std::max(y * X, y * (X - w)), h}, CASE, 48, .9f); }
        disc(m, c, A, B, U, .42f, 28, .030f); m.box({X, -.20f, .34f}, {X + .09f, .06f, .66f}, CASE, 1); m.rod({{X + .045f, .20f, .36f}, {X + .16f, .22f, .30f}, {X + .20f, .24f, .12f}, {X + .20f, .52f, .045f}, {X + .20f, .95f, .035f}}, .028f, 7, PIPE); m.rod({{X + .045f, -.06f, .36f}, {X + .06f, -.07f, .10f}, {X + .07f, .95f, .03f}}, .014f, 5, STRUT); }
    else { plain(m, {-X, -X, z0}, {X, X, z1}, FACE); if (l == 1) { m.face({-X, -X, z1}, {X, -X, z1}, {X, X, z1}, {-X, X, z1}, CASE); disc(m, c, A, B, U, .42f, 14, 0); m.box({X, -.20f, .34f}, {X + .09f, .06f, .66f}, CASE, 1 | 8 | 16); } else { const float k = X / .42f; const uint32_t i = m.at({-X, -X, z1}, U, FAN, 1, -k, -k); m.at({X, -X, z1}, U, FAN, 1, k, -k); m.at({X, X, z1}, U, FAN, 1, k, k); m.at({-X, X, z1}, U, FAN, 1, -k, k); m.b.i.insert(m.b.i.end(), {i, i + 1, i + 2, i, i + 2, i + 3}); } }
}
// The outdoor case of a split system as it stands before the basement of Hartley and on the ledge at Broadway and 116th Street (October 2023, 700 and 2290 s): a lid with its seam, a round mouth left of the middle, feet, pipes in black lagging
void splitUnit(Maker& m, int l) {
    const float X = .46f, Y = .165f, z0 = .09f, z1 = .89f, r = .012f; const vec3 c{-.105f, -Y - .003f, .475f}, A{1, 0, 0}, U{0, 0, 1}, F{0, -1, 0};
    if (l == 0) { const vec3 R{1, 0, 0}, Q{-1, 0, 0}, K{0, 1, 0}; m.face({-X + r, -Y, z0}, {X - r, -Y, z0}, {X - r, -Y, z1 - r}, {-X + r, -Y, z1 - r}, CASE); m.face({X - r, Y, z0}, {-X + r, Y, z0}, {-X + r, Y, z1 - r}, {X - r, Y, z1 - r}, CASE); m.face({X, -Y + r, z0}, {X, Y - r, z0}, {X, Y - r, z1 - r}, {X, -Y + r, z1 - r}, CASE); m.face({-X, Y - r, z0}, {-X, -Y + r, z0}, {-X, -Y + r, z1 - r}, {-X, Y - r, z1 - r}, CASE); m.face({-X + r, -Y + r, z1}, {X - r, -Y + r, z1}, {X - r, Y - r, z1}, {-X + r, Y - r, z1}, CASE); m.face({-X, Y, z0}, {X, Y, z0}, {X, -Y, z0}, {-X, -Y, z0}, PAN, .5f, .7f);
        m.fold({X - r, -Y, z1 - r}, {X - r, -Y, z0}, {X, -Y + r, z0}, {X, -Y + r, z1 - r}, F, R, CASE); m.fold({-X + r, -Y, z0}, {-X + r, -Y, z1 - r}, {-X, -Y + r, z1 - r}, {-X, -Y + r, z0}, F, Q, CASE); m.fold({X, Y - r, z1 - r}, {X, Y - r, z0}, {X - r, Y, z0}, {X - r, Y, z1 - r}, R, K, CASE); m.fold({-X, Y - r, z0}, {-X, Y - r, z1 - r}, {-X + r, Y, z1 - r}, {-X + r, Y, z0}, Q, K, CASE);
        m.fold({-X + r, -Y, z1 - r}, {X - r, -Y, z1 - r}, {X - r, -Y + r, z1}, {-X + r, -Y + r, z1}, F, U, CASE); m.fold({X - r, Y, z1 - r}, {-X + r, Y, z1 - r}, {-X + r, Y - r, z1}, {X - r, Y - r, z1}, K, U, CASE); m.fold({X, -Y + r, z1 - r}, {X, Y - r, z1 - r}, {X - r, Y - r, z1}, {X - r, -Y + r, z1}, R, U, CASE); m.fold({-X, Y - r, z1 - r}, {-X, -Y + r, z1 - r}, {-X + r, -Y + r, z1}, {-X + r, Y - r, z1}, Q, U, CASE);
        disc(m, c, A, U, F, .285f, 36, .012f); for (float x : {-.32f, .32f}) m.box({x - .03f, -Y - .012f, 0}, {x + .03f, Y + .012f, z0}, STRUT, 48); m.box({X, -.055f, .20f}, {X + .055f, .125f, .47f}, CASE, 1); for (int k = 0; k < 2; k++) { const float o = .035f * float(k); m.b.tint = {0, 0, 0}; m.rod({{X + .025f, .02f + o, .23f + o}, {X + .12f, .04f + o, .15f}, {X + .15f + o, .14f, .16f}, {X + .13f + o, Y + .08f, .45f}, {X + .11f + o, Y + .10f, 1.02f}}, .017f - .005f * float(k), 6, PIPE); } }
    else { plain(m, {-X, -Y, z0}, {X, Y, z1}, CASE); m.face({-X, -Y, z1}, {X, -Y, z1}, {X, Y, z1}, {-X, Y, z1}, CASE); disc(m, c, A, U, F, .285f, l == 1 ? 16 : 8, 0); if (l == 1) { for (float x : {-.32f, .32f}) m.box({x - .03f, -Y - .012f, 0}, {x + .03f, Y + .012f, z0}, STRUT, 48); m.box({X, -.055f, .20f}, {X + .055f, .125f, .47f}, CASE, 1 | 8 | 16); m.b.tint = {0, 0, 0}; m.rod({{X + .025f, .04f, .24f}, {X + .14f, .10f, .15f}, {X + .13f, Y + .10f, 1.02f}}, .02f, 3, PIPE); } }
}
// A unit in a sleeve through the wall under the window, as the white house at 114th Street and Amsterdam Avenue has them: only its grille is seen, 35 mm before the bricks. It stands in the frame of make 4, whose outer face it wears; y = -.425 is the wall
void sleeveUnit(Maker& m, int l) {
    const Body& B = BODY[4]; const float X = B.W / 2, f = -B.D, H = B.H, w = f + .035f; vec4 q = B.pn; q.z = .300f;
    if (l == 0) { m.ring(-X, 0, X, H, q, f, .026f); m.face({q.x, f + .026f, q.y}, {q.z, f + .026f, q.y}, {q.z, f + .026f, q.w}, {q.x, f + .026f, q.w}, DARKNESS); const int n = 14; const float P = (q.w - q.y) / float(n); for (int j = 0; j < n; j++) { const float z = q.y + P * float(j); m.face({q.x, f + .004f, z + P * .15f}, {q.z, f + .004f, z + P * .15f}, {q.z, f + .022f, z + P * .85f}, {q.x, f + .022f, z + P * .85f}, SLAT, 1, .35f); m.face({q.x, f + .007f, z + P * .02f}, {q.z, f + .007f, z + P * .02f}, {q.z, f + .004f, z + P * .15f}, {q.x, f + .004f, z + P * .15f}, SLAT, .5f, .8f); } m.box({-.004f, f + .001f, q.y}, {.004f, f + .02f, q.w}, CASE, 8 | 16 | 32); }
    else m.face({-X, f, 0}, {X, f, 0}, {X, f, H}, {-X, f, H}, FACE);
    m.box({-X, f, 0}, {X, w, H}, CASE, l == 2 ? 4 | 8 | 16 : 4 | 8);
}
// The big one of the row before Hartley: grey, its coil open to the sides, one wide mouth
void bigUnit(Maker& m, int l) {
    const float X = .66f, Y = .30f, z0 = .09f, z1 = 1.01f; const vec3 c{-.17f, -Y - .003f, .54f}; for (float x : {-.46f, .46f}) if (l < 2) m.box({x - .04f, -Y - .02f, 0}, {x + .04f, Y + .02f, z0}, STRUT, 48);
    m.face({-X, -Y, z0}, {X, -Y, z0}, {X, -Y, z1}, {-X, -Y, z1}, CASE); m.face({X, Y, z0}, {-X, Y, z0}, {-X, Y, z1}, {X, Y, z1}, CASE); for (float s : {-1.f, 1.f}) { const float y0 = s > 0 ? -Y : Y, y1 = -y0; m.face({s * X, y0, z0}, {s * X, y1, z0}, {s * X, y1, z1}, {s * X, y0, z1}, CASE); if (l < 2) { const float e = s * (X + .003f), i0 = y0 * .86f, i1 = y1 * .86f; m.face({e, i0, z0 + .07f}, {e, i1, z0 + .07f}, {e, i1, z1 - .09f}, {e, i0, z1 - .09f}, COIL, .8f, .6f); } }
    if (l == 0) m.box({-X - .012f, -Y - .012f, z1 - .035f}, {X + .012f, Y + .012f, z1}, CASE); else m.face({-X, -Y, z1}, {X, -Y, z1}, {X, Y, z1}, {-X, Y, z1}, CASE);
    disc(m, c, {1, 0, 0}, {0, 0, 1}, {0, -1, 0}, .36f, l == 0 ? 40 : l == 1 ? 16 : 8, l == 0 ? .014f : 0); if (l == 0) { m.box({X, -.08f, .24f}, {X + .06f, .14f, .56f}, CASE, 1); m.b.tint = {0, 0, 0}; m.rod({{X + .03f, .04f, .26f}, {X + .13f, .06f, .16f}, {X + .14f, .16f, .18f}, {X + .12f, Y + .10f, .5f}, {X + .10f, Y + .12f, 1.1f}}, .02f, 6, PIPE); }
}
void own(World& w, const char* n, float most) { const int k = w.proto(n); if (k < 0) return; for (Inst& i : w.inst[size_t(k)]) { i.seed = .002f + .995f * lot(i, 3); i.ex[0] = uint8_t(255 * (.10f + most * lot(i, 2))); i.ex[1] = 0; i.ex[2] = i.ex[3] = 0; } }
void build(World& w) {
    if (const char* e = getenv("AIRCON"); e && *e == '0') return;      // the plain ones of before, to compare
    static const char* names[5] = {"air_0", "air_1", "air_2", "air_3", "air_4"}; for (int k = 0; k < 5; k++) add(w, names[k], {9, 40, 350}, unit, k, true);
    add(w, "air_sleeve", {8, 35, 300}, sleeveUnit, 4, true); add(w, "air_dodge", {9, 40, 350}, dodgeUnit, 2, true); settleUnits(w); add(w, "ac_unit_roof", {25, 80, 500}, roofUnit, 5, false, true); add(w, "cl_split", {14, 45, 160}, splitUnit, 6, false, true); add(w, "cl_coil", {14, 45, 160}, bigUnit, 7, false, true); own(w, "ac_unit_roof", .75f); own(w, "cl_split", .28f); own(w, "cl_coil", .28f);
    if (const int k = w.proto("ac_unit_roof"); k >= 0) for (Inst& i : w.inst[size_t(k)]) if (std::fabs(i.scale - 1) < .01f) i.scale = .86f + .30f * lot(i, 5);
    if (getenv("AIRCON")) for (auto& P : w.protos) if (P.name.compare(0, 4, "air_") == 0 || P.name == "ac_unit_roof" || P.name == "cl_split" || P.name == "cl_coil") { const int k = w.proto(P.name); printf("AC %s %zu copies, %zu %zu %zu triangles up to %.0f %.0f %.0f\n", P.name.c_str(), w.inst[size_t(k)].size(), P.lod[0].i.size() / 3, P.lod[1].i.size() / 3, P.lod[2].i.size() / 3, P.dist[0], P.dist[1], P.dist[2]);
        for (auto& i : w.inst[size_t(k)]) printf("AT %s %.2f %.2f %.2f yaw %.0f hw %.2f hh %.2f age %d above %.1f\n", P.name.c_str(), i.p.x, i.p.y, i.p.z, i.yaw * 180 / PI, i.hw, i.hh, i.ex[0], i.p.z - w.terrain.at(i.p.x + 1.5f * std::sin(i.yaw), i.p.y - 1.5f * std::cos(i.yaw))); }
}
Own reg({}, build, 2, "z_aircon.cpp");      // after everybody who puts one somewhere
}
// What they leave on the wall: under each a grey wash as wide as the case, where its water drips or its pan rusts through a run of brown. Traced down over sill and wall, so that it lies on whatever stands there and ends where the wall ends.
void airMarks(World& w, const Bvh& bv) {
    size_t n = 0; const int sleeve = w.proto("air_sleeve");
    for (int k = 0; k < 6; k++) { const int id = w.proto(k < 5 ? "air_" + std::to_string(k) : "air_sleeve"); if (id < 0) continue; const Body& B = BODY[std::min(k, 4)];
        for (const Inst& i : w.inst[size_t(id)]) {
            if (std::fabs(i.p.x) > 335 || std::fabs(i.p.y) > 425 || i.hh < 0) continue; const vec3 r{std::cos(i.yaw), std::sin(i.yaw), 0}, o{std::sin(i.yaw), -std::cos(i.yaw), 0}; const float age = i.ex[0] / 255.f, L = .45f + 1.3f * lot(i, 11) * (.4f + age);
            auto run = [&](float x, float hw, float len, int kind, float s, Tint t, int seed) {
                const float out = .75f; float was = -1, from = 0; auto end = [&](float z) { if (was >= 0 && z - from > .07f) { stain(w, i.p + r * x + o * (out - was) - vec3{0, 0, .03f}, i.yaw, hw, len, kind, s, t, seed, from, std::min(z, len)); n++; } };
                float z = 0; for (; z <= len + .001f; z += .04f) { float d = -1; bool flat = true; for (float e : {0.f, -1.f, 1.f}) { Bvh::Hit h; if (!bv.trace(i.p + r * (x + e * hw) + o * out - vec3{0, 0, .03f + z}, o * -1.f, 1.5f, h) || std::fabs(std::fabs(dot(h.n, o)) - 1) > .01f) { flat = false; break; } if (d < 0) d = h.t; else if (std::fabs(h.t - d) > .004f) { flat = false; break; } }
                    if (!flat) d = -1; if (was >= 0 && std::fabs(d - was) > .004f) { end(z - .04f); was = -1; } if (was < 0 && d >= 0) was = d, from = z; } end(z - .04f); };
            const float q = lot(i, 12), X = B.W / 2; run(0, X * (.8f + .3f * q), L, STAIN_WASH, .22f + .45f * age, {136, 130, 118}, int(255 * lot(i, 13))); if (q < .45f + .4f * age) { const float x = (lot(i, 14) < .5f ? -1.f : 1.f) * X * (.35f + .5f * lot(i, 15)); const bool rust = age > .38f && lot(i, 16) < .75f; run(x, rust ? .075f : .10f, L * (.8f + .5f * lot(i, 17)), rust || q < .3f ? STAIN_RUN : STAIN_DRIPS, rust ? .30f + .50f * age : .45f, rust ? Tint{188, 138, 92} : Tint{122, 120, 108}, int(255 * lot(i, 18))); }
        } }
    fprintf(stderr, "air conditioners: %zu marks on walls and sills\n", n);
}
