// The Marcellus Hartley Dodge Physical Fitness Center from within (Eggers Partnership, 1974, round the gymnasium of 1900): entrance hall, stair tower, hall of level 2, Levien Gymnasium between its two banks of seats,
// the pool with its stand and boards, the University or Blue Gym with the fitness ring behind glass and the running track over it.
// Plan of levels 2 and 3: the drawings of the Northwest Corner Building's architects (archdaily.com 581067, "existing gym") laid over the survey, 9.33 px a metre; heights from their section and the campus (docs/interiors/dodge_gym.md, section 0).
// The look after photographs of games, diving and table tennis (flickr, 2008 to 2018). Under the plaza, so no windows. The entrance hall takes the place of the one modelled for the campus in src/area_dodgegym.cpp.
#include "in_modern.h"
#include "in_east.h"
#include "in_games.h"
#include "lettering.h"
using namespace modern;
using halls_in::pingPong;
namespace {
constexpr float RAD = PI / 180;
constexpr float L4 = 43.20f, L3 = 39.72f, L2 = 36.25f, L1 = 31.95f;                              // floors: entrance and track, fitness ring, both gymnasiums, deck of the pool
// ---- entrance (as src/area_dodgegym.cpp has it, from film)
constexpr float YD = 119.55f, OX0 = -52.95f, OX1 = -49.20f, XA = -53.36f, XB = -48.62f, YI = 121.50f, YW = 126.2f, YE = 134.0f, ZC = 45.86f, ZV = 46.10f, CA = -52.35f, CB = -49.65f;
// ---- halls and stair tower
constexpr float SX0 = -66.70f, SX1 = -62.20f, SYS = 124.75f, SYN = 133.05f, HY0 = 136.20f, HY1 = 139.20f, C4 = 45.80f, C2 = 39.25f;
// ---- Levien Gymnasium
constexpr float VW = -117.40f, VE = -59.20f, VS = 141.60f, VN = 177.70f, VC = 43.30f, CX = -87.90f, CY = 159.65f;     // walls, ceiling, middle of the main court
constexpr int ROWS = 17, NAVYR = 6; constexpr float RUN = .84f, RISE = .285f, FOOT = .14f, FRONT = 12.0f;            // rows of a bank, those with backs, their measures; from the middle of the court to the first row
constexpr float SEC = 6.2f, AIS = 1.1f, BY0 = CY - (4 * SEC + 3 * AIS) / 2;                                       // sections and aisles
// ---- pool
constexpr float PW = -56.70f, PE = -23.40f, PS = 145.90f, PN = 175.10f, PC = 38.50f, PR = 39.52f, BX0 = -45.34f, BX1 = -26.0f, BYS = 150.0f, BYN = 173.90f, WZ = 31.72f;      // walls, ceiling and its raised middle, basin, water
constexpr int PROWS = 10; constexpr float PRUN = .78f, PRISE = .37f, PX = -55.60f;
// ---- Blue Gym: half a ring and two straight sides
constexpr float GX = .26f, GY = 125.80f, RG = 18.60f, RC = 19.70f, RT = 22.20f, RO = 25.90f, GS = 109.0f, GB = 103.5f, GC = 46.92f; constexpr float PADT = 38.50f, STR = 38.95f, SILL3 = 40.82f, HEAD3 = 42.85f, SILL4 = 44.35f; constexpr int NS = 8, NA = 30, NR = NA + 2 * NS;
// ---- surfaces
const Look RIB{fin(F_RIBBED), {136, 134, 116}}, RIBC{fin(F_RIBBED), {202, 194, 172}, 44, 255}, CEI = look::CEILING.tint({150, 146, 134}), WHT = look::WHITE.tint({234, 234, 230}), MAPLEF = look::STRIPS.tint({212, 174, 104}).args(3, 57), QT = look::QUARRY.tint({118, 84, 70}), BRD = look::OAK.tint({176, 132, 92}).args(45, 1), BRDD = look::OAK.tint({126, 90, 62}).args(45, 1), NAVY = look::PLASTIC.tint({12, 27, 66}), PALE = look::PLASTIC.tint({78, 134, 196}), PADN = look::LEATHER.tint({30, 42, 112}), PADB = look::LEATHER.tint({26, 66, 178}), GRY = look::PAINTW.tint({196, 200, 204}).args(40, 0), DK = look::PAINTW.tint({34, 34, 36}).args(40, 0), STL = look::STEEL.tint({176, 178, 182}), BLUEP = look::PAINTW.tint({92, 142, 190}).args(50, 0), CONC{fin(F_CONCRETE), {190, 186, 176}}, WCON{fin(F_PLASTER), {226, 227, 226}, 60}, RUBG{fin(F_RUBBER), {74, 82, 94}, 14}, MONL{fin(F_LINO), {86, 116, 166}}, MOND{fin(F_LINO), {50, 72, 112}}, TROW = look::LINO.tint({196, 190, 176}).args(30, 0), PTILE{fin(F_TILE), {212, 208, 194}, 5, 0}, WLINE = look::PAINTW.tint({238, 238, 234}).args(60, 0), NLINE = look::PAINTW.tint({32, 40, 92}).args(70, 0), PLINE = look::PAINTW.tint({140, 184, 218}).args(70, 0);
float hsh(int a, int b) { return hashf(a * 37 + 23, b * 101 + 5); }
typedef std::vector<vec2> Path;
struct Dodge {
    Kit& k; int lobby = 0, hall4 = 0, stairs = 0, hall2 = 0, levien = 0, corr = 0, pool = 0, way = 0, gym = 0; explicit Dodge(Kit& q) : k(q) {}
    void quad(vec3 a, vec3 b, vec3 c, vec3 d, const Look& l) { const Mat m = k.use(l); k.quad(a, b, c, d, m); }
    void box(vec3 a, vec3 b, const Look& l, int skip = 0) { k.slab(a, b, l, skip); }
#include "in_dodgegym_parts.inl"
#include "in_dodgegym_halls.inl"
#include "in_dodgegym_levien.inl"
#include "in_dodgegym_pool.inl"
#include "in_dodgegym_blue.inl"
    void all() { rooms(); entranceHall(); hallFour(); stairTower(); hallTwo(); levienGym(); poolCorridor(); poolHall(); wayToGym(); blueGym(); }
};
void build(Kit& k) {
    k.plan.key = -.35f; /* stops: darker than the meter would have it */ k.lampsByDay = 1; Dodge d(k); d.all(); }
Reg reg("dodgegym", "Dodge Fitness Center", build);
}
