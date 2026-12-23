// Kent Hall with the Starr East Asian Library (McKim, Mead & White 1910), BIN 1082159: the brick hall north of College Walk at Amsterdam Avenue.
// Levels and bay edges were measured on walk frames laid flat on the walls (tour:260 west end, 1024 and 1204 north side, 1028 east end) and checked with the lidar survey; the College Walk
// side, which trees hide in the walk, follows a c. 1916 bird's-eye photograph (Library of Congress) for its bays.
//   belt 45.50 | ledge 46.55 | plinth cap 47.50 | main floor to 54.47 | sill course 54.85 | second floor 54.97-57.68 | flat arches 58.11-59.22 | string course to 59.83 |
//   third floor in stone frames 59.85-63.08 | sill course 63.80-64.30 | attic 64.42-65.72 | flat arches 65.88-66.60 | cornice, copper gutter 67.28-67.97, ridge 71.75
// Every bay is a brick panel between piers of laid courses; the panels are edged with strips of headers standing out by turns. The stones of the flat arches next to a pier hook into its courses.
// South: 3 + 1 + 5 + 1 + 3 bays, the five behind six engaged Ionic columns. North: 3 + 1 bays either side of a free portico of four columns. Ends: 3 bays, the middle one a Venetian window.
#include "campus.h"
#include "masonry.h"
#include "hall1896.h"
namespace {
const float X0 = 55.1f, X1 = 117.7f, Y0 = -88.86f, Y1 = -72.33f, L = X1 - X0, D = Y1 - Y0, HL = L / 2, HD = D / 2, XC = (X0 + X1) / 2;      // the brick planes
const float ZP = 47.50f, ZA = 54.47f, ZB = 54.85f, ZC = 58.11f, ZS = 59.22f, ZT = 59.83f, ZF = 63.80f, ZG = 64.32f, ZH = 65.88f, ZCOR = 66.60f, ZEAVE = 67.90f;
const float RS = .30f, RN = .26f, TC = 13.98f;                           // the middle of the south and north sides stands back behind the pavilions, which end at TC
const float BAY[3] = {28.10f, 22.55f, 17.13f}, EDGE[6] = {29.94f, 26.30f, 25.00f, 20.10f, 18.92f, 15.35f}, SP = 4.36f;      // bay centres and edges from the middle; spacing of the southern columns
const float PED = .56f, ZL = KENT_PORTICO;                               // podium in front of the wall; platform before the doors of the portico
const Tint ST{240, 232, 221}, ST2{230, 222, 211}, STD{220, 211, 200}, STX{118, 111, 106}, STN{172, 160, 150}, STB{136, 124, 116}, GRB{255, 226, 206}, BK{255, 250, 236}, SA{196, 192, 182}, SU{176, 176, 170}, SAG{170, 172, 162}, DK{40, 40, 38}, CU{255, 234, 234}, BLK{26, 26, 28}, WINE{66, 26, 26}, BRASS{190, 150, 84};
const Mat LM = M_LIMESTONE, BM = M_BRICK_HALL;
enum { NOB = 8 };                                                        // boxes never show the side that is in the wall
using V2 = std::vector<vec2>;
// ---- parts ---------------------------------------------------------------------------
struct Part { MeshBuilder k[3]; int n = 3; };
// Parts are built at real size round the middle of their opening; hw and hh only tell the room shader how large the window is.
void reg3(World& w, const std::string& name, Part& p, float d0, float d1, float d2, float rad, bool shadow = true, bool collide = false, bool tinted = false) {
    Proto q; q.name = name; q.nlod = p.n; q.dist[0] = d0; q.dist[1] = d1; q.dist[2] = d2; q.radius = rad; q.shadow = shadow; q.collide = collide;
    for (int l = 0; l < p.n; l++) { for (auto& v : p.k[l].v) { v.ex[0] = 128; if (v.mat == BM) continue; v.u = v.v = 0; v.ex[1] = tinted ? 255 : 0; } q.lod[l].v = p.k[l].v; q.lod[l].i = p.k[l].i; } w.addProto(std::move(q));
}
// ---- courses of the piers: a block of three planes to each course (body, strips on both sides, a margin above and below), a deep open slot under it
const float SF = .045f, BF = .085f, SW = .19f;                           // how far strips and body stand before the brick; width of the strips
const float CO = .52f;                                                   // height of a course
void courseRun(MeshBuilder& b, const V2& P, float h, int kind, int l, bool open = true) {      // kind 0 course, 1 bottom block with a shallow band, 2 low course; open: a slot above it
    const float g = .024f, m = kind == 2 ? .045f : .060f, s = .018f, d = .068f; const Tint face = b.tint, dark = mas::shade(face, .46f); auto run = [&](Tint t, std::initializer_list<vec2> q) { mas::Mould M; vec2 a = *q.begin(); M.o = a.x; M.z = a.y; M.p[0].o = a.x; M.p[0].z = a.y; for (auto it = q.begin() + 1; it != q.end(); ++it) M.to(it->x, it->y); b.tint = t; mas::run(b, P, false, M, 0, LM); };
    const float t = open ? h - g : h; if (l == 2) { if (kind != 1) run(dark, {{-.012f, -g}, {-.012f, g}}); run(face, {{0, kind == 1 ? -.02f : g}, {0, t}}); b.tint = face; return; }
    if (kind != 1) run(dark, {{-d, -g - .004f}, {-d, g}}); if (l == 1) { if (kind == 1) run(face, {{0, -.02f}, {0, t}, {-d, t}}); else run(face, {{-d, g}, {0, g}, {0, t}, {-d, t}}); b.tint = face; return; }
    if (kind == 1) run(face, {{0, -.02f}, {0, .20f}, {-.015f, .205f}, {-.015f, .27f}, {0, .275f}, {0, t - m}, {-s, t - m + .003f}, {-s, t}, {-d, t}}); else run(face, {{-d, g}, {-s, g}, {-s, g + m}, {0, g + m}, {0, t - m}, {-s, t - m + .003f}, {-s, t}, {-d, t}}); b.tint = face;
}
V2 pierPath(float W, bool plain) { const float a = W / 2, k = .5f; if (plain || W < .8f) { const float p = W < .8f ? .06f : BF - .006f; return {{-a, k}, {-a, -p}, {a, -p}, {a, k}}; } return {{-a, k}, {-a, -SF}, {-a + SW, -SF}, {-a + SW, -BF}, {a - SW, -BF}, {a - SW, -SF}, {a, -SF}, {a, k}}; }
const float LEG = 1.32f;                                                 // legs of the corner piers
V2 cornerPath(bool plain) { const float k = .5f, a = LEG, B = BF, s = SF, c = .16f; if (plain) return {{k, a}, {-B, a}, {-B, -B}, {a, -B}, {a, k}}; return {{k, a}, {-s, a}, {-s, a - SW}, {-B, a - SW}, {-B, c}, {-s, c}, {-s, -s}, {c, -s}, {c, -B}, {a - SW, -B}, {a - SW, -s}, {a, -s}, {a, k}}; }
std::string courseProto(World& w, float W) {                             // W 0: corner
    char nm[32]; snprintf(nm, sizeof nm, W > 0 ? "kt_p%d" : "kt_pc", int(std::lround(W * 100))); std::string n = nm; if (w.protoId.count(n + "c")) return n;
    const char* sfx[3] = {"c", "b", "s"}; const float hs[3] = {CO, .74f, .38f}; for (int k = 0; k < 3; k++) { Part P; for (int l = 0; l < 3; l++) { P.k[l].tint = {255, 255, 255}; courseRun(P.k[l], W > 0 ? pierPath(W, l > 0) : cornerPath(l > 0), hs[k], k, l); } reg3(w, n + sfx[k], P, 42, 130, 1e9f, W > 0 ? W / 2 + .5f : 2.2f, true, false, true); }
    return n;
}
Tint tone(uint32_t h) { Tint t = mas::vary(ST, h, .035f); return hashf(int(h), 71) < .12f ? mas::shade(t, .94f) : t; }
void stack(World& w, const std::string& n, vec2 at, float yaw, bool up, int seed) {        // all courses of one pier between two ledges, up to the stones that hook into the flat arches
    auto put = [&](const char* s, float z, int k) { w.put(n + s, {at.x, at.y, z}, yaw, 0, 0, tone(hash2(seed + up * 77, k))); };
    if (!up) { put("b", ZP, 0); for (int k = 0; k < 12; k++) put("c", 48.24f + CO * k, k + 1); put("s", 54.48f, 20); for (int k = 0; k < 6; k++) put("c", 54.86f + CO * k, k + 21); } else { put("s", 59.79f, 0); for (int k = 0; k < 11; k++) put("c", 60.16f + CO * k, k + 1); }
}
const float ZJ2 = 57.98f, Z1 = 58.43f, Z2 = 58.86f, ZJ4 = 65.88f, Z3 = 66.27f;               // joints beside the flat arches: the last level one, then the hooked ones
void courseTops(MeshBuilder& b, const V2& P, bool up, int seed) {        // body of a pier beside the flat arches
    const float z[2][4] = {{ZJ2, Z1, Z2, ZS + .05f}, {ZJ4, Z3, ZCOR + .05f, 0}}; const vec3 o = b.org; for (int k = 0; k < (up ? 2 : 3); k++) { b.org = {o.x, o.y, o.z + z[up][k]}; b.tint = tone(hash2(seed, 40 + k + up * 7)); courseRun(b, P, z[up][k + 1] - z[up][k], 2, 0, k + 1 < (up ? 2 : 3)); } b.org = o; b.tint = {};
}
// ---- single stones ------------------------------------------------------------------
// One stone with the outline p (from the front, counter-clockwise, convex) on the plane y: each edge drawn in by gap, bevelled by bev; an edge with gap < 0 is shared with the next piece of the same stone
void stone(MeshBuilder& b, const V2& p, const std::vector<float>& gap, float y, float d, float bev, float drop = .012f, Mat m = LM) {
    const size_t n = p.size(); auto inset = [&](float e) { V2 r; std::vector<vec2> N(n); std::vector<float> c(n); for (size_t i = 0; i < n; i++) { vec2 a = p[i], q = p[(i + 1) % n], t = normalize(q - a); N[i] = {-t.y, t.x}; c[i] = dot(N[i], a) + (gap[i] < 0 ? 0 : gap[i] + e); } for (size_t i = 0; i < n; i++) { size_t j = (i + n - 1) % n; float det = N[j].x * N[i].y - N[j].y * N[i].x; r.push_back(std::fabs(det) < 1e-4f ? p[i] + N[i] * (c[i] - dot(N[i], p[i])) : vec2{(c[j] * N[i].y - c[i] * N[j].y) / det, (N[j].x * c[i] - N[i].x * c[j]) / det}); } return r; };
    V2 A = inset(0), B = inset(bev); const float yf = y - d, ya = yf + drop; std::vector<vec3> f; for (auto& q : B) f.push_back({q.x, yf, q.y}); b.poly(f, m);
    for (size_t i = 0; i < n; i++) { if (gap[i] < 0) continue; size_t j = (i + 1) % n; b.quad({A[i].x, ya, A[i].y}, {A[j].x, ya, A[j].y}, {B[j].x, yf, B[j].y}, {B[i].x, yf, B[i].y}, m); b.quad({A[i].x, y + .01f, A[i].y}, {A[j].x, y + .01f, A[j].y}, {A[j].x, ya, A[j].y}, {A[i].x, ya, A[i].y}, m); }
}
// Raised field with a low point on a block; the four corners (from below left, counter-clockwise) lie on the plane y. in: margin, st: height of the step, pt: of the point above it
void point4(MeshBuilder& b, vec2 a, vec2 c, vec2 d, vec2 e, float y, float in, float st, float pt, Mat m = LM) {
    const vec2 M = (a + c + d + e) * .25f; auto P = [&](vec2 q) { vec2 v = M - q; float k = in * 1.4142f / std::max(.05f, length(v)); return q + v * std::min(.7f, k); }; const vec2 q[4] = {P(a), P(c), P(d), P(e)}; const vec3 T{M.x, y - st - pt, M.y};
    for (int k = 0; k < 4; k++) { vec2 s = q[k], t = q[(k + 1) & 3]; b.quad({s.x, y + .002f, s.y}, {t.x, y + .002f, t.y}, {t.x, y - st, t.y}, {s.x, y - st, s.y}, m); b.tri({s.x, y - st, s.y}, {t.x, y - st, t.y}, T, m); }
}
