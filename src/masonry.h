// Masonry kit: turns a flat wall into laid brick and stone. Everything is drawn into a MeshBuilder in its present frame, seen from outside:
// x right along the wall, y into the building (y < 0 stands forward), z up. Typical use:
//     w.st.frame({f.o.x, f.o.y, 0}, f.yaw);                  // f: a Face, heights absolute
//     mas::Wall W(w.st, M_BRICK_HALL, tint, 0, f.len, z0, z1);
//     int o = W.open(3.2f, .62f, 51.0f, 53.4f, .28f);        // centre, half width, sill, head, depth of the reveal
//     W.jack(o, .27f);                                       // flat arch of splayed bricks over it
//     W.pier(0, 1.2f, z0, z1, .06f); W.soldiers(0, f.len, 54.f);
//     W.build();
// How it works: all parts are areas of one drawing. It is cut into trapezoids between the lines of all areas, and trapezoids share every corner that lies on their edges, so nothing
// overlaps and no cracks open. Courses run on the height lattice of all other walls; along the wall the bond is stretched by a few percent between jambs and corners so that every one of
// them falls on a joint (Wall::lat). Special bricks are single quads whose uv count bricks; shaders/masonry.glsl gives each the face of a brick of the sheet. Cost: a flat arch 50
// triangles, a soldier course across a wall 2. Free-standing helpers for stone (blocks, quoins, sills, mouldings) follow after the wall.
#pragma once
#include <string>
#include "world.h"
#include <cfloat>
Tint stoneTint(vec3 albedo);      // stonework.cpp
void laidBlock(MeshBuilder& b, float L, float run, float z, float rise, vec3 alb, int seed, Mat m, bool first, bool last, bool faces = false);      // faces: close the free ends down to the foot
void stepLane(float from, float whole, float deep = .009f);      // before a laidBlock(): how far from the left end of its step it lies, and how long the whole step is; feet have hollowed the middle
namespace mas {
struct Sheet { float pair, course, joint; int kind; float st, hd; };         // one brick sheet: length of a pair (Flemish) or a brick, course height, joint, bond 1 Flemish 2 running 3 common; stretcher and header with their joint
inline Sheet sheet(Mat m) { const MatDef& d = kMat[m]; float bx = kBond[d.layer][0], by = kBond[d.layer][1]; if (bx <= 0) return {.3f, .3f, .005f, 0, .3f, .3f}; int k = int(by / 100); float p = d.scale / bx; return {p, d.scale / (by - k * 100), .008f, k, k == 1 ? p * 2 / 3 : p, k == 1 ? p / 3 : p / 2}; }
inline uint8_t mm(float v, float unit) { return uint8_t(clampf(std::round(v / unit), 1, 255)); }
inline Tint shade(Tint t, float k) { auto f = [&](uint8_t c) { return uint8_t(clampf(c * k, 0, 255)); }; return {f(t.r), f(t.g), f(t.b)}; }
inline Tint vary(Tint t, uint32_t h, float amt = .05f) { float a = 1 + amt * (2 * hashf(int(h), 11) - 1), w = amt * .35f * (2 * hashf(int(h), 29) - 1); auto f = [](float c) { return uint8_t(clampf(c, 0, 255)); }; return {f(t.r * (a + w)), f(t.g * a), f(t.b * (a - w))}; }    // no two stones alike
// ashlar joints drawn by the wall shader on stone: ch height of the courses, z0 one of the joints (as tag() in the older files)
inline void joints(MeshBuilder& b, size_t v0, float ch, float z0) { float ph = z0 / ch - std::floor(z0 / ch); for (; v0 < b.v.size(); v0++) { b.v[v0].ex[3] = uint8_t(clampf(ch * 100, 1, 255)); b.v[v0].ex[1] = uint8_t(ph * 255); } }
inline void rain(MeshBuilder& b, size_t v0, float zc) { for (; v0 < b.v.size(); v0++) b.v[v0].ex[0] = uint8_t(clampf((zc - b.v[v0].p.z) * (127 / 8.f), 0, 127)); }      // streaks below a cornice at zc
// a step of squared granite: the box is cut along its longer side into blocks of about `len` with a hair of a gap, each with a tone of its own
inline void stepRow(World& w, vec3 lo, vec3 hi, float len, vec3 alb, int seed, Mat m = M_STEP, int front = -1, float rise = .16f) {      // front: the side people come up from, 0 -x, 1 +x, 2 -y, 3 +y; there the block gets its worn nosing and the wear of the great stairs
    const bool ax = hi.x - lo.x > hi.y - lo.y; const float L = ax ? hi.x - lo.x : hi.y - lo.y; const int n = std::max(1, int(L / len + .5f)); auto cut = [&](int k) { return k <= 0 ? 0.f : k >= n ? L : L * k / n + len * .22f * (hashf(seed, k) - .5f); };
    for (int k = 0; k < n; k++) { const float a = cut(k) + (k ? .002f : 0), c = cut(k + 1) - (k + 1 < n ? .002f : 0), h = hashf(seed + 31, k) - .5f, g = hashf(seed + 57, k) - .5f; vec3 A = lo, B = hi; if (ax) { A.x = lo.x + a; B.x = lo.x + c; } else { A.y = lo.y + a; B.y = lo.y + c; } w.st.frame({0, 0, 0}); w.st.tint = stoneTint(alb * (1 + .13f * h) * vec3{1 + .03f * g, 1, 1 - .05f * g}); if (front >= 0) { const float e = .012f; vec3 A2 = A, B2 = B; B2.z -= .028f; (front == 0 ? A2.x : front == 2 ? A2.y : front == 1 ? B2.x : B2.y) += front & 1 ? -e : e; w.st.box(A2, B2, m, 16); const Tint t = w.st.tint; (void)t;
            const float run = front < 2 ? B.x - A.x : B.y - A.y, l = front < 2 ? B.y - A.y : B.x - A.x; const vec3 o = front == 2 ? vec3{A.x, A.y, 0} : front == 1 ? vec3{B.x, A.y, 0} : front == 0 ? vec3{A.x, B.y, 0} : vec3{B.x, B.y, 0}; w.st.frame(o, front == 2 ? 0 : front == 1 ? PI / 2 : front == 0 ? -PI / 2 : PI);
            stepLane(front == 2 || front == 1 ? a : L - c, L); laidBlock(w.st, l, run, hi.z, rise, alb * (1 + .13f * h) * vec3{1 + .03f * g, 1, 1 - .05f * g}, seed * 31 + k, m, front == 2 || front == 1 ? k == 0 : k == n - 1, front == 2 || front == 1 ? k == n - 1 : k == 0); w.st.frame({0, 0, 0}); }
        else w.st.box(A, B, m, 16);
        w.st.tint = {}; }
}

struct Cell { vec2 p[4]; vec2 uv[4]; int n = 4; };
enum Head { FLAT, ARC };
struct Open { float x, hw, z0, z1, rise, rev; Mat m; Tint t; bool floor, soffit; std::vector<vec2> arc; };      // z1: top of the opening; rise: height of its curve (0 flat, hw half round)
class Wall {
public:
    MeshBuilder& b; Mat m; Tint t; Sheet s; float X0, X1, Z0, Z1, Y; float rainZ = 1e9f;      // height of the cornice above, for the streaks under it (rainZ = z)
    float ashH = 0, ashZ = 0;                                   // for stone walls: height of the ashlar courses and one of their joints, drawn by the wall shader
    int parL = 0, parR = 1;                                     // which courses begin (end) with a stretcher at the two ends of the wall: 0 the even ones, 1 the odd ones, -1 whatever fits. 0 and 1 all round a building makes every corner bond
    bool cornerL = true, cornerR = true;                        // the ends are free corners (false: the wall runs on or dies into another)
    std::vector<Tint> patch;
    Wall(MeshBuilder& mb, Mat mat, Tint tint, float x0, float x1, float z0, float z1, float y = 0) : b(mb), m(mat), t(tint), s(sheet(mat)), X0(x0), X1(x1), Z0(z0), Z1(z1), Y(y) {}
    float course(float z) const { float c = s.course / b.scl, o = b.org.z / b.scl; return std::round((z + o) / c) * c - o; }     // nearest bed joint
    float courses(int n) const { return n * s.course / b.scl; }
    // ---- planes. y counts from the plane of the wall (Y), positive is deeper
    void plane(float x0, float x1, float z0, float z1, float y) { if (x0 <= X0 + .002f) x0 = X0 - .01f; if (x1 >= X1 - .002f) x1 = X1 + .01f; if (z0 <= Z0 + .002f) z0 = Z0 - .01f; if (z1 >= Z1 - .002f) z1 = Z1 + .01f; Reg r = rect(x0, x1, z0, z1); r.kind = PLANE; r.y = y; regs.push_back(r); stops.push_back({x0, y > 0 ? 1 : 0, 1}); stops.push_back({x1, y > 0 ? 0 : 1, 1}); }
    void panel(float x0, float x1, float z0, float z1, float d) { plane(x0, x1, z0, z1, d); }
    void pier(float x0, float x1, float z0, float z1, float d) { plane(x0, x1, z0, z1, -d); }
    void quoins(float x0, float x1, float z0, float z1, int n, int gap, float d) { float z = course(z0); while (z + courses(n) <= z1 + .01f) { pier(x0, x1, z, z + courses(n), d); z += courses(n + gap); } }      // blocks of n courses standing forward, gap courses between them
    void tone(float x0, float x1, float z0, float z1, Tint c) { Reg r = rect(x0, x1, course(z0), course(z1)); r.kind = TONE; r.t = c; regs.push_back(r); }     // a patch of newer or dirtier brick
    void diaper(float x0, float x1, float z0, float z1, int period) { Reg r = rect(x0, x1, course(z0), course(z1)); r.kind = DIAPER; r.e1 = uint8_t(std::min(31, period) << 2); regs.push_back(r); }   // lozenges of dark headers, 2 * period courses high
    void leave(const std::vector<vec2>& p) { Reg r; r.p = p; r.kind = HOLE; box(r); regs.push_back(r); }       // an area something else fills (convex or not, any direction)
    void leave(float x0, float x1, float z0, float z1) { Reg r = rect(x0, x1, z0, z1); r.kind = HOLE; regs.push_back(r); }
    // ---- openings: the reveal is built too, in the material of the wall unless stone is given
    int open(float x, float hw, float z0, float z1, float rev = .25f, float rise = 0, bool floor = true) {
        Open o{x, hw, z0, z1, rise, rev, m, t, floor, true, {}}; Reg r; if (rise <= 0) r = rect(x - hw, x + hw, z0, z1); else { arcPts(o); r.p = {{x - hw, z0}, {x + hw, z0}}; for (auto& q : o.arc) r.p.push_back(q); }      // counter-clockwise: the arc runs from right to left
        r.kind = HOLE; box(r); r.open = int(ops.size()); regs.push_back(r); ops.push_back(o); stops.push_back({x - hw, 1, 2}); stops.push_back({x + hw, 0, 2}); return int(ops.size()) - 1;
    }
    void revealStone(int o, Mat q, Tint c) { ops[size_t(o)].m = q; ops[size_t(o)].t = c; }
    void oval(float x, float z, float rx, float rz, float rev = .2f, bool ring = true, int seg = 28) { std::vector<vec2> p; for (int k = 0; k < seg; k++) { float a = 2 * PI * k / seg; p.push_back({x + rx * std::cos(a), z + rz * std::sin(a)}); } leave(p); holes.push_back({p, rev}); if (ring) around(x, z, rx, rz, s.hd / b.scl, 0, 2 * PI); }
    // ---- laid bands: they stop at openings by themselves. out: how far the band stands forward
    void soldiers(float x0, float x1, float z, float h = 0, float out = 0, Tint c = {0, 0, 0}) { if (h <= 0) h = courses(int(std::round(s.st / s.course))); int n = fitN(x1 - x0, s.course); band(x0, x1, z, z + h, h, (x1 - x0) / n, {0, 1 / h, -z / h}, {n / (x1 - x0), 0, -x0 * n / (x1 - x0)}, out, c); }      // stretchers on end
    void rowlocks(float x0, float x1, float z, float out = 0, float h = 0, Tint c = {0, 0, 0}) { if (h <= 0) h = s.hd / b.scl; soldiers(x0, x1, z, h, out, c); }                                       // headers on edge
    void headers(float x0, float x1, float z, int rows = 1, float out = 0, Tint c = {0, 0, 0}) { float H = courses(1); int n = fitN(x1 - x0, s.hd); float k = n / (x1 - x0); for (int r = 0; r < rows; r++) band(x0, x1, z + r * H, z + (r + 1) * H, 1 / k, H, {k, 0, -x0 * k + .5f * (r & 1)}, {0, 1 / H, -(z + r * H) / H}, out, c); }
    void stretchers(float x0, float x1, float z, int rows = 1, float out = 0, Tint c = {0, 0, 0}) { float H = courses(1); int n = fitN(x1 - x0, s.st); float k = n / (x1 - x0); for (int r = 0; r < rows; r++) band(x0, x1, z + r * H, z + (r + 1) * H, 1 / k, H, {k, 0, -x0 * k + .5f * (r & 1)}, {0, 1 / H, -(z + r * H) / H}, out, c); }
    void slant(float x0, float x1, float z, float h, float deg = 60, float out = 0, Tint c = {0, 0, 0}) {      // bricks leaning by deg from the level (over 90: to the left), cut level by the courses above and below
        float a = deg * PI / 180, H = s.course / b.scl, dx = H / std::sin(a), L = h / std::sin(a); int n = fitN(x1 - x0, dx * b.scl); dx = (x1 - x0) / n; float ct = std::cos(a) / std::sin(a); band(x0, x1, z, z + h, L, H, {0, 1 / h, -z / h}, {1 / dx, -ct / dx, (-x0 + z * ct) / dx}, out, c); }
    void zigzag(float x0, float x1, float z, float h, float w = 0, float deg = 60, float out = 0) { if (w <= 0) w = s.st * 2 / b.scl; int n = std::max(2, int(std::round((x1 - x0) / w))); w = (x1 - x0) / n; for (int k = 0; k < n; k++) slant(x0 + k * w, x0 + (k + 1) * w, z, h, k & 1 ? 180 - deg : deg, out); }      // leaning one way and the other by turns
    void herringbone(float x0, float x1, float z0, float z1, float y = 0) {      // whole bricks at 45 degrees, cut at the frame
        Reg r = rect(x0, x1, z0, z1); r.kind = DRAWN; regs.push_back(r); float W = s.course / b.scl, L = std::round(s.st / s.course) * W, q = std::sqrt(.5f); vec2 c{(x0 + x1) / 2, (z0 + z1) / 2}; float R = length(vec2{x1 - x0, z1 - z0}) / 2; int N = int(R / W) + 4, id = 0;
        int k = int(std::round(L / W)); for (int i = -2 * N; i <= 2 * N; i++) for (int j = -2 * N; j <= 2 * N; j++) { if (((i - j) % (2 * k) + 2 * k) % (2 * k)) continue;      // one lying at (i, j), one standing on its left end
            for (int e = 0; e < 2; e++) { vec2 a = e ? vec2{i * W, (j + 1) * W} : vec2{i * W, j * W}, d = e ? vec2{W, L} : vec2{L, W}; std::vector<vec2> p{a, {a.x + d.x, a.y}, {a.x + d.x, a.y + d.y}, {a.x, a.y + d.y}}, u = e ? std::vector<vec2>{{0, 0}, {0, 1}, {1, 1}, {1, 0}} : std::vector<vec2>{{0, 0}, {1, 0}, {1, 1}, {0, 1}}; id++;
                for (auto& v : p) v = {c.x + (v.x - v.y) * q, c.y + (v.x + v.y) * q}; clip(p, u, x0, x1, z0, z1); if (p.size() < 3) continue; Drawn D; D.p = p; for (auto& v : u) D.uv.push_back({v.x + id * 3 % 4093, v.y + (id * 7) % 97}); D.y = y; D.e1 = mm(L * b.scl, .002f); D.e3 = mm(W * b.scl, .001f); D.t = {0, 0, 0}; drawn.push_back(D); } }
    }
    // ---- arches over an opening
    void jack(int o, float h = 0, float spread = -1, int key = 0, float raise = 0) {      // flat arch: every brick splayed to one centre. h height (default 4 courses), spread: how much wider the top is on each side, key: this many middle bricks left out for a keystone, raise: camber
        Open& q = ops[size_t(o)]; if (h <= 0) h = courses(4); if (spread < 0) spread = h * .42f; float z = q.z1; int n = std::max(3, int(std::round(2 * q.hw * b.scl / (s.course * .96f)))) | 1; Reg r; r.kind = DRAWN; std::vector<vec2> lo, hi;
        for (int k = 0; k <= n; k++) { float f = 2.f * k / n - 1; lo.push_back({q.x + f * q.hw, z}); hi.push_back({q.x + f * (q.hw + spread), z + h + raise * (1 - f * f)}); }
        int kc = key > 0 ? key | 1 : 0; for (int k = 0; k < n; k++) { if (kc && std::abs(k - n / 2) <= kc / 2) continue; split(lo[size_t(k)], lo[size_t(k + 1)], hi[size_t(k + 1)], hi[size_t(k)], k, o); }
        r.p = lo; for (int k = n; k >= 0; k--) r.p.push_back(hi[size_t(k)]); box(r); regs.push_back(r);
    }
    void rings(int o, int n = 2, float ring = 0, float step = 0) {      // round or segmental arch over the opening: n rings of headers on edge (0 < ring: height of one ring; over .15 it is laid of stretchers on end). step: each ring stands this much behind the one outside it (use plane() for the jambs below)
        Open& q = ops[size_t(o)]; if (q.rise <= 0) { jack(o); return; } float R = (q.hw * q.hw + q.rise * q.rise) / (2 * q.rise), a = std::asin(clampf(q.hw / R, 0, 1)); if (q.rise > q.hw) a = PI - a; float zc = q.z1 - R; if (ring <= 0) ring = s.hd / b.scl; const std::vector<vec2>& in = q.arc; int seg = int(in.size()) - 1;
        std::vector<vec2> last = in; int id = o * 1301; const size_t first = drawn.size(); (void)first;
        for (int k = 0; k < n; k++) { float r0 = R + k * ring, r1 = r0 + ring; int N = std::max(3, int(std::round(2 * a * (r0 + r1) / 2 * b.scl / s.course))); if (k == 0) N = std::max(1, N / seg) * seg; Reg g; g.kind = DRAWN; std::vector<vec2> A, B; auto P = [&](float r, float f) { float w = PI / 2 - a + 2 * a * f; return vec2{q.x + r * std::cos(w), zc + r * std::sin(w)}; };
            for (int i = 0; i <= N; i++) { float f = float(i) / N; A.push_back(k ? P(r0, f) : chord(in, f)); B.push_back(P(r1, f)); } for (int i = 0; i < N; i++) quad(A[size_t(i)], B[size_t(i)], B[size_t(i + 1)], A[size_t(i + 1)], ring, s.course / b.scl, id++, k), drawn.back().y = step * (n - k); if (step > 0) backs.push_back({B, step * (n - 1 - k), step});
            g.p = A; for (int i = N; i >= 0; i--) g.p.push_back(B[size_t(i)]); box(g); regs.push_back(g); if (k) { Reg h; h.kind = DRAWN; h.p = last; for (int i = N; i >= 0; i--) h.p.push_back(A[size_t(i)]); box(h); } last = B; }
    }
    void around(float x, float z, float rx, float rz, float ring, float a0, float a1) { float len = (a1 - a0) * std::sqrt((rx * rx + rz * rz) / 2 + ring * (rx + rz) / 2); int N = std::max(8, int(std::round(len * b.scl / s.course))); int seg = 28; if (a1 - a0 > 6.2f) N = std::max(seg, (N + seg / 2) / seg * seg); Reg g; g.kind = DRAWN; std::vector<vec2> A, B; for (int i = 0; i <= N; i++) { float a = a0 + (a1 - a0) * i / N, f = a / (2 * PI) * seg; int k = int(std::floor(f + 1e-4f)); float fr = clampf(f - k, 0, 1); auto P = [&](float c, float e) { return vec2{x + (rx + e) * std::cos(c), z + (rz + e) * std::sin(c)}; }; A.push_back(mix2(P(2 * PI * k / seg, 0), P(2 * PI * (k + 1) / seg, 0), fr)); B.push_back(P(a, ring)); }
        for (int i = 0; i < N; i++) quad(A[size_t(i)], B[size_t(i)], B[size_t(i + 1)], A[size_t(i + 1)], ring, s.course / b.scl, i, 9); g.p = B; if (a1 - a0 < 6.2f) for (int i = N; i >= 0; i--) g.p.push_back(A[size_t(i)]); else g.p.pop_back(); box(g); if (a1 - a0 > 6.2f && !regs.empty()) regs.insert(regs.end() - 1, g); else regs.push_back(g); }      // gauged bricks round an oval
    void build();
    int triangles = 0;
private:
    enum Kind { HOLE, DRAWN, BAND, PLANE, TONE, DIAPER, STRIP };
    struct Attr { int kind = -1, band = -1; float y = 0; uint8_t e1 = 0; Tint t; bool same(const Attr& o) const { return kind == o.kind && band == o.band && std::fabs(y - o.y) < 1e-4f && e1 == o.e1 && t.r == o.t.r && t.g == o.t.g && t.b == o.t.b; } };
    struct Trap { float z0, z1, l0, r0, l1, r1; Attr a; };
    std::vector<vec2> V;                                        // every corner of the drawing, by height
    std::vector<vec2> onLine(vec2 a, vec2 c) const; Attr look(vec2 q) const; void fan(const std::vector<vec3>& p, const std::vector<vec2>& uv, vec3 n, Tint c, uint8_t e1, uint8_t e3);
    struct Lin { float x, z, c; float at(vec2 p) const { return x * p.x + z * p.y + c; } };
    struct Reg { std::vector<vec2> p; int kind = HOLE; float x0, x1, z0, z1, y = 0; Lin a{}, c{}; uint8_t e1 = 0, e3 = 0; Tint t{0, 0, 0}; int open = -1, base = 0; };
    struct Drawn { std::vector<vec2> p, uv; uint8_t e1, e3; Tint t; float y; };
    struct Stop { float x; int type, prio; float u = 0; int n = 0; };           // type 0: bricks begin here, 1: they end here, 2: they run on
    std::vector<Reg> regs; std::vector<Open> ops; std::vector<Stop> stops; std::vector<Drawn> drawn; std::vector<std::pair<std::vector<vec2>, float>> holes; struct Back { std::vector<vec2> p; float y, d; }; std::vector<Back> backs; int bandNo = 0;
    static vec2 mix2(vec2 a, vec2 c, float f) { return a * (1 - f) + c * f; }
    static void box(Reg& r) { r.x0 = r.z0 = FLT_MAX; r.x1 = r.z1 = -FLT_MAX; for (auto& q : r.p) { r.x0 = std::min(r.x0, q.x); r.x1 = std::max(r.x1, q.x); r.z0 = std::min(r.z0, q.y); r.z1 = std::max(r.z1, q.y); } }
    static Reg rect(float x0, float x1, float z0, float z1) { Reg r; r.p = {{x0, z0}, {x1, z0}, {x1, z1}, {x0, z1}}; box(r); return r; }
    static bool inside(const Reg& r, vec2 q) { if (q.x < r.x0 || q.x > r.x1 || q.y < r.z0 || q.y > r.z1) return false; bool in = false; size_t n = r.p.size(); for (size_t i = 0, j = n - 1; i < n; j = i++) { vec2 a = r.p[i], c = r.p[j]; if ((a.y > q.y) != (c.y > q.y) && q.x < (c.x - a.x) * (q.y - a.y) / (c.y - a.y) + a.x) in = !in; } return in; }
    static vec2 chord(const std::vector<vec2>& p, float f) { float g = f * (p.size() - 1); size_t k = std::min(p.size() - 2, size_t(g + 1e-4f)); return mix2(p[k], p[k + 1], clampf(g - k, 0, 1)); }
    void arcPts(Open& o) { float R = (o.hw * o.hw + o.rise * o.rise) / (2 * o.rise), a = std::asin(clampf(o.hw / R, 0, 1)); if (o.rise > o.hw) a = PI - a; float zc = o.z1 - R; int n = std::max(6, int(std::ceil(a * std::sqrt(R / .005f) / 2)) * 2); n = std::min(n, 40); for (int k = 0; k <= n; k++) { float w = PI / 2 - a + 2 * a * k / n; o.arc.push_back({o.x + R * std::cos(w), zc + R * std::sin(w)}); } }
    int fitN(float len, float w) const { return std::max(1, int(std::round(len * b.scl / w))); }
    void band(float x0, float x1, float z0, float z1, float L, float H, Lin a, Lin c, float out, Tint tc) { Reg r = rect(x0, x1, z0, z1); r.kind = BAND; r.a = a; r.c = c; r.y = -out; r.e1 = mm(L * b.scl, .002f); r.e3 = mm(H * b.scl, .001f); r.t = tc; r.base = 40 + 611 * ++bandNo; regs.push_back(r); }
    void quad(vec2 a, vec2 c, vec2 d, vec2 e, float L, float H, int id, int row) { Drawn D; D.p = {a, c, d, e}; float i = float(id % 3989), r = float(row * 5 + 3); D.uv = {{r, i}, {r + 1, i}, {r + 1, i + 1}, {r, i + 1}}; D.e1 = mm(L * b.scl, .002f); D.e3 = mm(H * b.scl, .001f); D.y = 0; D.t = {0, 0, 0}; if (cross(vec2{c.x - a.x, c.y - a.y}, vec2{d.x - a.x, d.y - a.y}) < 0) { std::reverse(D.p.begin(), D.p.end()); std::reverse(D.uv.begin(), D.uv.end()); } drawn.push_back(D); }
    void split(vec2 a, vec2 c, vec2 d, vec2 e, int k, int o) {      // one splayed brick of a flat arch, a stretcher and a piece on it by turns when it is taller than a brick
        float h = length(vec2{e.x - a.x, e.y - a.y}) * b.scl, H = length(vec2{c.x + d.x - a.x - e.x, c.y + d.y - a.y - e.y}) / 2; int n = h > s.st * 1.15f ? 2 : 1; float f = n == 1 ? 1 : clampf(s.st / h, .5f, .78f); if (n == 2 && (k & 1)) f = 1 - f; if (n == 1) { quad(a, e, d, c, h / b.scl, H, k + o * 131, 2); return; }
        vec2 g = mix2(a, e, f), i = mix2(c, d, f); quad(a, g, i, c, h * f / b.scl, H, k + o * 131, 2); quad(g, e, d, i, h * (1 - f) / b.scl, H, k + o * 131, 4); }
    static void clip(std::vector<vec2>& p, std::vector<vec2>& u, float x0, float x1, float z0, float z1) { for (int e = 0; e < 4 && !p.empty(); e++) { auto D = [&](vec2 q) { return e == 0 ? q.x - x0 : e == 1 ? x1 - q.x : e == 2 ? q.y - z0 : z1 - q.y; }; std::vector<vec2> P, U; for (size_t k = 0; k < p.size(); k++) { size_t n = (k + 1) % p.size(); float a = D(p[k]), c = D(p[n]); if (a >= 0) { P.push_back(p[k]); U.push_back(u[k]); } if ((a > 0 && c < 0) || (a < 0 && c > 0)) { float f = a / (a - c); P.push_back(mix2(p[k], p[n], f)); U.push_back(mix2(u[k], u[n], f)); } } p = P; u = U; } }
    float cu(int type, int n) const { float r = s.kind == 1 ? s.pair / 6 : 0; return type != 1 ? n * s.pair / 2 + s.joint / 2 : n * s.pair / 2 + r - s.joint / 2; }      // sheet coordinate of a corner: bricks begin (0) or end (1)
    int startsAt(int type, int n) const { return ((type != 1 || s.kind != 1 ? n : n + 1) % 2 + 2) % 2; }      // the courses that show a whole stretcher at that corner
    void lattice();
    float U(float x) const { if (stops.size() < 2) return x * b.scl; size_t k = 1; while (k + 1 < stops.size() && x > stops[k].x) k++; const Stop &a = stops[k - 1], &c = stops[k]; return a.u + (x - a.x) * (c.u - a.u) / (c.x - a.x); }
    const Stop* stopAt(float x) const { for (auto& q : stops) if (std::fabs(q.x - x) < .003f) return &q; return nullptr; }
    uint32_t put(vec3 p, vec3 n, float u, float v, Tint c, uint8_t e1, uint8_t e3) { b.tint = c; uint32_t k = b.vert(p, n, u, v, m); Vtx& q = b.v[k]; q.ex[1] = e1; q.ex[3] = e3; if (s.kind == 0 && ashH > 0 && std::fabs(n.z) < .5f) { float ph = ashZ / ashH - std::floor(ashZ / ashH); q.ex[3] = uint8_t(clampf(ashH * 100, 1, 255)); q.ex[1] = uint8_t(ph * 255); } if (rainZ < 1e8f) q.ex[0] = uint8_t(clampf((rainZ - p.z) * (127 / 8.f), 0, 127)); return k; }
    void side(float x, float y0, float y1, const std::vector<float>& zs, bool right, int par, Tint c);      // return of a step or a jamb: y0 front; right: its face looks to +x
};
// ---- stone -------------------------------------------------------------------------------------
// One block standing `d` forward of the plane y, its edges bevelled over `bev` (V joints) or square (bev 0). p counter-clockwise from outside
inline void block(MeshBuilder& b, const std::vector<vec2>& p, float y, float d, float bev, Mat m) {
    size_t n = p.size(); std::vector<vec3> f; std::vector<vec2> in(n); for (size_t k = 0; k < n; k++) { vec2 a = normalize(p[k] - p[(k + n - 1) % n]), c = normalize(p[(k + 1) % n] - p[k]), na{-a.y, a.x}, nc{-c.y, c.x}; vec2 h = na + nc; float l = std::max(.2f, dot(h, na)); in[k] = p[k] + h * (bev / l); f.push_back({in[k].x, y - d, in[k].y}); }
    b.poly(f, m); if (d > 0) for (size_t k = 0; k < n; k++) { size_t j = (k + 1) % n; b.quad({p[k].x, y, p[k].y}, {p[j].x, y, p[j].y}, f[j], f[k], m); }
}
inline void block(MeshBuilder& b, float x0, float x1, float z0, float z1, float y, float d, float bev, Mat m) { block(b, {{x0, z0}, {x1, z0}, {x1, z1}, {x0, z1}}, y, d, bev, m); }
// Rounded rustication (Pulitzer, tour 1884 and 1898 s): the lower edge of a stone is cut back in a broad round slope that runs out in a point towards the right end and stops short at the left one, upright joints are shallow
// V grooves, the upper edge is crisp and carries the shadow. slope: its height, d: its depth, stop, stopL: length over which it runs out at the right and at the left end, vee, vd: half width and depth of the upright groove,
// arris: small chamfer along the upper edge (0: left to the renderer, which rounds every hard edge by 9 mm), mid, dirt: tone of the slope at two thirds of its height and at the bottom of the joint
struct Dressed { float slope = .056f, d = .046f, stop = .075f, stopL = .022f, vee = .023f, vd = .011f, arris = 0, mid = .86f, dirt = .08f; };
// One such stone; its front lies in the plane y, the groove goes in to y + d, so nothing is needed behind it. l and r: x of its ends at the foot and at the top (they may slant). Ends: 0 joint
// with the next stone, 1 plain end, the slope runs out `margin` before it, 2 goes on (cut flat). gapLo, gapHi: stretch of the lower or upper edge over or under an opening, left uncut. 14 triangles
inline void dressed(MeshBuilder& b, vec2 l, vec2 r, float z0, float z1, float y, const Dressed& q, int e0, int e1, Mat m, float margin = .03f, bool lo = true, bool top = true, vec2 gapLo = {0, 0}, vec2 gapHi = {0, 0}) {
    const Tint t0 = b.tint; const float H = z1 - z0, t = std::min(q.slope, H * .4f), v0 = e0 ? 0 : q.vee, v1 = e1 ? 0 : q.vee; auto XL = [&](float z) { return l.x + (l.y - l.x) * (z - z0) / H; }; auto XR = [&](float z) { return r.x + (r.y - r.x) * (z - z0) / H; }; const float zt = z1 - q.arris;
    auto at = [&](size_t back, float deg, float k, float warm, int ao) { Vtx& v = b.v[b.v.size() - back]; if (deg >= 0) v.n = packN(b.xn({0, -std::cos(deg * PI / 180), -std::sin(deg * PI / 180)})); v.c[0] = uint8_t(t0.r * k); v.c[1] = uint8_t(t0.g * k * (1 - warm * .5f)); v.c[2] = uint8_t(t0.b * k * (1 - warm)); v.ex[2] = uint8_t(ao); };
    struct G { float a, b; bool sa, sb; }; G g[2]; int n = 0; if (lo) { float a = l.x + (e0 == 1 ? margin : v0), c = r.x - (e1 == 1 ? margin : v1); const bool sa = e0 != 2, sc = e1 != 2; if (gapLo.y > gapLo.x) { if (gapLo.x - margin - a > 2 * q.stop) g[n++] = {a, gapLo.x - margin, sa, true}; if (c - gapLo.y - margin > 2 * q.stop) g[n++] = {gapLo.y + margin, c, true, sc}; } else if (c - a > .05f) g[n++] = {a, c, sa, sc}; }
    float x = l.x + v0; for (int k = 0; k < n; k++) {      // face, from slope to slope
        const float a = g[k].a, c = g[k].b, w = std::min(q.stop, (c - a) * .45f), wl = std::min(q.stopL, w), a1 = a + (g[k].sa ? wl : 0), c1 = c - (g[k].sb ? w : 0), xe = k + 1 < n ? (c + g[k + 1].a) / 2 : r.x - v1, f = .70f, ym = y + q.d * f, zm = z0 + t * (1 - f), yb = y + q.d; const float ua = k ? x : XL(zt) + v0, ue = k + 1 < n ? xe : XR(zt) - v1;
        b.quad({a1, y, z0 + t}, {c1, y, z0 + t}, {ue, y, zt}, {ua, y, zt}, m); const float qa = !k && !e0 && g[k].sa ? z0 + t * v0 / (v0 + wl) : z0, qc = k + 1 == n && !e1 && g[k].sb ? z0 + t * v1 / (v1 + w) : z0; if (x < a - .001f) b.quad({x, y, z0}, {a, y, z0}, {a1, y, z0 + t}, {ua, y, zt}, m); else if (a1 > x + .001f) b.tri({x, y, qa}, {a1, y, z0 + t}, {ua, y, zt}, m); else if (std::fabs(ua - x) > .001f) b.tri({a1, y, z0 + t}, {ua, y, zt}, {x, y, z0 + t}, m);
        if (xe > c + .001f) b.quad({c1, y, z0 + t}, {c, y, z0}, {xe, y, z0}, {ue, y, zt}, m); else if (c1 < xe - .001f) b.tri({c1, y, z0 + t}, {c, y, qc}, {ue, y, zt}, m);
        b.quad({a1, ym, zm}, {c1, ym, zm}, {c1, y, z0 + t}, {a1, y, z0 + t}, m); at(4, 42, q.mid, .09f, 235); at(3, 42, q.mid, .09f, 235); at(2, 0, 1, 0, 255); at(1, 0, 1, 0, 255);
        b.quad({a1, yb, z0}, {c1, yb, z0}, {c1, ym, zm}, {a1, ym, zm}, m); at(4, 70, q.dirt, .10f, 120); at(3, 70, q.dirt, .10f, 120); at(2, 42, q.mid, .09f, 235); at(1, 42, q.mid, .09f, 235);
        auto end = [&](float p, float p1, bool joint, bool left) {      // where the slope runs out: at a joint in the bottom of the V groove, else in the face
            const float o = left ? p - v0 : p + v1, vz = z0 + t * (joint ? std::fabs(p - o) / std::fabs(p1 - o) : 0); const vec3 T{joint ? o : p, joint ? y + q.vd : y, z0}, B{p1, yb, z0}, A{p1, y, z0 + t}, Q{p, y, vz}; if (left) { if (joint) b.quad(T, B, A, Q, m); else b.tri(T, B, A, m); } else if (joint) b.quad(B, T, Q, A, m); else b.tri(B, T, A, m);
            const int c0 = joint ? 4 : 3; auto up = [&](int k, float deg, float side, float tone, int ao) { at(size_t(k), -1, tone, .05f, ao); const float d = deg * PI / 180; b.v[b.v.size() - size_t(k)].n = packN(b.xn(normalize({left ? side : -side, -std::cos(d), -std::sin(d)}))); }; up(left ? c0 : c0 - 1, 30, 0, q.mid, 245); up(left ? c0 - 1 : c0, 42, 0, q.mid * .7f, 225); up(left ? c0 - 2 : 1, 12, .1f, 1, 250); if (joint) up(left ? 1 : 2, 12, .1f, 1, 250); };
        if (g[k].sa) end(a, a1, !k && !e0, true); if (g[k].sb) end(c, c1, k + 1 == n && !e1, false);
        x = xe; }
    if (!n) b.quad({l.x + v0, y, z0}, {r.x - v1, y, z0}, {XR(zt) - v1, y, zt}, {XL(zt) + v0, y, zt}, m);
    const float ws = std::min(q.stop, (r.x - l.x - v0 - v1) * .45f), vz = n ? t * q.vee / (q.vee + ws) : 0, vl = n ? t * q.vee / (q.vee + std::min(q.stopL, ws)) : 0; if (!e0) { b.quad({l.x, y + q.vd, z0}, {l.x + v0, y, z0 + vl}, {l.y + v0, y, z1}, {l.y, y + q.vd, z1}, m); at(4, -1, .86f, .02f, 215); at(1, -1, .86f, .02f, 215); } if (!e1) { b.quad({r.x - v1, y, z0 + vz}, {r.x, y + q.vd, z0}, {r.y, y + q.vd, z1}, {r.y - v1, y, z1}, m); at(3, -1, .86f, .02f, 215); at(2, -1, .86f, .02f, 215); }
    if (q.arris > 0) b.quad({XL(zt) + v0, y, zt}, {XR(zt) - v1, y, zt}, {r.y - v1, y + q.arris, z1}, {l.y + v0, y + q.arris, z1}, m);
    if (top) { auto lid = [&](float a, float c) { if (c - a < .01f) return; b.quad({a, y + q.arris, z1}, {c, y + q.arris, z1}, {c, y + q.d, z1}, {a, y + q.d, z1}, m); at(2, -1, .45f, .1f, 130); at(1, -1, .45f, .1f, 130); }; if (gapHi.y > gapHi.x) { lid(l.y, gapHi.x); lid(gapHi.y, r.y); } else lid(l.y, r.y); }
    b.tint = t0;
}
// The same stone with any outline (voussoirs, blocks that bend into an arch, stones of a flat arch). P: corners counter-clockwise as seen from the front, e: one letter for each edge P[i]..P[i+1]:
// 's' bed joint with the slope, 'v' V groove, 't' crisp upper edge with the dark shelf behind it, 'n' edge of an opening (the joints run out before it), 'c' cut flat (it meets another plane).
// Returns the corners of the face, which the caller fills (it need not be convex); neighbours must share their corners, nothing is needed behind
inline std::vector<vec2> cushion(MeshBuilder& b, const std::vector<vec2>& P, const std::string& e, float y, const Dressed& q, Mat m) {
    const size_t n = P.size(); const Tint t0 = b.tint; auto wd = [&](char c) { return c == 's' ? q.slope : c == 'v' ? q.vee : 0.f; }; auto dir = [&](size_t i) { return normalize(P[(i + 1) % n] - P[i]); };
    auto dp = [&](size_t i) { const char a = e[(i + n - 1) % n], c = e[i]; if (a == 'n' || c == 'n') return 0.f; if (a == 'v' || c == 'v') return q.vd; if (a == 's' || c == 's') return q.d; return 0.f; };
    std::vector<vec2> Q(n); for (size_t i = 0; i < n; i++) { const size_t h = (i + n - 1) % n; const vec2 u = dir(h), v = dir(i), nu{-u.y, u.x}, nv{-v.y, v.x}; const float a = wd(e[h]), c = wd(e[i]), cr = u.x * v.y - u.y * v.x; if (std::fabs(cr) < .08f) { Q[i] = P[i] + nv * std::max(a, c); continue; } const vec2 w = nv * c - nu * a; Q[i] = P[i] + nu * a + u * ((w.x * v.y - w.y * v.x) / cr); }
    auto at = [&](size_t back, vec3 N, float k, float warm, int ao) { Vtx& v = b.v[b.v.size() - back]; v.n = packN(b.xn(normalize(N))); v.c[0] = uint8_t(t0.r * k); v.c[1] = uint8_t(t0.g * k * (1 - warm * .5f)); v.c[2] = uint8_t(t0.b * k * (1 - warm)); v.ex[2] = uint8_t(ao); };
    for (size_t i = 0; i < n; i++) { const size_t j = (i + 1) % n; const char c = e[i]; if (c == 'n' || c == 'c') continue; const vec2 u = dir(i), in{-u.y, u.x}; const float L = length(P[j] - P[i]), D0 = dp(i), D1 = dp(j);
        auto V = [&](vec2 p, float d) { return vec3{p.x, y + d, p.y}; }; auto dn = [&](float g) { return vec3{-in.x * std::sin(g), -std::cos(g), -in.y * std::sin(g)}; };      // normal tipped by g towards the joint
        if (c == 't') { b.quad(V(P[j], 0), V(P[i], 0), V(P[i], q.d), V(P[j], q.d), m); const vec3 up{0, 0, 1}; at(4, up, 1, 0, 230); at(3, up, 1, 0, 230); at(2, up, .45f, .1f, 130); at(1, up, .45f, .1f, 130); continue; }
        if (c == 'v') { b.quad(V(P[i], D0), V(P[j], D1), V(Q[j], 0), V(Q[i], 0), m); const float vt = std::min(.84f, q.mid + .10f); at(4, dn(.42f), vt, .03f, 205); at(3, dn(.42f), vt, .03f, 205); at(2, dn(.1f), 1, 0, 250); at(1, dn(.1f), 1, 0, 250); continue; }
        const bool ea = e[(i + n - 1) % n] != 'c', ec = e[j] != 'c'; const float w0 = ea ? std::min(q.stopL, L * .35f) : 0, w1 = ec ? std::min(q.stop, L * .45f) : 0, f = .70f; const vec2 A = P[i] + u * w0, C = P[j] - u * w1; auto S = [&](vec2 p, float k) { return p + in * (q.slope * k); };
        b.quad(V(S(A, 1 - f), q.d * f), V(S(C, 1 - f), q.d * f), V(S(C, 1), 0), V(S(A, 1), 0), m); at(4, dn(.73f), q.mid, .09f, 235); at(3, dn(.73f), q.mid, .09f, 235); at(2, dn(.0f), 1, 0, 255); at(1, dn(.0f), 1, 0, 255);
        b.quad(V(A, q.d), V(C, q.d), V(S(C, 1 - f), q.d * f), V(S(A, 1 - f), q.d * f), m); at(4, dn(1.22f), q.dirt, .10f, 90); at(3, dn(1.22f), q.dirt, .10f, 90); at(2, dn(.73f), q.mid, .09f, 235); at(1, dn(.73f), q.mid, .09f, 235);
        if (ea) { b.quad(V(P[i], D0), V(A, q.d), V(S(A, 1), 0), V(Q[i], 0), m); at(4, dn(.2f), .9f, .03f, 230); at(3, dn(.73f), q.mid * .6f, .09f, 190); at(2, dn(.1f), 1, 0, 250); at(1, dn(.1f), 1, 0, 250); }
        if (ec) { b.quad(V(C, q.d), V(P[j], D1), V(Q[j], 0), V(S(C, 1), 0), m); at(4, dn(.73f), q.mid * .6f, .09f, 190); at(3, dn(.2f), .9f, .03f, 230); at(2, dn(.1f), 1, 0, 250); at(1, dn(.1f), 1, 0, 250); } }
    return Q;
}
struct Rustic { float ch = .5f, len = 1.2f, d = .03f, bev = .03f, groove = 0; Tint t{243, 234, 217}; Mat m = M_LIMESTONE; float vary = .05f; float slope = 0, stop = .075f, stopL = .022f, vee = .023f, arris = 0, margin = .012f; };       // course height, mean length, relief, bevel, flat bottom of the channel between two blocks; slope > 0: rounded rustication (Dressed above), d is then the depth of the bed joint, margin what stays smooth before an opening or a corner
// Channelled or V-jointed ashlar between x0 and x1. Obstacles are convex outlines (openings, flat arches): blocks end on them. The courses are fitted to z0..z1
inline void rustic(MeshBuilder& b, float x0, float x1, float z0, float z1, const Rustic& r, const std::vector<std::vector<vec2>>& obs = {}, float y = 0) {
    int n = std::max(1, int(std::round((z1 - z0) / r.ch))); float h = (z1 - z0) / n, g = r.groove / 2; Tint t0 = b.tint;
    for (int k = 0; k < n; k++) { float a = z0 + k * h, c = a + h, zm = (a + c) / 2; struct S { float l0, l1, r0, r1; }; std::vector<S> cut;
        for (auto& o : obs) { auto X = [&](float z, bool hi) { float v = hi ? -FLT_MAX : FLT_MAX; for (size_t i = 0; i < o.size(); i++) { vec2 p = o[i], q = o[(i + 1) % o.size()]; if ((p.y - z) * (q.y - z) > 1e-9f || std::fabs(p.y - q.y) < 1e-6f) continue; float x = p.x + (q.x - p.x) * (z - p.y) / (q.y - p.y); v = hi ? std::max(v, x) : std::min(v, x); } return v; };
            float lo = FLT_MAX, hi = -FLT_MAX; for (auto& p : o) { lo = std::min(lo, p.y); hi = std::max(hi, p.y); } if (zm < lo || zm > hi) continue; float za = std::max(a, lo + 1e-4f), zc = std::min(c, hi - 1e-4f); cut.push_back({X(za, false), X(zc, false), X(za, true), X(zc, true)}); }
        std::sort(cut.begin(), cut.end(), [](const S& p, const S& q) { return p.l0 < q.l0; }); cut.push_back({x1, x1, x1, x1}); float p0 = x0, p1 = x0; int idx = 0; for (auto& q : cut) { float L = (q.l0 + q.l1 - p0 - p1) / 2; if (L > .02f) { float st = r.len * (k & 1 ? .5f : 1); int m = std::max(1, int(std::round((L - (k & 1 && L > r.len ? st : 0)) / r.len)) + (k & 1 && L > r.len ? 1 : 0)); bool alt = (k & 1) && L > 1.4f * r.len; if (alt) m = std::max(2, int(std::round(L / r.len)) + 1);
                for (int i = 0; i < m; i++) { auto F = [&](int j) { return alt ? j == 0 ? 0.f : j == m ? 1.f : (j - .5f) / (m - 1) : float(j) / m; }; float f0 = F(i), f1 = F(i + 1); b.tint = vary(r.t, hash2(int(std::floor((p0 + 97) * 41)) + i * 7 + idx * 131, k * 13 + int(a * 10)), r.vary); if (r.slope > 0) { dressed(b, {mixf(p0, q.l0, f0), mixf(p1, q.l1, f0)}, {mixf(p0, q.l0, f1), mixf(p1, q.l1, f1)}, a, c, y - r.d, {r.slope, r.d, r.stop, r.stopL, r.vee, r.vee * .48f, r.arris}, i ? 0 : 1, i + 1 < m ? 0 : 1, r.m, r.margin); continue; } block(b, {{mixf(p0, q.l0, f0) + g, a + g}, {mixf(p0, q.l0, f1) - g, a + g}, {mixf(p1, q.l1, f1) - g, c - g}, {mixf(p1, q.l1, f0) + g, c - g}}, y, r.d, r.bev, r.m); } }
            p0 = q.r0; p1 = q.r1; idx++; } }
    b.tint = t0;
}
// Flat arch of stone voussoirs over an opening (n odd), the key standing kd further forward and kh higher. Returns its outline for rustic() or Wall::leave
inline std::vector<vec2> voussoirs(MeshBuilder& b, float x, float hw, float z, float h, int n, float spread, float d, float bev, Mat m, Tint t, float kd = .03f, float kh = 0, float y = 0) { Tint t0 = b.tint; std::vector<vec2> out{{x - hw, z}, {x + hw, z}, {x + hw + spread, z + h}, {x - hw - spread, z + h}}; for (int k = 0; k < n; k++) { float f0 = 2.f * k / n - 1, f1 = 2.f * (k + 1) / n - 1; bool key = k == n / 2; b.tint = vary(t, hash2(int(x * 53), k)); block(b, {{x + f0 * hw, z}, {x + f1 * hw, z}, {x + f1 * (hw + spread), z + h + (key ? kh : 0)}, {x + f0 * (hw + spread), z + h + (key ? kh : 0)}}, y, d + (key ? kd : 0), bev, m); } b.tint = t0; return out; }
// Corner stones, long and short by turns. dir +1: the wall lies to the right of the corner x. The other face of the corner is drawn too: turn = its frame seen from there is not needed, the return runs into y
inline void quoins(MeshBuilder& b, float x, int dir, float z0, float z1, float h, float lng, float sht, float d, float bev, Mat m, Tint t, float y = 0, bool turn = true) {
    int n = std::max(1, int(std::round((z1 - z0) / h))); h = (z1 - z0) / n; Tint t0 = b.tint; for (int k = 0; k < n; k++) { float L = k & 1 ? sht : lng, S = k & 1 ? lng : sht, za = z0 + k * h, zb = za + h; b.tint = vary(t, hash2(int(x * 31 + b.org.x * 17), k)); float xc = x - dir * d, xe = x + dir * L; block(b, std::min(xc, xe), std::max(xc, xe), za, zb, y, d, bev, m);
        if (turn) { float x0 = xc, x1 = x + dir * (d > 0 ? bev - d : 0); float za2 = za + bev, zb2 = zb - bev, ya = y - d + bev, yb = y + S - bev; if (dir > 0) { b.quad({x0, yb, za2}, {x0, ya, za2}, {x0, ya, zb2}, {x0, yb, zb2}, m); b.quad({x, yb + bev, za}, {x, y - d + bev, za}, {x0, ya, za2}, {x0, yb, za2}, m); b.quad({x0, yb, zb2}, {x0, ya, zb2}, {x, y - d + bev, zb}, {x, yb + bev, zb}, m); b.quad({x, yb + bev, za}, {x0, yb, za2}, {x0, yb, zb2}, {x, yb + bev, zb}, m); } else { b.quad({x0, ya, za2}, {x0, yb, za2}, {x0, yb, zb2}, {x0, ya, zb2}, m); b.quad({x, y - d + bev, za}, {x, yb + bev, za}, {x0, yb, za2}, {x0, ya, za2}, m); b.quad({x0, ya, zb2}, {x0, yb, zb2}, {x, yb + bev, zb}, {x, y - d + bev, zb}, m); b.quad({x0, yb, za2}, {x, yb + bev, za}, {x, yb + bev, zb}, {x0, yb, zb2}, m); } (void)x1; } } b.tint = t0;
}
// Blocks up the two jambs of an opening, long and short by turns
inline void jambBlocks(MeshBuilder& b, float x, float hw, float z0, float z1, float h, float lng, float sht, float d, float bev, Mat m, Tint t, float y = 0) { int n = std::max(1, int(std::round((z1 - z0) / h))); h = (z1 - z0) / n; Tint t0 = b.tint; for (int k = 0; k < n; k++) for (int e = -1; e <= 1; e += 2) { float L = k & 1 ? sht : lng, a = x + e * hw, c = a + e * L; b.tint = vary(t, hash2(int(x * 37) + e, k)); block(b, std::min(a, c), std::max(a, c), z0 + k * h, z0 + (k + 1) * h, y, d, bev, m); } b.tint = t0; }
// Channel between two courses, from top to bottom: the stone above ends in a crisp lower edge, then a slot of height h and depth d, then the upper edge of the stone below, rolled back over `roll`.
// back, edge: tone of the bottom of the slot and of the roll where it dives into it (soot and lichen gather there). Tones are vertex tints, which the shader squares. Hamilton (1358, 1386 s): {.024, .026, .060}; Philosophy (1206, 1210 s): {.042, .024, .032}
struct Slot { float h = .024f, d = .026f, roll = .060f, back = .70f, edge = .80f, open = 0; /* open: 0 to 1, how much light still reaches the bottom */ float up() const { return h / 2; } float lo() const { return -h / 2 - roll; } };
// One such channel along the wall from A to B (points on the plan, the face looks to the right of the way), zj: middle of the slot. Ends: 0 cut flat, 1 convex corner (the channel of the next wall meets
// it), 3 the same in a corner that goes in, 2 it stops there in the face. Everything between zj + up() and zj + lo() is drawn; 8 to 14 triangles
inline void slot(MeshBuilder& b, vec2 A, vec2 B, float zj, const Slot& q, Mat m, int ea = 0, int eb = 0) {
    const Tint t0 = b.tint; const float L = length(B - A); if (L < .01f) return; const vec2 u = (B - A) * (1 / L), in{-u.y, u.x}; const bool fine = q.roll > .035f; const float f = zj - q.h / 2;
    struct R { float z, y, k, deg, ao; }; R r[5] = {{zj + q.h / 2, q.d, q.back * .85f, 0, 110}, {f, q.d, q.back, 0, 125}, {f, q.d, q.edge, 58, 190}, {f - q.roll * .36f, q.d * .32f, mixf(q.edge, 1.f, .55f), 24, 235}, {f - q.roll, 0, 1, 2, 255}};
    auto P = [&](float s, float y, float z) { return vec3{A.x + u.x * s + in.x * y, A.y + u.y * s + in.y * y, z}; }; auto xa = [&](float y) { return ea == 1 ? y : ea == 2 ? y * .8f : ea == 3 ? -y : 0.f; }; auto xb = [&](float y) { return L - (eb == 1 ? y : eb == 2 ? y * .8f : eb == 3 ? -y : 0.f); };
    auto at = [&](size_t back, const R& v) { Vtx& w = b.v[b.v.size() - back]; const float d = v.deg * PI / 180; w.n = packN(b.xn({-in.x * std::cos(d), -in.y * std::cos(d), std::sin(d)})); w.c[0] = uint8_t(t0.r * v.k); w.c[1] = uint8_t(t0.g * v.k * .99f); w.c[2] = uint8_t(t0.b * v.k * .97f); w.ex[2] = uint8_t(v.ao + (255 - v.ao) * q.open); };
    auto row = [&](const R& t, const R& l) { b.quad(P(xa(l.y), l.y, l.z), P(xb(l.y), l.y, l.z), P(xb(t.y), t.y, t.z), P(xa(t.y), t.y, t.z), m); at(4, l); at(3, l); at(2, t); at(1, t); };
    row(r[0], r[1]); if (fine) { row(r[2], r[3]); row(r[3], r[4]); } else { r[2].deg = r[4].deg = 45; r[2].k = mixf(q.edge, 1.f, .4f); row(r[2], r[4]); }
    b.quad(P(0, 0, r[0].z), P(xa(q.d), q.d, r[0].z), P(xb(q.d), q.d, r[0].z), P(L, 0, r[0].z), m); at(4, {0, 0, .85f, -90, 200}); at(3, {0, 0, q.back * .85f, -90, 110}); at(2, {0, 0, q.back * .85f, -90, 110}); at(1, {0, 0, .85f, -90, 200});      // under the upper stone
    b.tint = shade(t0, .7f); if (ea == 2) { b.tri(P(0, 0, r[4].z), P(xa(q.d), q.d, f), P(xa(q.d), q.d, r[0].z), m); b.tri(P(0, 0, r[4].z), P(xa(q.d), q.d, r[0].z), P(0, 0, r[0].z), m); } if (eb == 2) { b.tri(P(xb(q.d), q.d, f), P(L, 0, r[4].z), P(L, 0, r[0].z), m); b.tri(P(xb(q.d), q.d, f), P(L, 0, r[0].z), P(xb(q.d), q.d, r[0].z), m); } b.tint = t0;
}
// Face of n equal courses with such channels between them, which stop mL and mR short of its ends
inline void channels(MeshBuilder& b, float x0, float x1, float z0, float z1, int n, float y, Mat m, float mL = .05f, float mR = .05f, const Slot& q = {}) {
    const float h = (z1 - z0) / n, a = x0 + mL, c = x1 - mR; b.quad({x0, y, z0}, {a, y, z0}, {a, y, z1}, {x0, y, z1}, m); b.quad({c, y, z0}, {x1, y, z0}, {x1, y, z1}, {c, y, z1}, m);
    for (int k = 0; k < n; k++) { const float za = k ? z0 + k * h + q.up() : z0, zb = k + 1 < n ? z0 + (k + 1) * h + q.lo() : z1; b.quad({a, y, za}, {c, y, za}, {c, y, zb}, {a, y, zb}, m); if (k + 1 < n) slot(b, {a, y}, {c, y}, z0 + (k + 1) * h, q, m, 2, 2); }
}
// Stone pier of n courses parted by V channels (gh high, gd deep) that stop mL and mR before its edges. y: its face
inline void channels(MeshBuilder& b, float x0, float x1, float z0, float z1, int n, float y, Mat m, float mL, float mR, float gh, float gd = .026f, float dirt = .62f) {      // dirt: how much darker the bottom of a channel is
    const Tint t0 = b.tint, t1 = shade(t0, dirt); float h = (z1 - z0) / n, a = x0 + mL, c = x1 - mR, g = gh / 2; b.quad({x0, y, z0}, {a, y, z0}, {a, y, z1}, {x0, y, z1}, m); b.quad({c, y, z0}, {x1, y, z0}, {x1, y, z1}, {c, y, z1}, m);
    for (int k = 0; k < n; k++) { float za = z0 + k * h + (k ? g : 0), zb = z0 + (k + 1) * h - (k + 1 < n ? g : 0), zm = zb + g; b.quad({a, y, za}, {c, y, za}, {c, y, zb}, {a, y, zb}, m); if (k + 1 == n) break; vec3 A{a + g, y + gd, zm}, C{c - g, y + gd, zm}; b.tint = t1; b.quad({a, y, zb}, {c, y, zb}, C, A, m); b.quad(A, C, {c, y, zb + gh}, {a, y, zb + gh}, m); b.tri({a, y, zb}, A, {a, y, zb + gh}, m); b.tri({c, y, zb}, {c, y, zb + gh}, C, m); b.tint = t0; }
}
// Face with a sunk panel: a margin all round (mb below, mt above), a slope of width w down to the field d deeper, a fillet in the slope
inline void sunk(MeshBuilder& b, float x0, float x1, float z0, float z1, float y, float mg, float mb, float mt, float w, float d, Mat m) {
    struct R { float a, c, e, f, y; }; R r[5] = {{x0, x1, z0, z1, y}, {x0 + mg, x1 - mg, z0 + mb, z1 - mt, y}, {x0 + mg + w * .3f, x1 - mg - w * .3f, z0 + mb + w * .3f, z1 - mt - w * .3f, y + d * .55f}, {x0 + mg + w * .75f, x1 - mg - w * .75f, z0 + mb + w * .75f, z1 - mt - w * .75f, y + d * .62f}, {x0 + mg + w, x1 - mg - w, z0 + mb + w, z1 - mt - w, y + d}};
    for (int k = 0; k < 4; k++) { const R &p = r[k], &q = r[k + 1]; b.quad({p.a, p.y, p.e}, {p.c, p.y, p.e}, {q.c, q.y, q.e}, {q.a, q.y, q.e}, m); b.quad({p.c, p.y, p.e}, {p.c, p.y, p.f}, {q.c, q.y, q.f}, {q.c, q.y, q.e}, m); b.quad({p.c, p.y, p.f}, {p.a, p.y, p.f}, {q.a, q.y, q.f}, {q.c, q.y, q.f}, m); b.quad({p.a, p.y, p.f}, {p.a, p.y, p.e}, {q.a, q.y, q.e}, {q.a, q.y, q.f}, m); }
    b.quad({r[4].a, r[4].y, r[4].e}, {r[4].c, r[4].y, r[4].e}, {r[4].c, r[4].y, r[4].f}, {r[4].a, r[4].y, r[4].f}, m);
}
// ---- mouldings: a profile drawn from the wall outward, from the bottom up, with smooth curves
struct Mould {
    struct P { float o, z; vec2 n0, n1; }; std::vector<P> p; float o = 0, z = 0;      // n0: normal of the piece below, n1: of the piece above
    Mould() { p.push_back({0, 0, {}, {}}); }
    Mould& to(float O, float Z) { vec2 d = normalize(vec2{O - o, Z - z}), n{d.y, -d.x}; p.back().n1 = n; o = O; z = Z; p.push_back({o, z, n, n}); return *this; }
    Mould& up(float h) { return to(o, z + h); } Mould& out(float d) { return to(o + d, z); } Mould& in(float d) { return to(o - d, z); } Mould& slope(float d, float h) { return to(o + d, z + h); }
    template <class F> Mould& curve(int n, F f) { float o0 = o, z0 = z; std::vector<vec2> q; for (int k = 0; k <= n; k++) q.push_back(f(float(k) / n)); for (int k = 0; k <= n; k++) { vec2 d = normalize((k < n ? q[size_t(k + 1)] : q[size_t(k)]) - (k ? q[size_t(k - 1)] : q[size_t(k)])), nn{d.y, -d.x}; if (k == 0) { p.back().n1 = nn; continue; } o = o0 + q[size_t(k)].x; z = z0 + q[size_t(k)].y; p.push_back({o, z, nn, nn}); } return *this; }
    Mould& ovolo(float d, float h, int n = 5) { return curve(n, [=](float t) { float a = t * PI / 2; return vec2{d * std::sin(a), h * (1 - std::cos(a))}; }); }          // quarter round, bulging out
    Mould& cavetto(float d, float h, int n = 5) { return curve(n, [=](float t) { float a = t * PI / 2; return vec2{d * (1 - std::cos(a)), h * std::sin(a)}; }); }        // hollow
    Mould& cyma(float d, float h, int n = 8) { return curve(n, [=](float t) { return vec2{d * (t - std::sin(2 * PI * t) / (2 * PI) * .9f), h * t}; }); }                    // cyma recta: hollow over round, the top of a cornice
    Mould& reversa(float d, float h, int n = 8) { return curve(n, [=](float t) { return vec2{d * (t + std::sin(2 * PI * t) / (2 * PI) * .9f), h * t}; }); }                 // cyma reversa
    Mould& torus(float d, float h, int n = 8) { return curve(n, [=](float t) { float a = t * PI; return vec2{d * std::sin(a), h * (1 - std::cos(a)) / 2}; }); }             // half round
    Mould& drip(float w = .02f, float h = .012f) { return up(h).out(w).up(-h); }                      // groove in the underside of a projecting course (while going outward)
    Mould& back() { return in(o); }                                                                  // level top back to the wall
    float proj() const { float m = 0; for (auto& q : p) m = std::max(m, q.o); return m; }
};
// Ready profiles, h total height and d projection: "string" (fillet, cyma reversa, weathered top), "band" (square, weathered), "torus", "sill", "table" (water table: sloped), "cap" (cornice without its bed), "cornice" (full), "arch" (architrave, two fasciae and a moulding)
inline Mould profile(const char* nm, float h, float d) { std::string s = nm; Mould m;
    if (s == "string") return m.out(d * .25f).up(h * .15f).reversa(d * .55f, h * .35f).out(d * .2f).up(h * .32f).slope(-d, h * .18f);
    if (s == "torus") return m.out(d * .35f).up(h * .1f).torus(d * .65f, h * .62f).up(h * .1f).slope(-d * .35f, h * .18f);
    if (s == "sill") return m.out(d * .55f).drip(std::min(.02f, d * .25f)).out(d * .45f - std::min(.02f, d * .25f)).up(h * .78f).slope(-d, h * .22f);
    if (s == "table") return m.out(d * .2f).up(h * .1f).ovolo(d * .8f, h * .3f).up(h * .15f).slope(-d, h * .45f);
    if (s == "arch") return m.out(d * .3f).up(h * .28f).out(d * .15f).up(h * .34f).out(d * .1f).reversa(d * .35f, h * .2f).out(d * .1f).up(h * .1f).slope(-d, h * .08f);
    if (s == "cap") return m.out(d * .5f).drip().out(d * .12f - .02f).up(h * .34f).out(d * .04f).up(h * .06f).cyma(d * .34f, h * .42f).up(h * .10f).slope(-d, h * .08f);
    if (s == "cornice") return m.reversa(d * .12f, h * .10f).out(d * .02f).up(h * .04f).up(h * .15f).out(d * .04f).ovolo(d * .10f, h * .09f).out(d * .30f).drip().out(d * .08f - .02f).up(h * .20f).out(d * .03f).up(h * .035f).cyma(d * .31f, h * .27f).up(h * .06f).slope(-d, h * .055f);
    return m.out(d).up(h * .8f).slope(-d, h * .2f); }
// Sweeps a moulding along a path (outside on the right: left to right along a wall seen from outside), mitred at the corners. The ends are closed
// cornice or coping laid of stones about len metres long: soot has settled at their joints and faded towards the middle of each, undersides stay darker (soot 0 .. 1; .5 is a cornice that was never washed)
inline void stones(MeshBuilder& b, const std::vector<vec2>& P, bool closed, const std::vector<Prof>& pr, Mat m, float len = 1.3f, float soot = .4f, int seed = 1) {
    std::vector<vec2> Q; std::vector<float> f; const size_t n = P.size(), e = closed ? n : n - 1; int id = seed * 977; const Tint t = b.tint;
    for (size_t k = 0; k < e; k++) { vec2 a = P[k], c = P[(k + 1) % n]; float L = length(c - a); int c2 = L < .5f ? 1 : 2 * std::max(1, int(std::round(L / len))); for (int j = 0; j < c2; j++, id++) { float h = hashf(id, 17); Q.push_back(a + (c - a) * (float(j) / c2)); f.push_back(j & 1 ? 1 - soot * .15f * h : 1 - soot * (.20f + .80f * h * std::sqrt(h))); } }
    if (!closed) { Q.push_back(P.back()); f.push_back(1 - soot * .4f); }
    const size_t v0 = b.v.size(); b.sweep(Q, closed, pr, 0, m); size_t rows = 0; for (size_t q = 0; q + 1 < pr.size(); q++) if (std::hypot(pr[q + 1].o - pr[q].o, pr[q + 1].z - pr[q].z) >= 1e-5f) rows++;
    const size_t per = rows * 4, N = Q.size(), segs = closed ? N : N - 1; if (b.v.size() - v0 != per * segs) return;      // a degenerate piece was left out: keep the plain tint
    for (size_t i = v0; i < b.v.size(); i++) { size_t s = (i - v0) / per, c = (i - v0) % 4; float k = f[(s + (c == 1 || c == 2 ? 1 : 0)) % N]; size_t r = ((i - v0) % per) / 4, q = 0; for (size_t w = 0; q + 1 < pr.size(); q++) if (std::hypot(pr[q + 1].o - pr[q].o, pr[q + 1].z - pr[q].z) >= 1e-5f && w++ == r) break;
        float dz = pr[q + 1].z - pr[q].z, dq = pr[q + 1].o - pr[q].o, up = -dq / std::hypot(dz, dq); if (up < -.35f) k *= 1 - soot * .5f; Tint c3 = shade(t, k); b.v[i].c[0] = c3.r; b.v[i].c[1] = c3.g; b.v[i].c[2] = c3.b; }
}
inline void run(MeshBuilder& b, const std::vector<vec2>& P, bool closed, const Mould& M, float z, Mat m) {
    int n = int(P.size()); auto nrm = [&](int a, int c) { vec2 d = normalize(P[size_t(c)] - P[size_t(a)]); return vec2{d.y, -d.x}; }; std::vector<vec2> mit(static_cast<size_t>(n)); for (int k = 0; k < n; k++) { vec2 a = closed || k ? nrm((k + n - 1) % n, k) : nrm(k, k + 1), c = closed || k + 1 < n ? nrm(k, (k + 1) % n) : a, h = normalize(a + c); mit[size_t(k)] = h * (1 / std::max(.3f, dot(h, a))); }
    for (int k = 0; k < (closed ? n : n - 1); k++) { int j = (k + 1) % n; vec2 fn = nrm(k, j), t = normalize(P[size_t(j)] - P[size_t(k)]); if (length(P[size_t(j)] - P[size_t(k)]) < 1e-4f) continue; auto at = [&](int c, const Mould::P& q) { return vec3{P[size_t(c)].x + mit[size_t(c)].x * q.o, P[size_t(c)].y + mit[size_t(c)].y * q.o, z + q.z}; }; float len = z;
        for (size_t q = 0; q + 1 < M.p.size(); q++) { const auto &A = M.p[q], &B = M.p[q + 1]; float dl = length(vec2{B.o - A.o, B.z - A.z}); if (dl < 1e-5f) continue; vec3 N0{fn.x * A.n1.x, fn.y * A.n1.x, A.n1.y}, N1{fn.x * B.n0.x, fn.y * B.n0.x, B.n0.y}; vec3 a = at(k, A), c = at(j, A), d = at(j, B), e = at(k, B); auto Uu = [&](vec3 p) { vec3 w = b.xf(p), tt = b.xn({t.x, t.y, 0}); return w.x * tt.x + w.y * tt.y; };
            uint32_t i0 = b.vert(a, N0, Uu(a), b.org.z + len, m), i1 = b.vert(c, N0, Uu(c), b.org.z + len, m), i2 = b.vert(d, N1, Uu(d), b.org.z + len + dl, m), i3 = b.vert(e, N1, Uu(e), b.org.z + len + dl, m); b.i.insert(b.i.end(), {i0, i1, i2, i0, i2, i3}); len += dl; } }
    if (!closed) for (int e = 0; e < 2; e++) { size_t k = e ? size_t(n - 1) : 0; std::vector<vec3> c; for (auto& q : M.p) c.push_back({P[k].x + mit[k].x * q.o, P[k].y + mit[k].y * q.o, z + q.z}); if (M.p.back().o > 1e-4f) c.push_back({P[k].x, P[k].y, z + M.p.back().z}); if (e) std::reverse(c.begin(), c.end()); b.poly(c, m); }      // the ends look outwards
}
// Joint between two stones of a moulded course (coping, bench, ledge): a dark line that lies on the stone all along the profile, round every nose, and never stands out of it. at: place on the path, d: its direction (outside on the right), hw: half width
inline void seam(MeshBuilder& b, vec2 at, vec2 d, const std::vector<Prof>& pr, float z, float hw, Mat m, float lift = .0012f) {
    const vec2 n{d.y, -d.x}; std::vector<vec2> N; std::vector<Prof> q; for (auto& p : pr) if (q.empty() || std::hypot(p.o - q.back().o, p.z - q.back().z) > 1e-4f) q.push_back(p); for (size_t k = 0; k + 1 < q.size(); k++) { vec2 e = normalize(vec2{q[k + 1].o - q[k].o, q[k + 1].z - q[k].z}); N.push_back({e.y, -e.x}); }
    auto P = [&](size_t k, float s) { vec2 a = N[k ? k - 1 : 0], c = N[k < N.size() ? k : N.size() - 1], h = normalize(a + c); h = h * (lift / std::max(.4f, dot(h, a))); const float o = q[k].o + h.x; return vec3{at.x + n.x * o + d.x * s, at.y + n.y * o + d.y * s, z + q[k].z + h.y}; };
    const size_t v0 = b.v.size(); for (size_t k = 0; k + 1 < q.size(); k++) b.quad(P(k, -hw), P(k, hw), P(k + 1, hw), P(k + 1, -hw), m); for (size_t i = v0; i < b.v.size(); i++) b.v[i].ex[1] = 255;
}
inline std::vector<Prof> profOf(const Mould& M) { std::vector<Prof> r; for (auto& p : M.p) r.push_back({p.o, p.z}); return r; }
// A moulding along a wall from x0 to x1 on the plane y; retL, retR: it turns the corner there and runs back that far (0: it stops, closed)
inline void run(MeshBuilder& b, float x0, float x1, float y, const Mould& M, float z, Mat m, float retL = 0, float retR = 0) { std::vector<vec2> p; if (retL > 0) p.push_back({x0, y + retL}); p.push_back({x0, y}); p.push_back({x1, y}); if (retR > 0) p.push_back({x1, y + retR}); run(b, p, false, M, z, m); }
// Surround of an opening: a moulding laid on its side. It begins on the wall at the outer edge (half width hw, springing or head at zs); .up() goes forward, .in() towards the opening.
// round: a half circle of radius hw stands on the jambs; otherwise a flat head with mitred corners
inline void surround(MeshBuilder& b, float x, float hw, float z0, float zs, const Mould& M, float y, Mat m, bool round = true, int seg = 28) {
    struct N { vec2 p, d; }; std::vector<N> n; n.push_back({{x - hw, z0}, {-1, 0}}); if (round) for (int k = 0; k <= seg; k++) { float t = PI - PI * k / seg; vec2 d{std::cos(t), std::sin(t)}; n.push_back({{x + hw * d.x, zs + hw * d.y}, d}); } else { n.push_back({{x - hw, zs}, {-1, 1}}); n.push_back({{x + hw, zs}, {1, 1}}); } n.push_back({{x + hw, z0}, {1, 0}});
    float len = 0; for (size_t k = 0; k + 1 < n.size(); k++) { const N &A = n[k], &C = n[k + 1]; float dl = length(C.p - A.p); if (dl < 1e-4f) continue; vec2 t = normalize(C.p - A.p), f{-t.y, t.x}; float w = z0;
        for (size_t q = 0; q + 1 < M.p.size(); q++) { const auto &P = M.p[q], &Q = M.p[q + 1]; float pl = length(vec2{Q.o - P.o, Q.z - P.z}); if (pl < 1e-5f) continue; auto at = [&](const N& g, const Mould::P& r) { return vec3{g.p.x + g.d.x * r.o, y - r.z, g.p.y + g.d.y * r.o}; }; auto nn = [&](const N& g, vec2 r) { vec2 d = round && k ? k + 2 < n.size() ? g.d : f : f; return normalize(vec3{d.x * r.x, -r.y, d.y * r.x}); };
            uint32_t i0 = b.vert(at(A, P), nn(A, P.n1), len, w, m), i1 = b.vert(at(C, P), nn(C, P.n1), len + dl, w, m), i2 = b.vert(at(C, Q), nn(C, Q.n0), len + dl, w + pl, m), i3 = b.vert(at(A, Q), nn(A, Q.n0), len, w + pl, m); b.i.insert(b.i.end(), {i0, i2, i1, i0, i3, i2}); w += pl; } len += dl; }
}
// Stone sill under an opening: slopes to the outside from the frame (at depth rev), a drip under its nose, level seats (lugs) built into the wall at both ends
inline void sill(MeshBuilder& b, float x, float hw, float z, float h, float rev, float proj, float lug, Mat m, float y = 0) {
    float rise = .10f * (rev + proj), a = x - hw, c = x + hw, yf = y - proj, zb = z - h; b.quad({a, yf, z}, {c, yf, z}, {c, y + rev, z + rise}, {a, y + rev, z + rise}, m); b.quad({a - lug, yf, zb}, {c + lug, yf, zb}, {c + lug, yf, z}, {a - lug, yf, z}, m);
    float g = std::min(.018f, proj * .3f), y1 = yf + g, y2 = y1 + g, zg = zb + .012f; auto S = [&](float ya, float za, float yb, float zz) { b.quad({a - lug, yb, zz}, {c + lug, yb, zz}, {c + lug, ya, za}, {a - lug, ya, za}, m); }; S(yf, zb, y1, zb); S(y1, zb, y1, zg); S(y1, zg, y2, zg); S(y2, zg, y2, zb); S(y2, zb, y, zb);
    for (int e = 0; e < 2; e++) { float p = e ? c : a - lug, q = p + lug; if (lug <= 0) break; b.quad({p, yf, z}, {q, yf, z}, {q, yf, z + .012f}, {p, yf, z + .012f}, m); b.quad({p, yf, z + .012f}, {q, yf, z + .012f}, {q, y, z + .016f}, {p, y, z + .016f}, m); if (e) b.quad({p, y + rev * .5f, z}, {p, yf, z}, {p, yf, z + .012f}, {p, y + rev * .5f, z + .016f}, m); else b.quad({q, yf, z}, {q, y + rev * .5f, z}, {q, y + rev * .5f, z + .016f}, {q, yf, z + .012f}, m); }
    b.quad({a - lug, y, zb}, {a - lug, yf, zb}, {a - lug, yf, z + (lug > 0 ? .012f : 0)}, {a - lug, y, z + (lug > 0 ? .014f : 0)}, m); b.quad({c + lug, yf, zb}, {c + lug, y, zb}, {c + lug, y, z + (lug > 0 ? .014f : 0)}, {c + lug, yf, z + (lug > 0 ? .012f : 0)}, m);
}
// ---- bricks set out of the plane
inline void brickFace(MeshBuilder& b, vec3 a, vec3 c, vec3 d, vec3 e, bool header, int id, Mat m) { Sheet s = sheet(m); vec3 n = normalize(cross(d - a, e - c)); float i = float(id % 3989); uint32_t k0 = b.vert(a, n, i, 1, m), k1 = b.vert(c, n, i + 1, 1, m), k2 = b.vert(d, n, i + 1, 2, m), k3 = b.vert(e, n, i, 2, m); for (uint32_t k : {k0, k1, k2, k3}) { b.v[k].ex[1] = mm(header ? s.hd : s.st, .002f); b.v[k].ex[3] = mm(s.course, .001f); } b.i.insert(b.i.end(), {k0, k1, k2, k0, k2, k3}); }
inline void dogtooth(MeshBuilder& b, float x0, float x1, float z, Mat m, float y = 0, float h = 0) {      // a course of bricks set cornerwise, their points in the plane y - half a header
    Sheet s = sheet(m); if (h <= 0) h = s.course; float w = s.hd * 1.4142f, d = w / 2; int n = std::max(1, int(std::round((x1 - x0) / w))); w = (x1 - x0) / n; for (int k = 0; k < n; k++) { float a = x0 + k * w, c = a + w / 2, e = a + w; brickFace(b, {a, y, z}, {c, y - d, z}, {c, y - d, z + h}, {a, y, z + h}, true, k * 2 + 11, m); brickFace(b, {c, y - d, z}, {e, y, z}, {e, y, z + h}, {c, y - d, z + h}, true, k * 2 + 12, m); b.tri({a, y, z + h}, {c, y - d, z + h}, {e, y, z + h}, m); b.tri({e, y, z}, {c, y - d, z}, {a, y, z}, m); } }
inline void corbel(MeshBuilder& b, float x0, float x1, float z, const std::vector<float>& out, Mat m, float y = 0, bool capL = true, bool capR = true) {      // courses stepping out one over the other (each entry one course: its projection)
    Sheet s = sheet(m); float prev = 0; for (size_t k = 0; k <= out.size(); k++) { float o = k < out.size() ? out[k] : 0, za = z + k * s.course, zb = za + s.course; if (o > prev) b.quad({x0, y - prev, za}, {x1, y - prev, za}, {x1, y - o, za}, {x0, y - o, za}, m); else if (o < prev) b.quad({x0, y - prev, za}, {x1, y - prev, za}, {x1, y - o, za}, {x0, y - o, za}, m); if (k == out.size()) break; int n = std::max(1, int(std::round((x1 - x0) / s.hd))); size_t v0 = b.v.size(); float sh = .5f * (k & 1); vec3 nn{0, -1, 0}; uint32_t i0 = b.vert({x0, y - o, za}, nn, sh, float(k * 7), m), i1 = b.vert({x1, y - o, za}, nn, sh + n, float(k * 7), m), i2 = b.vert({x1, y - o, zb}, nn, sh + n, float(k * 7 + 1), m), i3 = b.vert({x0, y - o, zb}, nn, sh, float(k * 7 + 1), m); b.i.insert(b.i.end(), {i0, i1, i2, i0, i2, i3}); for (; v0 < b.v.size(); v0++) { b.v[v0].ex[1] = mm((x1 - x0) / n, .002f); b.v[v0].ex[3] = mm(s.course, .001f); }
        if (o > 0 && capL) b.quad({x0, y, za}, {x0, y - o, za}, {x0, y - o, zb}, {x0, y, zb}, m); if (o > 0 && capR) b.quad({x1, y - o, za}, {x1, y, za}, {x1, y, zb}, {x1, y - o, zb}, m); prev = o; } }
// ---- carving, drawn on the plane y = 0 and standing forward of it (put b.frame before it for another plane) ----------------
struct Rad { float t, y; };                                                  // share of the radius, height above the plane
inline void ell(MeshBuilder& b, float cx, float cz, float rx, float rz, const std::vector<Rad>& p, int n, Mat m) { for (size_t i = 0; i + 1 < p.size(); i++) for (int k = 0; k < n; k++) { float a = 2 * PI * k / n, c = 2 * PI * (k + 1) / n; auto P = [&](float g, Rad q) { return vec3{cx + rx * q.t * std::cos(g), -q.y, cz + rz * q.t * std::sin(g)}; }; if (p[i + 1].t < .001f) b.tri(P(a, p[i]), P(c, p[i]), P(a, p[i + 1]), m); else b.quad(P(a, p[i]), P(c, p[i]), P(c, p[i + 1]), P(a, p[i + 1]), m); } }      // disc, boss or shield by rings
inline void leaf(MeshBuilder& b, vec2 p, float ang, float len, float wd, float h, float bend, Mat m) { const int n = 5; vec3 l0{}, m0{}, r0{}; for (int i = 0; i <= n; i++) { float t = float(i) / n, a = ang + bend * t, q = wd * std::sin(PI * std::min(1.f, .22f + .78f * t)); vec2 d{std::sin(a), std::cos(a)}; if (i) p = p + d * (len / n); vec3 c{p.x, -h * (.6f + .8f * t * t), p.y}, l{p.x - d.y * q, 0, p.y + d.x * q}, r{p.x + d.y * q, 0, p.y - d.x * q}; if (i) { b.quad(l0, m0, c, l, m); b.quad(m0, r0, r, c, m); } l0 = l; m0 = c; r0 = r; } }      // from p in the direction ang (0 up, clockwise), curling by bend
inline void roll(MeshBuilder& b, float x, float z, float r, float d, int n, Mat m) { b.cyl({x, 0, z}, {x, -d, z}, r, r * .97f, n, m); ell(b, x, z, r, r, {{.97f, d}, {.97f, d + .02f}, {.74f, d + .02f}, {.70f, d - .01f}, {.46f, d - .01f}, {.42f, d + .03f}, {0, d + .045f}}, n, m); }      // the eye of a scroll
inline void cord(MeshBuilder& b, const std::vector<vec3>& p, float r0, float r1, int n, Mat m) { for (size_t k = 0; k + 1 < p.size(); k++) { float t0 = float(k) / (p.size() - 1), t1 = float(k + 1) / (p.size() - 1); auto R = [&](float t) { return r0 + (r1 - r0) * std::sin(PI * t); }; b.cyl(p[k], p[k + 1], R(t0), R(t1), n, m, false); } }      // garland or tendril: r0 at the ends, r1 in the middle
}
// every brick of one house a shade deeper: what its build has laid since v0, and its own parts
inline void deeper(World& w, size_t v0, Mat m, const char* parts, float k) {
    auto f = [&](Vtx& v) { if (v.mat == m) for (int e = 0; e < 3; e++) v.c[e] = uint8_t(v.c[e] * k + .5f); };
    for (size_t i = v0; i < w.st.v.size(); i++) f(w.st.v[i]);
    for (auto& p : w.protos) if (p.name.rfind(parts, 0) == 0) for (int l = 0; l < p.nlod; l++) for (auto& v : p.lod[l].v) f(v);
}
