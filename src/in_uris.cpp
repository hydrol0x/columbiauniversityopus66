// Uris Hall from within (Moore & Hutchins, 1964; front by Peter Gluck, 1986; entrance hall by Belmont Freeman, 2008): the half-round Watson Library with its sun of fluorescent lamps, the entrance hall of black marble and wood, the stair, the sub shop and cafe.
// After photographs (docs/interiors/uris.md). Heights in the library are measured on them: gallery 3.6 m above the main floor, its white fascia .95 m, the boxes of orange wood on it 2 m high, one on every second bay.
// Behind the windows the campus has a painted set of its own; it goes when this is loaded, and the true rooms show through the clear glass.
#include "in_modern.h"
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
const Look ORW{WOOD, {172, 110, 72}, 42, 1}, ORWD{WOOD, {150, 84, 46}, 45, 1}, WAL{WOOD, {98, 64, 46}, 48, 1}, WALD{WOOD, {74, 46, 34}, 50, 1}, FASC = look::GREYP.tint({222, 221, 216}), CEILG = look::GREYP.tint({204, 203, 202}), WHT = look::WHITE.tint({226, 224, 217}), PILE = look::CARPET.tint({92, 92, 96}), FRM = look::PAINTW.tint({206, 207, 206}).args(50, 0), RAILS = look::PAINTW.tint({138, 141, 146}).args(55, 0);
float hsh(int a, int b) { return hashf(a * 37 + 5, b * 101 + 3); }
struct Uris {
    Kit& k; int lib = 0, hall = 0, stairs = 0, cafe = 0, vest = 0, pass = 0; explicit Uris(Kit& q) : k(q) {}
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
