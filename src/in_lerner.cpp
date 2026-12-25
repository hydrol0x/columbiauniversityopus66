// Alfred Lerner Hall (Bernard Tschumi with Gruzen Samton, 1999) from within: the campus lobby, the glass hall with its ramps on every floor, the lounges at both ends, Roone Arledge Auditorium, Cafe 212 and Ferris Booth Commons.
// After photographs (docs/interiors/lerner.md): black rubber with pale flecks on ramps and landings, edge beams of smooth concrete with leaning steel rails and the banners of student clubs, columns in brown sleeves, letter boxes under metal panels along the back wall,
// stairs of perforated steel, decks of pale glass on a filigree of flat bars, rods from roof to ramp. Heights of the floors and all steel at the glass are those of src/lerner_hall.inl.
//
// The hall behind the glass is seen from the whole campus and is modelled there as a set (src/lerner_hall.inl). A hull would take that set away for everybody as soon as the interior is here. So the hall, the cafe and the corner of Ferris Booth Commons have no hull where a set stands:
// an opening from the room to itself (`belongs`), as large as the room, tells that who stands there is in that room, and shaders/gbuffer.vert leaves out what carries its own light, as those sets do, for an eye within, as it does with the panes.
// Where nothing of a set stands, a room has a hull as usual: every room needs one, for its reflections and the light in its air.
#include <array>
#include <unordered_map>
#include "inside_kit.h"
using namespace inside;
namespace {
// ---- the building (b_lerner.cpp)
const float XE = -54.42f, YN = -195.95f, XB = -69.75f, XG = -99.30f, YG = -195.99f, YR = -199.0f;      // east and north face, east and west end of the glass, its plane, the clerestory
const float LEV = 40.17f;                                    // campus entrance
const float LE[4] = {LEV, 43.95f, 47.62f, 51.20f}, LW[4] = {42.22f, 45.75f, 49.35f, 53.0f};      // floors of the east and of the west block, half a storey apart
const float ZF = 38.0f;                                      // lowest floor, at Broadway
const float XW = -108.4f, XL = -63.4f;                       // west and east end of what is open to the hall
const float YB = -208.7f;                                    // back wall of the ramps
const float Y0 = -201.1f, YU = -204.7f, YW = -199.6f;        // front edge of the lowest ramp, of the ramps above it, inner edge of the walk along the glass
const float SY0 = -204.55f, SY1 = -202.75f;                  // steel stairs from ramp to ramp, in front of the upper ones
const float YNW = -197.1f, YNE = -196.5f;                    // north walls of the landings
// ---- colours and materials
const Look RUB{fin(F_RUBBER), {42, 43, 46}, 34, 0}, RUBG = RUB.args(34, 30), CON = look::CONCRETE.tint({182, 180, 174}), SOF = look::GREYP.tint({196, 188, 170}), SOFD = look::GREYP.tint({150, 148, 144}), WALLP = look::CREAM.tint({222, 210, 184}), GREY = look::GREYP.tint({190, 190, 188});
const Look MET = look::PAINTW.tint({182, 187, 190}).args(58, 0), METD = look::PAINTW.tint({140, 146, 150}).args(55, 0), STAIN = look::STEEL.tint({206, 208, 210}), TREAD = look::STEEL.tint({92, 94, 98}).args(13, 0), PLY{WOOD, {212, 172, 126}, 30, 1}, PLYD{WOOD, {190, 144, 98}, 30, 1}, BLK = look::PLASTIC.tint({30, 31, 34}), SLEEVE = look::PAINTW.tint({132, 82, 72}).args(35, 0), DECKU{fin(F_STAINED), {198, 228, 224}};
const float LIGHTONLY = -.12f;                             // Frame::at of a window that gives light and is looked through, but takes nothing out of the shell (what carries its own light would turn black, see madeProto in inside.cpp)
float lerp3(float a, float b, float x, float x0, float x1) { return mixf(a, b, clampf((x - x0) / (x1 - x0), 0, 1)); }
float ramp(int k, float x) { return lerp3(LE[k], LW[k], x, XB, XG); }      // floors of the ramps at the back, climbing to the west
float ztop(float x) { return 53.15f + .057f * (x + 99.3f); } float zridge(float x) { return 55.74f + .055f * (XB - x); }      // head of the glass; roof
// ---- the steel at the glass, as it is modelled for the campus
struct Set {
    MeshBuilder& m; MeshBuilder g; struct { std::vector<vec3> colTri; } w; explicit Set(MeshBuilder& q) : m(q) {}
    void world() { m.frame({0, 0, 0}); } static float sqr(float a) { return a * a; } static float ztop(float x) { return ::ztop(x); } static float zridge(float x) { return ::zridge(x); } static vec3 sky(int i, int j) { const float x = -97.f + 3.45f * i, y = -202.1f - 2.6f * j; return {x, y, zridge(x) - .02f}; } static bool dark(int i, int j) { return j == 2 && (i == 0 || i == 7); }
    static float base(float x) { return x < -95 ? 38.4f : 38.4f + (x + 95) * .068f; }
#include "lerner_hall.inl"
};
struct Lerner {
    Kit& k; int hall = 0, lobby = 0, cafe = 0, aud = 0, ferris = 0; explicit Lerner(Kit& q) : k(q) {}
    static float walk(float x) { return x < -95 ? lerp3(ZF, 38.515f, x, -102.5f, -95) : lerp3(38.515f, LEV, x, -95, XB) ; }      // floor of the walk along the glass, falling to Broadway
    static float front(int r, float x) { return Set::hz(Set::fh(r), x); }      // decks at the glass, climbing to the east
    typedef std::function<float(float)> F;
    // ---- what is closed for eyes outside only (without giving light); who stands where no hull may be
    void cutaway(vec2 at, float yaw, float w, float z0, float z1, float deep) { Frame f; f.nx = 0; f.wide = 0; f.sill = false; f.at = deep - .1f; k.window(at, yaw, w, z0, z1, f, false, 0); }
    // An opening reaches as far as the wall it is cut into, at most 1.3 m: strips of them, side by side. To be said before any window: the walls that give them their depth are taken away again.
    void belongs(int room, vec2 lo, vec2 hi, float z0, float z1) { const int was = k.here(); k.in(room); const int n = std::max(1, int(std::ceil((hi.y - lo.y) / 1.6f))); const float p = (hi.y - lo.y) / n; for (int e = 0; e < n; e++) k.opening({(lo.x + hi.x) / 2, lo.y + e * p + .28f}, 0, hi.x - lo.x, z0, z1, room, room); k.soft(true); const size_t v0 = k.v.size(), i0 = k.i.size(); WallLook w; w.base = 0; for (int e = 0; e < n; e++) k.walls({{lo.x, lo.y + e * p + .28f - (p - .02f - .28f)}, {hi.x, lo.y + e * p + .28f - (p - .02f - .28f)}}, z0 + .1f, z0 + 1, w, false); k.v.resize(v0); k.i.resize(i0); k.soft(false); k.in(was); }
    // ---- parts
    void quad(vec3 a, vec3 b, vec3 c, vec3 d, const Look& l) { const Mat m = k.use(l); k.quad(a, b, c, d, m); }
    void strip(float x0, float x1, float cell, const std::function<void(float, float)>& f) { const int n = std::max(1, int((x1 - x0) / cell + .5f)); for (int e = 0; e < n; e++) f(mixf(x0, x1, float(e) / n), mixf(x0, x1, float(e + 1) / n)); }
    void top(float x0, float x1, float y0, float y1, const F& z, const Look& l) { const int n = std::max(1, int((y1 - y0) / 2.2f + .5f)); strip(x0, x1, 2.2f, [&](float a, float b) { for (int e = 0; e < n; e++) { const float p = mixf(y0, y1, float(e) / n), q = mixf(y0, y1, float(e + 1) / n); quad({a, p, z(a)}, {b, p, z(b)}, {b, q, z(b)}, {a, q, z(a)}, l); } }); }
    void under(float x0, float x1, float y0, float y1, const F& z, const Look& l) { const int n = std::max(1, int((y1 - y0) / 2.2f + .5f)); strip(x0, x1, 2.2f, [&](float a, float b) { for (int e = 0; e < n; e++) { const float p = mixf(y0, y1, float(e) / n), q = mixf(y0, y1, float(e + 1) / n); quad({a, q, z(a)}, {b, q, z(b)}, {b, p, z(b)}, {a, p, z(a)}, l); } }); }
    void northFace(float x0, float x1, float y, const F& lo, const F& hi, const Look& l) { strip(x0, x1, 2.2f, [&](float a, float b) { quad({b, y, lo(b)}, {a, y, lo(a)}, {a, y, hi(a)}, {b, y, hi(b)}, l); }); }
    void southFace(float x0, float x1, float y, const F& lo, const F& hi, const Look& l) { strip(x0, x1, 2.2f, [&](float a, float b) { quad({a, y, lo(a)}, {b, y, lo(b)}, {b, y, hi(b)}, {a, y, hi(a)}, l); }); }
    static F plus(F f, float d) { return [f, d](float x) { return f(x) + d; }; } static F flat(float z) { return [z](float) { return z; }; }
    // a beam of concrete along an edge, its arris taken off
    void beam(float x0, float x1, float y0, float y1, const F& lo, const F& hi, const Look& l) { const float c = .015f; northFace(x0, x1, y1, lo, plus(hi, -c), l); southFace(x0, x1, y0, lo, plus(hi, -c), l); top(x0, x1, y0 + c, y1 - c, hi, l); strip(x0, x1, 2.2f, [&](float a, float b) { quad({b, y1, hi(b) - c}, {a, y1, hi(a) - c}, {a, y1 - c, hi(a)}, {b, y1 - c, hi(b)}, l); quad({a, y0, hi(a) - c}, {b, y0, hi(b) - c}, {b, y0 + c, hi(b)}, {a, y0 + c, hi(a)}, l); }); under(x0, x1, y0, y1, lo, l); }
    // boards of plywood over a dark ground, joint over joint. The room is on the right of the way from a to b
    void boards(vec2 a, vec2 b, float z0, float z1, float pw, float ph, const Look& l, int seed = 1) { const vec2 d = normalize(b - a), n{d.y, -d.x}; const float L = length(b - a); const int nx = std::max(1, int(L / pw + .5f)), nz = std::max(1, int((z1 - z0) / ph + .5f)); const float g = .004f; auto P = [&](float s, float z, float o) { return vec3{a.x + d.x * s + n.x * o, a.y + d.y * s + n.y * o, z}; }; quad(P(0, z0, .001f), P(L, z0, .001f), P(L, z1, .001f), P(0, z1, .001f), look::BLACK);
        for (int i = 0; i < nx; i++) for (int j = 0; j < nz; j++) { const float s0 = L * i / nx + g, s1 = L * (i + 1) / nx - g, q0 = mixf(z0, z1, float(j) / nz) + g, q1 = mixf(z0, z1, float(j + 1) / nz) - g, h = .93f + .11f * hashf(i * 31 + seed, j * 17 + 3); const Tint t{uint8_t(std::min(255.f, l.t.r * h)), uint8_t(std::min(255.f, l.t.g * h)), uint8_t(std::min(255.f, l.t.b * h))}; quad(P(s0, q0, .014f), P(s1, q0, .014f), P(s1, q1, .014f), P(s0, q1, .014f), l.tint(t)); } }
    // ---- steel rails: posts of two flat bars, six rods, a round rail of stainless steel. lean: how far the rail stands in from its foot, to the left of the way
    void rail(const std::vector<vec3>& p, float h = .95f, float lean = 0, bool ends = true, bool fenced = true, float step = 1.42f) {
        const float kink = .40f; const int id = k.thing(lean > 0 ? "lerner_post_in" : "lerner_post", {7, 22, 1e9f}, [&](int l) {
            const float H = .95f; k.soft(true); auto bar = [&](float x, float ya, float za, float yb, float zb, float wa, float wb) { const float t = .006f; const vec3 A{x, ya - wa, za}, B{x, ya + wa, za}, C{x, yb + wb, zb}, D{x, yb - wb, zb}, e{t, 0, 0}; const Mat m = k.use(MET); k.quad(A + e, B + e, C + e, D + e, m); k.quad(B - e, A - e, D - e, C - e, m); if (l < 2) k.quad(A - e, A + e, D + e, D - e, m), k.quad(B + e, B - e, C - e, C + e, m); };
            for (float x : l < 2 ? std::vector<float>{-.017f, .017f} : std::vector<float>{0.f}) { if (lean > 0) { bar(x, 0, 0, 0, kink, .036f, .034f); bar(x, 0, kink, lean, H, .034f, .024f); } else bar(x, 0, 0, 0, H, .042f, .024f); }
            if (l < 2) { k.slab({-.055f, -.06f, 0}, {.055f, .06f, .010f}, METD, 16); k.slab({-.024f, (lean > 0 ? lean : 0) - .016f, H - .05f}, {.024f, (lean > 0 ? lean : 0) + .016f, H - .012f}, METD); } if (!l) for (float x : {-.038f, .038f}) for (float y : {-.042f, .042f}) k.rod({x, y, .010f}, {x, y, .018f}, .008f, STAIN, 6); });
        k.soft(true); auto off = [&](float z) { return lean <= 0 || z < kink ? 0.f : lean * (z - kink) / (.95f - kink); }; const size_t n = p.size(); std::vector<vec2> nr(n); for (size_t e = 0; e < n; e++) { const vec3 a = p[e ? e - 1 : 0], b = p[e + 1 < n ? e + 1 : n - 1], c = p[e]; const vec2 d0 = e ? normalize(vec2{c.x - a.x, c.y - a.y}) : vec2{0, 0}, d1 = e + 1 < n ? normalize(vec2{b.x - c.x, b.y - c.y}) : vec2{0, 0}; const vec2 d = normalize(d0 + d1); nr[e] = vec2{-d.y, d.x} * (1 / std::max(.5f, dot(d, e ? d0 : d1))); }
        auto along = [&](float z) { std::vector<vec3> q; const float o = off(z); for (size_t e = 0; e < n; e++) q.push_back(p[e] + vec3{nr[e].x * o, nr[e].y * o, z}); return q; }; k.bent(along(h), .023f, STAIN, 9); for (int e = 1; e <= 6; e++) { const auto q = along(h * (e * .137f)); k.bent(q, .0052f, STAIN, 4); }
        for (size_t s = 0; s + 1 < n; s++) { const vec3 d = p[s + 1] - p[s]; const float L = std::hypot(d.x, d.y), yaw = std::atan2(d.y, d.x); const int q = std::max(1, int(L / step + .5f)); for (int e = (s || !ends) ? 1 : 0; e <= q - (ends ? 0 : 1); e++) k.put(id, p[s] + d * (float(e) / q), yaw); } k.soft(false); if (fenced) k.fence(p, 1.05f);
    }
    // steps of perforated steel between two plates, going up by dir (-1: west) from x
    vec3 flight(float x, float z, float dir, float y0, float y1, int n, float rise, float run) {
        for (int e = 0; e < n; e++) { const float a = x + dir * e * run, b = a + dir * (run + .02f), zt = z + (e + 1) * rise; k.slab({std::min(a, b), y0 + .02f, zt - .03f}, {std::max(a, b), y1 - .02f, zt}, TREAD); k.soft(true); k.slab({std::min(a - dir * .012f, a + dir * .035f), y0 + .02f, zt - .034f}, {std::max(a - dir * .012f, a + dir * .035f), y1 - .02f, zt + .002f}, STAIN.tint({150, 152, 156})); quad(dir < 0 ? vec3{a + dir * .02f, y0 + .02f, zt - rise} : vec3{a + dir * .02f, y1 - .02f, zt - rise}, dir < 0 ? vec3{a + dir * .02f, y1 - .02f, zt - rise} : vec3{a + dir * .02f, y0 + .02f, zt - rise}, dir < 0 ? vec3{a + dir * .02f, y1 - .02f, zt - .03f} : vec3{a + dir * .02f, y0 + .02f, zt - .03f}, dir < 0 ? vec3{a + dir * .02f, y0 + .02f, zt - .03f} : vec3{a + dir * .02f, y1 - .02f, zt - .03f}, STAIN.tint({150, 152, 156}).args(10, 0)); k.soft(false); }
        const float xe = x + dir * n * run, ze = z + n * rise; k.soft(true); for (float y : {y0, y1}) plate({x, y, z}, {xe, y, ze}, .13f, -.20f); k.soft(false); return {xe, 0, ze};
    }
    void plate(vec3 a, vec3 b, float up, float dn, float t = .012f) { if (a.x > b.x) std::swap(a, b); const Mat m = k.use(MET); const vec3 e{0, t, 0}, u{0, 0, up}, d{0, 0, dn}; k.quad(a - e + d, b - e + d, b - e + u, a - e + u, m); k.quad(b + e + d, a + e + d, a + e + u, b + e + u, m); k.quad(a - e + u, b - e + u, b + e + u, a + e + u, m); k.quad(a + e + d, b + e + d, b - e + d, a - e + d, m); k.quad(b - e + d, b + e + d, b + e + u, b - e + u, m); k.quad(a + e + d, a - e + d, a - e + u, a + e + u, m); }
    void landing(float x0, float x1, float y0, float y1, float z) { k.slab({x0, y0, z - .03f}, {x1, y1, z}, TREAD.tint({120, 122, 126})); k.soft(true); for (float y : {y0, y1}) plate({x0, y, z}, {x1, y, z}, .012f, -.21f); for (float x : {x0, x1}) k.slab({x - .012f, y0, z - .21f}, {x + .012f, y1, z + .012f}, MET); for (float x = x0 + .4f; x < x1 - .2f; x += .55f) k.slab({x - .02f, y0, z - .14f}, {x + .02f, y1, z - .03f}, METD, 12); k.soft(false); }
    // ---- a banner of cloth hung on a beam that faces north; its foot blows a little
    void banner(float x, float y, float zt, float w, float h, Tint ground, Tint ink, std::vector<std::string> lines, float cap, float slope = 0) {
        k.soft(true); const Look l = look::CLOTH.tint(ground); const float ph = x * 1.7f; auto P = [=](float u, float t) { const float s = (.5f - u) * w; return vec3{x + s, y + .012f + .020f * t * (1 + std::sin(ph + u * 9)) + .006f * std::sin(u * 21 + ph), zt + slope * s - t * h - .012f * std::sin(PI * u) * (1 - t)}; }; k.skin(14, 5, P, [=](float u, float t) { return vec2{u * w, t * h}; }, l, {x, y + 9, zt});
        const float total = float(lines.size()); for (size_t e = 0; e < lines.size(); e++) k.letters({x, y + .062f, zt - h * (.5f + (float(e) + .5f - total / 2) * std::min(.30f, .8f / total)) - cap / 2}, PI, lines[e], cap, look::PAPER.tint(ink), 0, 1); for (float s : {-.5f, .5f}) k.rod({x + s * w, y + .004f, zt + slope * s * w + .004f}, {x + s * w, y + .03f, zt + slope * s * w + .004f}, .012f, STAIN, 8); k.soft(false);
    }
    void tubeLamp(vec3 p, float lm, bool alongX = true, bool cool = false) { const int id = k.thing(cool ? "lerner_tube_lamp_cool" : "lerner_tube_lamp", {16, 1e9f}, [&](int) { k.slab({-.62f, -.055f, -.05f}, {.62f, .055f, 0}, MET, 32); k.slab({-.60f, -.045f, -.056f}, {.60f, .045f, -.05f}, look::TUBE.tint(cool ? Tint{246, 248, 255} : Tint{255, 236, 204}).args(70, 0), 32); }); k.put(id, p, alongX ? 0 : PI / 2); k.light(p - vec3{0, 0, .08f}, lm, -1, cool ? COOLC : WARMC, .12f); }
    void clubTable(vec3 p, float yaw, int chairs, int seed) { k.table(p, yaw, 1.80f, .72f, look::PAINTW.tint({214, 210, 200}).args(40, 0), 3, .73f); const float c = std::cos(yaw), s = std::sin(yaw); auto at = [&](float x, float y) { return p + vec3{x * c - y * s, x * s + y * c, 0}; }; for (int e = 0; e < chairs; e++) { const float x = (e & 1 ? .42f : -.42f) + .10f * (hashf(seed, e) - .5f); const bool back = e & 2; k.chair(at(x, back ? -.62f : .62f), yaw + (back ? PI : 0) + .5f * (hashf(seed + 3, e) - .5f), 3, {34, 35, 38}); } }
    // ---- glass blocks in the strip at either end of the north side, daylight behind them
    void blocks(float x, float z0, float z1, float w) { const float h = z1 - z0; char nm[60]; snprintf(nm, sizeof nm, "lerner_blocks_lamp_%d", int(h * 100)); const int id = k.thing(nm, {1e9f}, [&](int) { const int nx = int(w / .2f + .5f), nz = int(h / .2f + .5f); const float dx = w / nx, dz = h / nz; const Look G{fin(F_STAINED), {186, 206, 200}}, J = look::PAINTW.tint({176, 178, 172}).args(20, 0); quad({-w / 2, 0, 0}, {w / 2, 0, 0}, {w / 2, 0, h}, {-w / 2, 0, h}, J); for (int i = 0; i < nx; i++) for (int j = 0; j < nz; j++) { const float a = -w / 2 + i * dx + .007f, b = a + dx - .014f, c = j * dz + .007f, d = c + dz - .014f, y = -.012f, e = .012f; const Mat m = k.use(G); const uint32_t o = uint32_t(k.v.size()); k.vert({a + e, y, c + e}, {0, 1, 0}, i * .37f, j * .21f, m); k.vert({b - e, y, c + e}, {0, 1, 0}, i * .37f + .2f, j * .21f, m); k.vert({b - e, y, d - e}, {0, 1, 0}, i * .37f + .2f, j * .21f + .2f, m); k.vert({a + e, y, d - e}, {0, 1, 0}, i * .37f, j * .21f + .2f, m); k.i.insert(k.i.end(), {o, o + 1, o + 2, o, o + 2, o + 3}); } }); k.put(id, {x, YN - .42f, z0}); }
#include "in_lerner_hall.inl"
#include "in_lerner_rooms.inl"
};
void build(Kit& k) { Lerner L(k); L.all(); }
Reg reg("lerner", "Alfred Lerner Hall", build);
}
