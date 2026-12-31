// Uris Hall from within (Moore & Hutchins, 1964; front by Peter Gluck, 1986; entrance hall by Belmont Freeman, 2008): the half-round Watson Library with its sun of fluorescent lamps, the entrance hall of black marble and wood, the stair, the sub shop and cafe.
// After photographs (docs/interiors/uris.md). Heights in the library are measured on them: gallery 3.6 m above the main floor, its white fascia .95 m, the boxes of orange wood on it 2 m high, one on every second bay.
// Behind the windows the campus has a painted set of its own; it goes when this is loaded, and the true rooms show through the clear glass.
#include "in_food.h"
#include "in_used.h"
#include "in_east.h"
using namespace modern;
namespace {
// ---- the round (b_uris_north.cpp)
const float RAD = PI / 180, RCX = .257f, RCY = 125.796f, RW = 23.55f, HB = 3.22f * RAD, PB = 10.27f * RAD, HP = PB / 2, ZC = 54.50f; const int NB = 9;
constexpr float FL = 47.77f;                                     // floor of the library, and of the entrance hall
const float ZG = 51.35f, ZU = 50.50f, ZR = 52.42f;           // floor of the gallery, the ceiling under it, the rail
const float YE = 18.75f, YF = 20.37f, YW = 23.20f;           // from the centre: edge of the gallery, glass front of the study rooms, outer wall (middle of a bay)
// ---- the straight part
const float XW0 = -22.85f, XE1 = 23.35f, YS = 104.70f;       // west, east, south wall
const float YC = 112.60f, YG = 109.60f, XC0 = -6.95f, XC1 = 7.45f, XGW = -18.40f;      // gallery on the south side: front of its middle, of its wings; east edge of the way along the west wall
const float EX0 = -12.0f, EX1 = -2.0f, EY0 = 98.90f;         // the low hall one comes in by
// ---- surfaces
const Look ORW{WOOD, {150, 82, 48}, 54, 2}, ORWD{WOOD, {124, 66, 38}, 54, 2}, WAL{WOOD, {98, 64, 46}, 48, 1}, WALD{WOOD, {74, 46, 34}, 50, 1}, FASC = look::GREYP.tint({208, 206, 201}), CEILG = look::GREYP.tint({187, 186, 181}), WHT = look::WHITE.tint({226, 224, 217}), PILE = look::CARPET.tint({60, 59, 56}), FRM = look::PAINTW.tint({206, 207, 206}).args(50, 0), RAILS = look::PAINTW.tint({138, 141, 146}).args(55, 0), BRUSHF = look::STEEL.tint({120, 122, 126});
float hsh(int a, int b) { return hashf(a * 37 + 5, b * 101 + 3); }
struct Uris {
    Kit& k; int lib = 0, hall = 0, stairs = 0, cafe = 0, vest = 0, pass = 0; explicit Uris(Kit& q) : k(q) {}
    // a printed sheet on a wall: head, columns, figures, all too small to read; nothing on it is made up (it takes the place of modern::poster in this house)
    void poster(Kit& q, vec3 at, float yaw, float w, float h, Tint, Tint ink, const std::vector<std::string>&, bool = true) { used_in::sheetPoster(q, at, yaw, w, h, ink, int(std::fabs(at.x * 7 + at.y * 3))); q.soft(true); q.frame(at, yaw); for (float s : {-1.f, 1.f}) q.slab({s * w / 2 - .009f, -.016f, -.009f}, {s * w / 2 + .009f, 0, h + .009f}, BRUSHF, 8); for (float z : {0.f, h}) q.slab({-w / 2, -.016f, z - .009f}, {w / 2, 0, z + .009f}, BRUSHF, 8); q.frame({0, 0, 0}); q.soft(false); }
    // lines of print on a screen or a board that nobody can read from where he stands. at: left end of the first line on the face, yaw: the way it looks
    void lines(vec3 at, float yaw, float w, int n, float step, float cap, const Look& l, int seed) { k.soft(true); k.frame(at, yaw); for (int e = 0; e < n; e++) { float x = 0; const float end = w * (.45f + .5f * hsh(seed, e)); int q = 0; while (x < end) { const float word = cap * (1.6f + 4.2f * hsh(seed * 3 + e, q++)); k.slab({x, -.0012f, -e * step}, {std::min(end, x + word), 0, -e * step + cap}, l, 59); x += word + cap * .7f; } } k.frame({0, 0, 0}); k.soft(false); }
    static vec2 pol(float a, float r) { return {RCX + r * std::cos(a), RCY + r * std::sin(a)}; }
    static float ang(int b) { return PI / 2 - b * PB; }                      // bay b, counted from the north to the east
    struct At { float a, c, s; explicit At(float yaw) : a(yaw), c(std::cos(yaw)), s(std::sin(yaw)) {} vec3 operator()(float x, float y, float z) const { return {RCX + x * c - y * s, RCY + x * s + y * c, z}; } };      // x along the bay to its right (seen from the centre), y outwards
    static float half(float y) { return y * std::tan(HP); }
    void quad(vec3 a, vec3 b, vec3 c, vec3 d, const Look& l) { const Mat m = k.use(l); k.quad(a, b, c, d, m); }
#include "in_uris_library.inl"
#include "in_uris_hall.inl"
    void all() { library(); hallRoom(); vestibule(vest); stairRoom(); passage(pass); cafeRoom(); }
};
void build(Kit& k) { k.lampsByDay = 1; Uris u(k); u.all(); }
Reg reg("uris", "Uris Hall", build);
}
