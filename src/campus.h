// Shared vocabulary for the campus buildings, and the registry that lets each building live in its own file.
//
// To take a building over: make src/b_<name>.cpp, include this header, write `static void build(World& w)` that models
// the building (mark it with hero(w, BIN)->hero = true) and end with
//     static Own reg({BIN, ...}, build);
// The default model in campus.cpp or city.cpp then skips those BINs. For things that are not a building (walls, furniture,
// planting of an area) use `static Own reg({}, build);`. Nothing else has to be edited.
#pragma once
#include "world.h"
struct Own { Own(std::initializer_list<int> bins, void (*fn)(World&), int order = 0, const char* file = __builtin_FILE()); };      // order: 0 with the buildings, 1 after the street furniture (props already placed), 2 after the trees (their prototypes and the evergreens exist)
static const float KENT_PORTICO = 46.86f;      // platform at the east end of Kent's north portico, head of the access ramp of area_chapelcourt_grounds.cpp (lidar 46.86); the floor before the doors lies at 46.75 (FL in b_kent.cpp)
void vase(World& w, float x, float y, float z, float r, float h);      // bare shrub of many forked stems for a tub, with a few dead leaves left on it (area_beds.cpp)
void almaPedestal(World& w);      // granite, breccia and veins under Alma Mater (area_statues.cpp)
void tubPlant(World& w, float x, float y, float z, float half, float h, float seed);      // hanging ivy and a bare shrub for a square tub (area_chapelcourt_grounds.cpp)
bool owned(int bin);                 // some file has registered this BIN
#if defined(__GNUC__) || defined(__clang__)
#pragma GCC diagnostic ignored "-Wunused-function"
#pragma GCC diagnostic ignored "-Wunused-variable"
#endif
static const Tint LS{243, 234, 217}, LSD{226, 214, 194}, GR{238, 234, 228}, W0{255, 255, 255}, SASHG{70, 78, 70}, SASHW{205, 202, 190}, SASHD{34, 38, 36}, BR{238, 226, 226};
static Row R(Mat m, Tint t, const char* win = nullptr, float ww = 0, float wh = 0, float sill = 0, const char* trim = nullptr, bool arch = false, float rev = .30f) { Row r{}; r.h = 1; r.wall = m; r.wt = t; r.win = win; r.ww = ww; r.wh = wh; r.sill = sill; r.trim = trim; r.tt = LS; r.arch = arch; r.reveal = rev; return r; }
static Row RU(Mat m, Tint t, int rust, const char* win = nullptr, float ww = 0, float wh = 0, float sill = 0, const char* trim = nullptr) { Row r = R(m, t, win, ww, wh, sill, trim); r.rust = rust; return r; }
static std::vector<float> bays(float len, int n, float margin) { std::vector<float> c; float u = len - 2 * margin; for (int k = 0; k < n; k++) c.push_back(margin + u * (k + .5f) / n); return c; }
static int sideOf(const Face& f) { float a = std::remainder(f.yaw, 2 * PI); return std::fabs(a) < .5f ? 0 : std::fabs(a - PI / 2) < .5f ? 1 : std::fabs(a + PI / 2) < .5f ? 3 : 2; }   // 0 S, 1 E, 2 N, 3 W
static Building* hero(World& w, int bin) { Building* b = w.byBin(bin); if (!b) fprintf(stderr, "campus: missing BIN %d\n", bin); return b; }
static void boxW(World& w, vec3 a, vec3 b, Mat m, Tint t = {}, int skip = 0) { w.st.frame({0, 0, 0}); w.st.tint = t; w.st.box(a, b, m, skip); w.st.tint = {}; }
static vec3 fp(const Face& f, float x, float y, float z) { float c = std::cos(f.yaw), s = std::sin(f.yaw); return {f.o.x + x * c - y * s, f.o.y + x * s + y * c, z}; }
static void light(World& w, vec3 p, vec3 c, float lm, float r) { w.lights.push_back({p, r, c, lm}); }
static const vec3 WARM{1.f, .72f, .42f};
static void lanternSconce(World& w, const Face& f, float x, float z, float s = 1) {   // iron bracket lantern
    MeshBuilder& b = w.st; b.frame({f.o.x, f.o.y, 0}, f.yaw); b.box({x - .05f * s, -.10f, z - .35f * s}, {x + .05f * s, .02f, z + .25f * s}, M_IRON); b.cyl({x, -.05f, z - .25f * s}, {x, -.42f * s, z - .1f * s}, .025f, .025f, 6, M_IRON); vec3 c{x, -.42f * s, z}; b.lathe({{.05f * s, -.12f * s}, {.12f * s, -.05f * s}, {.13f * s, 0}}, 8, c, M_IRON); b.lathe({{.12f * s, 0}, {.17f * s, .48f * s}}, 8, c, M_LAMPGLOW); for (int k = 0; k < 8; k++) { float a = k * PI / 4; b.cyl(c + vec3{.125f * s * std::cos(a), .125f * s * std::sin(a), 0}, c + vec3{.178f * s * std::cos(a), .178f * s * std::sin(a), .5f * s}, .010f, .010f, 4, M_IRON, false); } b.lathe({{.20f * s, .48f * s}, {.20f * s, .52f * s}, {.12f * s, .62f * s}, {.05f * s, .72f * s}, {.02f * s, .88f * s}, {0, .92f * s}}, 8, c, M_IRON); b.frame({0, 0, 0}); light(w, fp(f, x, -.55f * s, z + .3f), WARM, 900, 9);
}
static void chimney(World& w, float x, float y, float z0, float z1, float sx, float sy) { boxW(w, {x - sx, y - sy, z0}, {x + sx, y + sy, z1 - .4f}, M_BRICK_HALL, W0, 16); boxW(w, {x - sx - .1f, y - sy - .1f, z1 - .4f}, {x + sx + .1f, y + sy + .1f, z1 - .15f}, M_LIMESTONE, LS); boxW(w, {x - sx + .05f, y - sy + .05f, z1 - .15f}, {x + sx - .05f, y + sy - .05f, z1}, M_BRICK_HALL, W0, 16); }
// ---- the McKim, Mead & White halls -------------------------------------------------------
struct Hall { int bin; float x0, y0, x1, y1, z0, eave; int nLong, nEnd; int kind; Portico po; int poSide = -1; const char* name = nullptr; int endArch = 0; bool pil = false; int doorSide = -1; };
static void entryDoor(Row& q, const char* d, float ww, float wh, float sill, const char* trim) { q.win = d; q.ww = ww; q.wh = wh; q.sill = sill; q.arch = false; q.trim = trim; q.trim2 = nullptr; q.reveal = .55f; }
static void copperTop(World& w, const Building& b, float zMin, float h, float pr, bool crest, float minLen = 6) { for (auto& rp : roofPaths(wallFaces(b), minLen)) if (rp.second > zMin) cornice(w, rp.first, rp.second, h, pr, M_LIMESTONE, LS, CO_DENTIL | CO_MOD | CO_COPPER | (crest ? CO_CREST : 0)); }
static void stoneBand(World& w, const Building& b, float z, float h, float pr, float zMin, Tint t = LS) { for (auto& rp : roofPaths(wallFaces(b), 3)) if (rp.second > std::max(zMin, z + 1)) band(w, rp.first, z, h, pr, M_LIMESTONE, t); }
static std::vector<Row> floors(float z0, float z1, float first, int n, const Row& base, const Row& typ, const Row& top) {   // n equal storeys between `first` and the parapet; sills are relative to each floor
    std::vector<Row> r; if (z0 > first - .5f) { float fh = (z1 - first) / n; n = std::max(1, int((z1 - z0) / fh + .5f)); first = z0; } Row q = base; q.h = first - z0; if (q.h > .05f) r.push_back(q); float fh = (z1 - first) / n; for (int k = 0; k < n; k++) { q = k == n - 1 ? top : typ; q.h = fh; r.push_back(q); } return r;
}
