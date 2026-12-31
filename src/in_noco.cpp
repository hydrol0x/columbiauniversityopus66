// Northwest Corner Building from within (Rafael Moneo, 2010): street hall and marble stair on 120th Street, the cafe in its glass box, escalators up to the campus lobby, the Science and Engineering Library under its ceiling of slats,
// the reading rooms in the truss above it, lecture hall 501.
// Plans and sections of the architects (archdaily.com 581067) laid over the surveyed box; heights are read from the sections between the known levels of street and campus; the look after Michael Moran's photographs and Bwog's of 2017 (docs/interiors/northwest_corner.md).
#include "in_food.h"
#include "in_modern.h"
#include "in_east.h"
using namespace modern;
namespace {
constexpr float XW = -117.90f, XE = -98.00f, YN = 199.51f, YS = 139.63f, RAD = PI / 180;      // the box (src/b_noco.cpp)
constexpr float Z1 = 36.27f, Z2 = 39.90f, Z4 = 47.05f, Z5 = 50.35f, Z6 = 53.75f;             // floors: street, cafe, campus and library, lecture hall and stair, upper library
constexpr float C1 = 39.28f, C2 = 47.22f, C4 = 52.88f, C6 = 58.70f;                          // ceilings: street hall, cafe, campus level, upper level
// ---- cafe and hall
constexpr float IW = -116.35f, IE = -98.55f, GN = 199.02f, GW = -117.40f;                    // inner faces of the marble west and east, of the glass north and west
constexpr float YM = 184.95f, YB = 186.40f, XV = -104.80f;                                  // south wall of the cafe; edge of the campus floor over it; west side of the tall space with the escalators
constexpr float SX0 = -106.30f, SX1 = -103.10f, SY0 = 187.90f, SY1 = 195.60f;                // marble stair from the street
constexpr float EY0 = 181.0f, EY1 = 195.3f, EXA = -101.75f, EXB = -99.95f, EW = 1.02f;         // escalators: their upper and lower end, middle of each, breadth of a step
constexpr float LY = 160.0f, LN = 179.2f;                                                   // campus lobby: glass wall of the library, north end before the escalators
// ---- library
constexpr float QS = 147.0f, QN = 166.9f, QW = -117.34f, QE = -98.28f, QX = -104.95f;       // south wall, glass front of the staff, windows west and east, west side of the lobby
constexpr float UN = 173.50f, US = 147.35f, UM = 56.45f;                                       // upper library: north and south wall, floor of its mezzanine
constexpr float HX0 = -116.35f, HX1 = -105.10f, HY0 = 185.05f, HY1 = 198.95f;                // lecture hall
// ---- surfaces
const Look MARB{fin(F_MARBLE), {190, 195, 185}, 9, 12}, MARF{fin(F_MARBLE), {198, 202, 200}, 9, 9}, WHT = look::WHITE.tint({232, 231, 226}), CEI = look::CEILING.tint({234, 234, 230}), OAKF = look::STRIPS.tint({186, 122, 66}).args(0, 70), SLAT{WOOD, {176, 116, 72}, 42, 1}, SLATD{WOOD, {150, 92, 56}, 40, 1}, TOPW{WOOD, {206, 152, 98}, 46, 1}, CSL{WOOD, {172, 108, 76}, 34, 1}, STW = look::PAINTW.tint({214, 216, 214}).args(40, 0), ALU = look::PAINTW.tint({196, 200, 202}).args(55, 0), DKS = look::PAINTW.tint({66, 66, 68}).args(50, 0), STL = look::STEEL.tint({164, 166, 170}), POL = look::TERRAZZO.tint({150, 150, 147}).args(0, 0), MESH{fin(F_CLEAR), {178, 179, 182}, 95, 0}, PLATE = look::STEEL.tint({112, 111, 110}).args(0, 0), MARE{fin(F_MARBLE), {148, 172, 164}, 9, 15}, FELT = look::CARPET.tint({58, 62, 72});
float hsh(int a, int b) { return hashf(a * 37 + 11, b * 101 + 7); }
Tint chairT(int e) { static const Tint T[] = {{44, 46, 48}, {44, 46, 48}, {78, 96, 62}, {50, 82, 110}, {44, 46, 48}, {62, 74, 84}}; return T[size_t(e) % 6]; }
typedef std::vector<vec2> Path;
struct Noco {
    Kit& k; int street = 0, lobby = 0, lib = 0, upper = 0, back = 0, gall = 0, lect = 0; explicit Noco(Kit& q) : k(q) {}
    void quad(vec3 a, vec3 b, vec3 c, vec3 d, const Look& l) { const Mat m = k.use(l); k.quad(a, b, c, d, m); }
    void box(vec3 a, vec3 b, const Look& l, int skip = 0) { k.slab(a, b, l, skip); }
#include "in_noco_parts.inl"
#include "in_noco_hall.inl"
#include "in_noco_library.inl"
#include "in_noco_upper.inl"
    void all() { rooms(); streetHall(); cafe(); escalators(); campusLobby(); gallery(); library(); backStair(); upperLibrary(); lecture(); }
};
void build(Kit& k) { k.lampsByDay = 1; Noco n(k); n.all(); }
Reg reg("noco", "Northwest Corner Building", build);
}
