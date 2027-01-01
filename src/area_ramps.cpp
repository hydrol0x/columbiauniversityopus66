// Kerb ramps at the crossings (tools/city_walks.py shapes the ground and lists them in assets/world/ramps.bin): the studded mats behind the kerb, six feet by two, of three square plates of moulded plastic
// screwed to the concrete, brick red at most corners, yellow at some. No film shows one near by: measures after the city's standard (domes 23 mm wide, 5 mm high, every 61 mm).
#include "campus.h"
#include "core.h"
#include "lowkerbs.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstring>
#include <map>
#include <string>
bool groundAt(const World& w, float x, float y, float& z);      // world.cpp
bool kerbJoined(vec2 p);      // area_kerbjoins.cpp
namespace {
const float SIDE = .61f, STEP = .061f, THICK = .0045f, BACK = .31f;      // the mat begins behind the kerb stone
// a plate that leans by a along x and by b along y (rise for each metre): the ground of no two ramps is alike, but one in seventy a hundredth apart serves them all
void plate(MeshBuilder& m, int lod, float a, float b) {
    const float h = SIDE / 2 - .0015f, c = .008f; const vec3 n = normalize(vec3{-a, -b, 1}); auto at = [&](float x, float y, float z) { return vec3{x, y, a * x + b * y + z}; };
    const vec2 q[4] = {{-1, -1}, {1, -1}, {1, 1}, {-1, 1}}; m.tint = {216, 214, 212}; m.quad(at(-h + c, -h + c, THICK), at(h - c, -h + c, THICK), at(h - c, h - c, THICK), at(-h + c, h - c, THICK), M_PAINT);
    m.tint = {}; for (int k = 0; k < 4; k++) { const vec2 s = q[k], e = q[(k + 1) % 4]; m.quad(at(s.x * h, s.y * h, -.026f), at(e.x * h, e.y * h, -.026f), at(e.x * (h - c), e.y * (h - c), THICK), at(s.x * (h - c), s.y * (h - c), THICK), M_PAINT); }
    if (lod > 1) return; const int S = lod ? 4 : 8; const float r0 = .0125f, r1 = .0065f, H = .005f;
    for (int j = 0; j < 10; j++) for (int i = 0; i < 10; i++) {
        const float x = (i - 4.5f) * STEP, y = (j - 4.5f) * STEP; uint32_t v[16], t = 0;
        for (int k = 0; k < S; k++) { const float w = 2 * PI * (k + .5f) / S, u = std::cos(w), o = std::sin(w); m.tint = {120, 116, 112}; v[k] = m.vert(at(x + u * r0, y + o * r0, THICK), normalize(n + vec3{u, o, 0} * .75f), x, y, M_PAINT); m.tint = {}; v[k + 8] = m.vert(at(x + u * r1, y + o * r1, THICK + H), normalize(n + vec3{u, o, 0} * .35f), x, y, M_PAINT); }
        t = m.vert(at(x, y, THICK + H + .0006f), n, x, y, M_PAINT); for (int k = 0; k < S; k++) { const int e = (k + 1) % S; m.i.insert(m.i.end(), {v[k], v[e], v[e + 8], v[k], v[e + 8], v[k + 8], v[k + 8], v[e + 8], t}); }
    }
}
struct Ramp { vec2 o, in; };
const std::vector<Ramp>& cooked() {
    static const std::vector<Ramp> R = [] { std::vector<Ramp> r; std::vector<uint8_t> d; int n = 0; if (!readFile(assetPath("assets/world/ramps.bin"), d) || d.size() < 4) { fprintf(stderr, "missing assets/world/ramps.bin\n"); return r; } memcpy(&n, &d[0], 4); for (int k = 0; k < n && 20 + size_t(k) * 16 <= d.size(); k++) { float q[4]; memcpy(q, &d[4 + size_t(k) * 16], 16); r.push_back({{q[0], q[1]}, {q[2], q[3]}}); } return r; }(); return R;
}
// and with those laid when the world was loaded (area_lowkerbs.cpp)
std::vector<Ramp> ramps(bool plates = false) { std::vector<Ramp> r = cooked(); for (auto& q : lowKerbsAdded()) if (q.kind != 2) { if (!plates || q.kind == 0) r.push_back({q.o, q.in}); } else if (!plates) { const int n = int(q.half / 1.6f) + 1; for (int i = 0; i < n; i++) r.push_back({q.o + vec2{q.in.y, -q.in.x} * (n > 1 ? (q.half - .8f) * (2.f * i / (n - 1) - 1) : 0), q.in}); } return r; }      // a drive counts over its whole breadth
Tint shade(int k, vec2 o) { const float lot = hashf(int(std::floor(o.x / 24)), int(std::floor(o.y / 24))), old = hashf(k * 7 + 3, 41); Tint t = lot < .72f ? Tint{158, 74, 58} : lot < .90f ? Tint{206, 160, 62} : Tint{112, 84, 70}; const float g = .86f + .22f * old; return {uint8_t(t.r * g), uint8_t(t.g * g), uint8_t(t.b * g)}; }      // both ramps of a corner were laid together
bool lay(World& w, vec2 c, vec2 u, vec2 in, Tint t, int& made) {      // one plate on the ground there; u: along the kerb, in: away from it
    for (size_t k = 0; k < w.protos.size(); k++) if (w.protos[k].name.rfind("studmat_", 0) == 0) for (auto& i : w.inst[k]) if (length(vec2{i.p.x - c.x, i.p.y - c.y}) < .5f) return false;      // there is one already: the islands of Broadway have a hand of their own
    const float e = .24f, yaw = std::atan2(u.y, u.x);
    float z, x0, x1, y0, y1; if (!groundAt(w, c.x, c.y, z) || !groundAt(w, c.x - u.x * e, c.y - u.y * e, x0) || !groundAt(w, c.x + u.x * e, c.y + u.y * e, x1) || !groundAt(w, c.x - in.x * e, c.y - in.y * e, y0) || !groundAt(w, c.x + in.x * e, c.y + in.y * e, y1)) return false;
    if (std::fabs(x1 - x0) > .10f || std::fabs(y1 - y0) > .14f || std::fabs(x0 + x1 + y0 + y1 - 4 * z) > .05f) return false;      // something else was built here
    const int a = int(std::lround((x1 - x0) / (2 * e) / .0075f)), b = int(std::lround((y1 - y0) / (2 * e) / .015f)); char nm[32]; snprintf(nm, sizeof nm, "studmat_%d_%d", a, b);
    if (w.proto(nm) < 0) { const float A = a * .0075f, B = b * .015f; Proto p; p.name = nm; p.nlod = 3; p.dist[0] = 11; p.dist[1] = 26; p.dist[2] = 160; p.radius = .5f; p.shadow = false; for (int l = 0; l < 3; l++) { MeshBuilder m; plate(m, l, A, B); for (auto& v : m.v) { v.ex[0] = 128; v.ex[1] = 255; } /* painted by the instance */ p.lod[l].v = m.v; p.lod[l].i = m.i; } w.addProto(std::move(p)); made++; }
    float base = (x0 + x1 + y0 + y1 + 2 * z) / 6, up = 0; for (float i : {-1.f, 0.f, 1.f}) for (float j : {-1.f, 0.f, 1.f}) { const float x = i * (SIDE / 2 - .004f), y = j * (SIDE / 2 - .004f); float g; if (groundAt(w, c.x + u.x * x + in.x * y, c.y + u.y * x + in.y * y, g)) up = std::max(up, g + .0016f - (base + a * .0075f * x + b * .015f * y + THICK)); }
    w.put(nm, {c.x, c.y, base + std::min(up, .016f)}, yaw, 0, 0, t); return true;      // where the ground bends up under it the plate lies on its corners, or they would drown
}
void mats(World& w) {
    const auto R = ramps(true); int put = 0, made = 0;
    for (int k = 0; k < int(R.size()); k++) {
        const vec2 in = R[size_t(k)].in, u{in.y, -in.x}; vec2 o = R[size_t(k)].o;
        if (kerbJoined(o)) { float best = .7f, by = 0; for (size_t f = 0; f + 3 < w.curbFaces.size(); f += 4) { const vec3 &p = w.curbFaces[f], &q = w.curbFaces[f + 1]; const vec2 a{p.x - o.x, p.y - o.y}, d{q.x - p.x, q.y - p.y}; const float D = cross(d, in); if (std::fabs(D) < 1e-6f) continue; const float t = -cross(a, in) / D, s = dot(a + d * t, in); if (t < 0 || t > 1 || std::fabs(s) > best) continue; best = std::fabs(s); by = s; } o = o + in * (by + .03f); }      // the kerb was moved there: area_kerbjoins.cpp
        const Tint t = shade(k, o);
        // the kerb bends away under a corner of the row: the row goes back a little, or that plate is left out
        auto over = [&](vec2 c) { for (float x : {-.5f, .5f}) { const vec2 q = c + u * (SIDE * x) - in * (SIDE / 2); for (size_t f = 0; f + 3 < w.curbFaces.size(); f += 4) { const vec3 &a = w.curbFaces[f], &b = w.curbFaces[f + 1]; if (std::fabs(a.x - q.x) > 3 || std::fabs(a.y - q.y) > 3) continue; const vec2 d{b.x - a.x, b.y - a.y}, r{q.x - a.x, q.y - a.y}; const float t = clampf(dot(r, d) / std::max(1e-6f, dot(d, d)), 0, 1); if (length(r - d * t) < .15f || (length(r - d * t) < .6f && cross(d, r) * cross(d, in) < 0)) return true; } } return false; };
        const bool own = size_t(k) >= cooked().size(); float back = BACK; if (own) for (; back < BACK + .5f; back += .06f) { int n = 0; for (int i = -1; i <= 1; i++) n += over(o + in * (back + SIDE / 2) + u * (SIDE * i)); if (!n) break; } if (back >= BACK + .5f) back = BACK;
        for (int i = -1; i <= 1; i++) {
            const vec2 c = o + in * (back + SIDE / 2) + u * (SIDE * i); if ((own || kerbJoined(c)) && over(c)) continue;
            put += lay(w, c, u, in, t, made);
        }
    }
    fprintf(stderr, "kerb ramps: %zu, %d studded plates in %d slopes\n", R.size(), put, made);
}
// What the city's lists put on a ramp stands beside it: baskets, boxes and hydrants a hand's breadth clear of its flares, poles, lamps and trees off its slab, each with all that hangs on it.
void clear(World& w) {
    auto has = [](const std::string& s, std::initializer_list<const char*> L) { for (const char* q : L) if (s.rfind(q, 0) == 0) return true; return false; };
    auto small = [&](const std::string& s) { return has(s, {"hydrant", "muni_meter", "mailbox", "newsbox", "bike_rack", "bk_fixed", "trash", "parking_", "bw_drum"}); }; auto tall = [&](const std::string& s) { return has(s, {"nyc_signal", "street_pole", "nyc_lamp", "avenue_lamp", "avenue_pole", "avenue_mast", "sig_", "bole_"}); }; auto stays = [&](const std::string& s) { return s == "cl_paper" || s == "cl_butts" || s == "cl_can" || s == "cl_cup" || s == "cl_coal" || s == "cl_sticker" || has(s, {"grass", "studmat"}); };
    const auto R = ramps(); auto on = [&](vec2 p, float wide) { for (auto& r : R) { const vec2 d = p - r.o, u{r.in.y, -r.in.x}; if (std::fabs(dot(d, u)) < wide && dot(d, r.in) > -.15f && dot(d, r.in) < 1.95f) return &r; } return static_cast<const Ramp*>(nullptr); };
    struct Move { vec2 at, to; }; std::vector<Move> M; std::vector<vec2> stand; struct Pit { vec2 c, u; float s; }; std::vector<Pit> pits; std::vector<std::pair<vec2, bool>> todo;
    for (size_t k = 0; k < w.protos.size(); k++) { const std::string& s = w.protos[k].name; const bool a = small(s), b = tall(s); if (has(s, {"planter_tree_pit"})) for (auto& i : w.inst[k]) pits.push_back({{i.p.x, i.p.y}, {std::cos(i.yaw), std::sin(i.yaw)}, i.scale}); if (!a && !b) continue; for (auto& i : w.inst[k]) { const vec2 p{i.p.x, i.p.y}; if (std::fabs(i.p.z - w.groundZ(p.x, p.y)) > .6f) continue; bool known = false; for (auto& q : todo) known |= length(q.first - p) < .45f; if (on(p, a ? 2.15f : 1.2f)) { if (!known) todo.push_back({p, a}); } else stand.push_back(p); } }
    auto& W = w.ground["sidewalk"]; auto walk = [&](vec2 p) { for (auto& t : W) { if (std::min({t.a.x, t.b.x, t.c.x}) > p.x || std::max({t.a.x, t.b.x, t.c.x}) < p.x || std::min({t.a.y, t.b.y, t.c.y}) > p.y || std::max({t.a.y, t.b.y, t.c.y}) < p.y) continue; auto e = [&](const vec3& a, const vec3& b) { return (b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x); }; const float x = e(t.a, t.b), y = e(t.b, t.c), z = e(t.c, t.a); if ((x >= 0 && y >= 0 && z >= 0) || (x <= 0 && y <= 0 && z <= 0)) return true; } return false; };
    int left = 0; for (auto& q : todo) {
        const vec2 p = q.first; const Ramp& r = *on(p, q.second ? 2.15f : 1.2f); const vec2 u{r.in.y, -r.in.x}; const float a = dot(p - r.o, u), b = std::max(dot(p - r.o, r.in), .55f), sg = a < 0 ? -1.f : 1.f; bool done = false; const float clearOf = q.second ? 2.15f : 1.35f;
        std::vector<vec2> C; for (float o : {q.second ? 2.45f : 1.5f, 2.45f, 2.9f, 3.5f}) for (float g : {sg, -sg}) for (float h : {b, .55f, 1.1f}) C.push_back(r.o + u * (g * o) + r.in * h); for (float h : {2.35f, 2.9f}) for (float o : {a, 0.f}) C.push_back(r.o + u * o + r.in * h); std::stable_sort(C.begin(), C.end(), [&](vec2 x, vec2 y) { return length(x - p) < length(y - p); });
        for (vec2 c : C) { bool ok = !on(c, clearOf); for (float an = 0; ok && an < 6.2f; an += 1.5708f) ok = walk(c + vec2{std::cos(an), std::sin(an)} * .34f); for (auto& t : stand) ok = ok && length(t - c) > .75f; for (auto& t : pits) { const vec2 d = c - t.c; ok = ok && (length(t.c - p) < .45f || std::fabs(dot(d, t.u)) > 1.35f * t.s + .3f || std::fabs(d.x * -t.u.y + d.y * t.u.x) > .85f * t.s + .3f); } if (!ok) continue; M.push_back({p, c}); stand.push_back(c); done = true; break; }
        if (!done) { left++; fprintf(stderr, "still on a ramp: %.2f %.2f\n", p.x, p.y); } }
    int n = 0; for (auto& m : M) { const vec2 d = m.to - m.at; const float dz = w.groundZ(m.to.x, m.to.y) - w.groundZ(m.at.x, m.at.y);
        for (size_t k = 0; k < w.protos.size(); k++) { if (stays(w.protos[k].name)) continue; for (auto& i : w.inst[k]) if (length(vec2{i.p.x, i.p.y} - m.at) < .45f) { i.p.x += d.x; i.p.y += d.y; i.p.z += dz; n++; } }
        for (auto& l : w.lights) if (length(vec2{l.p.x, l.p.y} - m.at) < 3.2f) { const float e = length(vec2{l.p.x, l.p.y} - m.at); bool mine = l.p.z > w.groundZ(m.at.x, m.at.y) + 2.2f; for (auto& t : stand) mine = mine && (length(t - m.to) < .1f || length(vec2{l.p.x, l.p.y} - t) > e); if (mine) { l.p.x += d.x; l.p.y += d.y; l.p.z += dz; } } }
    if (getenv("RAMPLIST")) {      // what lies uppermost on the slab of every ramp
        std::map<std::string, int> top; for (auto& r : R) for (float a : {-1.5f, -.4f, .4f, 1.5f}) { const vec2 p = r.o + vec2{r.in.y, -r.in.x} * a + r.in * 1.35f; float best = -1e9f; const Vtx* v = nullptr; const float g = w.groundZ(p.x, p.y); for (size_t i = 0; i + 2 < w.st.i.size(); i += 3) { const Vtx &A = w.st.v[w.st.i[i]], &B = w.st.v[w.st.i[i + 1]], &C = w.st.v[w.st.i[i + 2]]; if (std::fabs(A.p.x - p.x) > 30 || std::fabs(A.p.y - p.y) > 30 || std::fabs(A.p.z - g) > 2) continue; const float x = (B.p.x - A.p.x) * (p.y - A.p.y) - (B.p.y - A.p.y) * (p.x - A.p.x), y = (C.p.x - B.p.x) * (p.y - B.p.y) - (C.p.y - B.p.y) * (p.x - B.p.x), z = (A.p.x - C.p.x) * (p.y - C.p.y) - (A.p.y - C.p.y) * (p.x - C.p.x), S = x + y + z; if (std::fabs(S) < 1e-7f || !((x >= 0 && y >= 0 && z >= 0) || (x <= 0 && y <= 0 && z <= 0))) continue; const float h = (C.p.z * x + A.p.z * y + B.p.z * z) / S; if (h < g + .3f && h > best) { best = h; v = &A; } }
            char t[90]; snprintf(t, sizeof t, "material %d tint %d %d %d", v ? int(v->mat) : -1, v ? int(v->c[0]) : 0, v ? int(v->c[1]) : 0, v ? int(v->c[2]) : 0); if (!top[t]++ || std::fabs(p.x + 118) + std::fabs(p.y - 466) < 6) fprintf(stderr, "ramp at %.2f %.2f: %s, %.3f over the ground\n", p.x, p.y, t, best - g); }
        for (auto& t : top) fprintf(stderr, "ramps: %5d %s\n", t.second, t.first.c_str()); }
    fprintf(stderr, "kerb ramps: %zu things moved out of them in %d parts, %d stay\n", M.size(), n, left);
}
Own reg({}, mats, 0); Own reg2({}, clear, 2);
}
bool studPlate(World& w, vec2 c, vec2 in, vec2 row) { int made = 0; return lay(w, c, {in.y, -in.x}, in, shade(int(row.y), row), made); }      // for the islands of Broadway (area_broadway.cpp)
const std::vector<std::array<float, 4>>& kerbRamps() { static std::vector<std::array<float, 4>> K; static size_t known = ~size_t(0); if (known != lowKerbsAdded().size()) { known = lowKerbsAdded().size(); K.clear(); for (auto& r : ramps()) K.push_back({r.o.x, r.o.y, r.in.x, r.in.y}); } return K; }      // middle on the edge of the road, direction into the pavement
