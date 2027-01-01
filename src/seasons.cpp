// The calendar of the trees and what the renderer needs of it. Dates are days of the year (105 is 15 April, 305 is 1 November), read off dated photographs of the campus from March to December 2026 where a species is
// in one of them, otherwise the usual dates of New York. Every tree keeps to its own calendar, a few days before or after its neighbours.
#include "render.h"
#include "seasons.h"
#include "treelamps.h"
#include "flora.h"
float twigsLie(float day);      // twigs.cpp
#include <map>
#include <cctype>
// Colours are those of a sunlit leaf in sRGB. young: just unfolded; early and full, full2: the way through autumn, every tree lies somewhere between full and full2; petal tints the picture of the flower.
struct Kind { const char* name; float bloom0, bloom1, bloom2, bloom3, leaf0, leaf1, turn0, turn1, fall0, fall1; vec3 young, early, full, full2, petal; int flower /* 0..3 of leaf27, 4 dogwood */, sprout /* 0 lobed 1 simple 2 feathered */; float share /* of the sprays that carry flowers */, patchy /* how unevenly a crown turns */, thick = 1 /* how much of a flowering spray is flowers: the rest is bare twig and air */; };
static const vec3 LIME{.56f, .61f, .28f}, FRESH{.51f, .59f, .28f}, OLIVE{.60f, .60f, .27f};
static Kind kKinds[] = {      // gbuffer.frag knows by the number of the row which kinds have thick leaves: put new ones at the end
    {"none", 0, 0, 0, 0, 0, 1, 900, 901, 900, 901, FRESH, OLIVE, OLIVE, OLIVE, {1, 1, 1}, 0, 1, 0, 1},
    {"plane", 0, 0, 0, 0, 110, 136, 250, 318, 292, 326, LIME, {.62f, .57f, .22f}, {.71f, .66f, .43f}, {.65f, .57f, .40f}, {1, 1, 1}, 0, 0, 0, .7f},      // olive and nearly closed on 25 September (beside Low: red as much as green, 80 per cent of the sky covered); tan and thin on 17 November 2026 (green to red .8, blue half), never orange
    {"late plane", 0, 0, 0, 0, 105, 134, 220, 346, 314, 366, LIME, {.62f, .60f, .27f}, {.70f, .57f, .27f}, {.60f, .46f, .28f}, {1, 1, 1}, 0, 0, 0, .9f},      // the old plane between Lewisohn, Mathematics and Earl still hangs full of green and yellow on 4 December
    {"elm", 0, 0, 0, 0, 100, 126, 275, 309, 295, 325, LIME, {.67f, .65f, .22f}, {.71f, .655f, .37f}, {.66f, .60f, .36f}, {1, 1, 1}, 0, 1, 0, .9f}, /* a dusty gold on 28 October */      // lemon, not bronze: three photographs of 3 Nov 2026
    {"zelkova", 0, 0, 0, 0, 99, 126, 280, 305, 302, 326, LIME, {.72f, .60f, .25f}, {.76f, .46f, .20f}, {.62f, .33f, .20f}, {1, 1, 1}, 0, 1, 0, .9f},
    {"locust", 0, 0, 0, 0, 115, 136, 272, 294, 284, 303 /* the one at Butler's east corner is bare on 2 November 2026, only its pods still hang */, LIME, {.70f, .64f, .22f}, {.93f, .75f, .17f}, {.88f, .67f, .18f}, {1, 1, 1}, 0, 2, 0, .7f},
    {"pin oak", 0, 0, 0, 0, 110, 134, 292, 322, 318, 344, LIME, {.63f, .52f, .24f}, {.62f, .32f, .18f}, {.66f, .40f, .22f}, {1, 1, 1}, 0, 1, 0, .8f},
    {"red oak", 0, 0, 0, 0, 112, 134, 290, 316, 314, 338, LIME, {.62f, .48f, .23f}, {.62f, .26f, .15f}, {.55f, .30f, .17f}, {1, 1, 1}, 0, 1, 0, .8f},
    {"linden", 0, 0, 0, 0, 105, 126, 279, 308, 299, 320, LIME, {.69f, .62f, .22f}, {.89f, .71f, .18f}, {.80f, .59f, .20f}, {1, 1, 1}, 0, 1, 0, .8f},
    {"red maple", 0, 0, 0, 0, 104, 126, 276, 307, 293, 328, {.66f, .52f, .27f}, {.72f, .62f, .20f}, {.88f, .25f, .15f}, {.76f, .15f, .12f}, {1, 1, 1}, 0, 0, 0, 1.45f},      // red at the top, orange, then yellow and still green at the skirts, the grass beneath strewn with leaves while the crown is full: 4 November 2026, before John Jay
    {"october maple", 0, 0, 0, 0, 106, 128, 288, 316, 332, 339 /* those before Lerner are red on 9 November, full on 23 November and bare on 10 December 2026 */, {.66f, .52f, .27f}, {.38f, .16f, .15f} /* a dark maroon on 3 November 2026 */, {.98f, .365f, .315f}, {.93f, .395f, .35f}, {1, 1, 1}, 0, 0, 0, 1},
    {"late oak", 0, 0, 0, 0, 114, 136, 308, 334, 326, 350, LIME, {.46f, .42f, .22f}, {.60f, .395f, .30f}, {.53f, .35f, .285f} /* chestnut, not orange: the great oak on 23 November 2026 */, {1, 1, 1}, 0, 1, 0, 1},
    {"late elm", 0, 0, 0, 0, 100, 124, 300, 322, 292, 330, LIME, {.41f, .41f, .26f}, {.46f, .41f, .27f}, {.43f, .37f, .26f}, {1, 1, 1}, 0, 1, 0, .9f},
    {"norway maple", 0, 0, 0, 0, 102, 122, 289, 309, 306, 326, LIME, {.66f, .62f, .23f}, {.88f, .70f, .18f}, {.84f, .58f, .18f}, {1, 1, 1}, 0, 0, 0, .9f},
    {"japanese maple", 0, 0, 0, 0, 84, 106, 296, 322, 336, 347, {.285f, .178f, .183f}, {.44f, .18f, .19f}, {.56f, .17f, .21f}, {.64f, .21f, .22f}, {1, 1, 1}, 0, 0, 0, .7f},
    {"ginkgo", 0, 0, 0, 0, 105, 125, 300, 315, 315, 326, FRESH, {.80f, .81f, .25f}, {.96f, .81f, .15f}, {.95f, .77f, .16f}, {1, 1, 1}, 0, 1, 0, .4f},
    {"pear", 88, 93, 98, 107 /* by Earl Hall white and green on 11 April 2026, all green on the 16th */, 84, 116, 302, 326, 324, 343, FRESH, {.62f, .44f, .22f}, {.72f, .17f, .14f}, {.76f, .30f, .15f}, {1, 1, 1}, 2, 1, .86f, 1, .85f},
    {"double cherry", 94, 100, 108, 115, 103, 120, 285, 309, 296, 326 /* those before Pupin still nearly full on 1 November 2026, two thirds full with a carpet beneath on the 6th */, {.51f, .44f, .26f}, {.58f, .49f, .21f}, {.60f, .33f, .16f}, {.55f, .39f, .17f}, {.59f, .64f, .65f}, 0, 1, .74f, .8f, .58f},
    {"walk cherry", 96, 102, 112, 120, 102, 124, 301, 337, 313, 332, FRESH /* a linden's first leaves; no picture proves them */, {.56f, .51f, .27f}, {.63f, .40f, .27f}, {.60f, .46f, .28f}, {.85f, .83f, .87f}, 0, 1, .52f, 1, .42f},
    {"cherry", 88, 94, 100, 109, 100, 122, 285, 316, 296, 322, {.58f, .52f, .24f}, {.62f, .54f, .21f}, {.66f, .37f, .19f}, {.62f, .50f, .19f} /* yellow, green and salmon mixed and half bare on 6 November 2026 (dated photographs); lighter and all of one tone they looked like blossom in October */, {1, .99f, 1}, 1, 1, .8f, 1, .62f},
    {"crab-apple", 98, 104, 113, 122, 102, 126, 285, 308, 301, 325, FRESH, {.74f, .62f, .24f}, {.80f, .50f, .20f}, {.66f, .36f, .20f}, {1, .84f, .93f}, 1, 1, .66f, 1, .60f},
    {"magnolia", 88, 95, 102, 111, 104, 128, 294, 314, 308, 326, FRESH, {.70f, .64f, .25f}, {.72f, .55f, .22f}, {.55f, .38f, .20f}, {1, 1, 1}, 3, 1, .75f, .9f},
    {"dogwood", 108, 116, 130, 142, 107, 130, 246, 306, 299, 321, FRESH, {.62f, .50f, .42f}, {.42f, .128f, .135f}, {.35f, .125f, .125f} /* wine red, not salmon */, {1, 1, 1}, 4, 1, .55f, 1, .75f},
    {"purple plum", 90, 95, 101, 109, 98, 118, 300, 326, 316, 336, {.58f, .28f, .24f}, {.31f, .215f, .225f}, {.31f, .205f, .215f}, {.35f, .215f, .215f}, {1, .97f, .98f}, 1, 1, .7f, .8f, .8f},      // the pair before Butler: dark purple brown in July 2021 and still on 3 November 2026
    {"copper beech", 0, 0, 0, 0, 112, 132, 300, 320, 316, 338, {.60f, .30f, .24f}, {.54f, .30f, .20f}, {.66f, .38f, .20f}, {.58f, .30f, .18f}, {1, 1, 1}, 0, 1, 0, .8f},
    {"late hornbeam", 0, 0, 0, 0, 104, 124, 298, 340, 330, 392, LIME, {.54f, .47f, .22f}, {.57f, .42f, .20f}, {.51f, .38f, .20f}, {1, 1, 1}, 0, 1, 0, .8f},      // the two columns before Low are olive and brown on 17 November
    {"hornbeam", 0, 0, 0, 0, 104, 124, 287, 310, 312, 342, LIME, {.74f, .58f, .23f}, {.80f, .50f, .18f}, {.70f, .42f, .20f}, {1, 1, 1}, 0, 1, 0, .9f},
    {"redbud", 98, 106, 116, 124, 114, 134, 288, 308, 303, 320, FRESH, {.76f, .70f, .27f}, {.86f, .72f, .24f}, {.76f, .62f, .24f}, {.86f, .45f, .75f}, 1, 1, .8f, .8f, .62f},
    {"sweetgum", 0, 0, 0, 0, 108, 130, 290, 318, 314, 336, LIME, {.76f, .60f, .22f}, {.70f, .22f, .16f}, {.84f, .52f, .18f}, {1, 1, 1}, 0, 0, 0, 1},
    {"yellow", 0, 0, 0, 0, 110, 132, 279, 307, 299, 320, LIME, {.71f, .64f, .22f}, {.88f, .79f, .19f}, {.81f, .69f, .20f}, {1, 1, 1}, 0, 1, 0, .9f},
    {"redwood", 0, 0, 0, 0, 102, 126, 298, 322, 320, 340, LIME, {.66f, .52f, .24f}, {.66f, .36f, .20f}, {.58f, .32f, .20f}, {1, 1, 1}, 0, 2, 0, .5f},
    {"hawthorn", 120, 127, 136, 144, 104, 126, 285, 308, 303, 322, FRESH, {.70f, .56f, .23f}, {.72f, .36f, .18f}, {.70f, .48f, .20f}, {1, 1, 1}, 2, 1, .5f, 1},
    // shrubs (area_shrubs.cpp); the last two are nothing but the flowers of evergreen azaleas
    {"spirea", 108, 116, 128, 138, 92, 114, 288, 314, 310, 332, FRESH, {.80f, .66f, .22f}, {.86f, .46f, .18f}, {.80f, .32f, .18f}, {1, 1, 1}, 2, 1, .55f, 1},
    {"hydrangea", 174, 186, 235, 275, 104, 128, 290, 318, 314, 338, FRESH, {.62f, .50f, .28f}, {.58f, .30f, .22f}, {.66f, .46f, .26f}, {1, 1.30f, 1.08f}, 0, 1, .35f, .9f},
    {"forsythia", 84, 90, 101, 110, 104, 126, 295, 320, 316, 336, FRESH, {.62f, .56f, .26f}, {.56f, .36f, .24f}, {.70f, .60f, .26f}, {1, .86f, .16f}, 2, 1, .9f, .8f},
    {"red osier", 128, 136, 150, 160, 106, 128, 284, 308, 310, 330, FRESH, {.62f, .42f, .24f}, {.62f, .24f, .20f}, {.56f, .28f, .24f}, {1, 1, 1}, 2, 1, .2f, 1},
    {"barberry", 108, 114, 124, 132, 92, 112, 290, 314, 318, 338, {.60f, .26f, .24f}, {.66f, .34f, .22f}, {.84f, .28f, .16f}, {.80f, .40f, .18f}, {1, .86f, .30f}, 2, 1, .15f, 1},
    {"rose", 138, 148, 290, 315, 98, 124, 296, 322, 318, 342, {.60f, .40f, .24f}, {.72f, .64f, .26f}, {.80f, .58f, .24f}, {.66f, .44f, .24f}, {1, .72f, .80f}, 1, 1, .18f, 1},
    {"white azalea", 108, 116, 126, 136, 800, 801, 900, 901, -2, -1, FRESH, OLIVE, OLIVE, OLIVE, {1.12f, 1.62f, 1.42f}, 0, 1, .92f, 1},
    {"pink azalea", 106, 114, 126, 136, 800, 801, 900, 901, -2, -1, FRESH, OLIVE, OLIVE, OLIVE, {1, .74f, .92f}, 0, 1, .80f, 1},
};
// College Walk of today: Kwanzan. The dates are those of the photographs (pink on 16 April, green to orange on 19 November, bare on 4 December); bronze leaves beside the flowers
static const bool kWalkSet = [] { if (walkCherries()) for (auto& k : kKinds) if (!strcmp(k.name, "walk cherry")) k = {"walk cherry", 96, 102, 112, 120, 102, 124, 306, 330, 311, 334, {.50f, .43f, .24f}, {.64f, .50f, .22f}, {.80f, .51f, .27f}, {.66f, .46f, .26f}, {.67f, .74f, .74f}, 0, 1, .80f, .8f, .50f}; return true; }();
constexpr int kKindCount = int(sizeof(kKinds) / sizeof(kKinds[0]));      static_assert(kKindCount * 5 <= 200, "uLeafT in season.glsl is too short");
static int kindOf(const char* n) { for (int k = 0; k < kKindCount; k++) if (!strcmp(kKinds[k].name, n)) return k; return 0; }
static const int JMAPLE = kindOf("japanese maple");      // the red ones before Avery: wine red late in December, hardly thinned, bare on 21 February
static const int LOCUST = kindOf("locust");
static bool clings(int kind) { static const std::vector<int> k{kindOf("red oak"), kindOf("late oak"), kindOf("pin oak"), kindOf("hornbeam"), kindOf("late hornbeam"), kindOf("copper beech"), kindOf("plane"), kindOf("late plane")}; return std::find(k.begin(), k.end(), kind) != k.end(); }      // oaks, beeches and hornbeams keep their withered leaves until the new ones push, planes their seed balls; maples and plums have lost the last by the end of January
int shrubKind(const char* name) { return kindOf(name); }
int leafKind(const std::string& species) {
    const size_t say = species.find('='); std::string s = say != std::string::npos ? species.substr(say + 1) : species.substr(0, species.find('|'));      // "Purple Plum|=Japanese Maple": looks like the first in winter, lives like the second
    for (auto& c : s) c = char(std::tolower(c));
    // first match wins; the trees of College Walk flower pink in the photographs of 16 April and still hold red and green leaves on 19 November
    static const char* const M[][2] = {{"walk tree", "walk cherry"}, {"late plane", "late plane"}, {"late hornbeam", "late hornbeam"}, {"october maple", "october maple"}, {"late oak", "late oak"}, {"late elm", "late elm"}, {"gnarled", "elm"}, {"zelkova", "zelkova"}, {"japanese maple", "japanese maple"}, {"norway maple", "norway maple"}, {"silver maple", "norway maple"}, {"sugar maple", "norway maple"}, {"maple", "red maple"}, {"plane", "plane"}, {"sycamore", "plane"},
        {"pagoda", "yellow"}, {"coffee", "yellow"}, {"locust", "locust"}, {"hackberry", "yellow"}, {"elm", "elm"}, {"pin oak", "pin oak"}, {"willow oak", "pin oak"}, {"oak", "red oak"}, {"linden", "linden"}, {"basswood", "linden"}, {"sweetgum", "sweetgum"}, {"tulip", "yellow"}, {"ginkgo", "ginkgo"}, {"maidenhair", "ginkgo"},
        {"copper beech", "copper beech"}, {"purple beech", "copper beech"}, {"beech", "hornbeam"}, {"hornbeam", "hornbeam"}, {"pear", "pear"}, {"plum", "purple plum"}, {"kwanzan", "double cherry"}, {"yoshino", "double cherry"}, {"cornelian", "yellow"}, {"cherry", "cherry"}, {"crab", "crab-apple"}, {"apple", "crab-apple"},
        {"magnolia", "magnolia"}, {"serviceberry", "pear"}, {"dogwood", "dogwood"}, {"redbud", "redbud"}, {"hawthorn", "hawthorn"}, {"redwood", "redwood"}, {"cypress", "redwood"}, {"larch", "redwood"}, {"pine", "none"}, {"cedar", "none"}, {"spruce", "none"}, {"fir", "none"}};
    for (int k = kindOf("spirea"); k < kKindCount; k++) if (s == kKinds[k].name) return k; for (auto& m : M) if (s.find(m[0]) != std::string::npos) return kindOf(m[1]); return kindOf("yellow");
}
Foliage foliageOn(int kind, float day, float seed) {
    if (day == kSummerDay) return kind > 0 && kind < kKindCount && kKinds[kind].leaf0 > 400 ? Foliage{0, 0, 0, 0} : Foliage{}; if (day == kWinterDay) return {0, 0, 1, 0}; if (kind <= 0 || kind >= kKindCount) return {day > 112 && day < 320 ? 1.f : 0.f, 0, 0, 0};
    const Kind& k = kKinds[kind]; const float a = std::fmod(seed * 13.7f, 1.f) * 2 - 1, b = std::fmod(seed * 29.3f + .41f, 1.f) * 2 - 1, d = day - a * 2.5f, e = day - b * (kind == 18 && walkCherries() ? b > 0 ? 4.f : 5.5f : 5), et = kind == 18 && walkCherries() && b > 0 ? day - b * 13 : e; Foliage f;      // spring within a week for all, autumn more loosely
    f.leaf = day < 200 ? smoothstep(k.leaf0, k.leaf0 + (k.leaf1 - k.leaf0) * .75f, d) : 1 - std::pow(clampf((e - k.fall0) / (k.fall1 - k.fall0), 0, 1), 1.25f); f.young = day < 200 ? 1 - smoothstep(k.leaf0 + (k.leaf1 - k.leaf0) * .30f, k.leaf1 + 4, d) : 0;
    if (day < 200 && !strcmp(k.name, "japanese maple")) f.young = std::max(f.young, .62f * (1 - smoothstep(122, 168, d)));      // the red ones come out dark red and keep it into June (16 and 27 April 2026); in July those by Mathematics are green (kid 898)
    if (day < 200 && ((kind > 0 && kind < 10) || (kind > 10 && kind < 14) || (kind == 18 && !walkCherries()))) {      // the big trees: some two thirds of the leaf by the end of its first weeks, three quarters on 10 May, closed at the end of the month; until then every third spray still has small leaves (general knowledge, no picture proves it)
        const float full = smoothstep(k.leaf1 - 6, 151, d); f.leaf *= .62f + .38f * full; f.young = std::max(f.young, .38f * (1 - full) * smoothstep(k.leaf0, k.leaf0 + 6, d)); }
    if (day < 130 && (kind == 3 || !strcmp(k.name, "late elm"))) if (const float seeds = .15f * smoothstep(84, 102, d); seeds > f.leaf) { f.leaf = seeds; f.young = 1; }      // an elm hangs with pale green winged seeds for some weeks before its leaves open: a thin haze of small sprays (general knowledge, no picture proves it)
    f.turned = day < 200 ? 0 : clampf((et - k.turn0) / (k.turn1 - k.turn0), 0, 1); f.turned *= f.turned * (3 - 2 * f.turned) * .35f + .65f; if (kind == 1 || kind == 2) f.leaf *= 1 - .12f * smoothstep(240, 266, day) * (1 - smoothstep(290, 322, day));      /* planes drop leaves singly from the end of August */ f.bloom = k.share <= 0 ? 0 : k.share * smoothstep(k.bloom0, k.bloom1, d) * (1 - smoothstep(k.bloom2, k.bloom3, d)); return f;
}
const std::vector<vec4>& leafTable() {
    static std::vector<vec4> t; if (t.empty()) for (auto& k : kKinds) { auto lin = [](vec3 c, float w) { return vec4{std::pow(c.x, 2.2f), std::pow(c.y, 2.2f), std::pow(c.z, 2.2f), w}; }; t.push_back(lin(k.young, float(k.sprout))); t.push_back(lin(k.early, float(k.flower))); t.push_back(lin(k.full, k.patchy)); t.push_back(lin(k.full2, &k == kKinds + 3 || !strcmp(k.name, "late elm") ? .50f : strstr(k.name, "plane") ? .42f : strstr(k.name, "oak") || !strcmp(k.name, "locust") ? .85f : 1.f /* share of the boughs that throw shade */)); t.push_back(lin(k.petal, k.thick)); } return t;
}
// how much of the brown leaves along kerbs and walls lies there: they gather from the middle of October and are swept up towards April
static float lain(float day) { return day > 200 ? smoothstep(284, 334, day) : 1 - smoothstep(70, 100, day); }
bool wireUp(float day) { return day > 326 || day < 62; }
bool lightsUp(float day) { return day > 328 || day < 60; }
bool Renderer::festoon() const { return dayForced < 0 ? preset == 3 : lightsUp(dayForced) && (day.on ? look.lamps > 0 : look.lamps > .0135f); }
// ---- the renderer's part ------------------------------------------------------------------------------------------------
// Trees carry their kind and state in the four spare bytes of an instance: kind, leaves, age (below 128 still growing, above turning), flowers. Within a square of 16 m those that need a part (leaves, twigs, withered leaves) stand first.
void Renderer::setDay(float day) {
    F.grid.w = festoon() ? stringLight() : 0.f;      // lumens to a metre of each row of trees from their strings while these burn (light.frag, gbuffer.frag)
    if (day == dayShown) { shades(day); return; } dayShown = day; auto& W = *world; live.assign(W.protos.size(), 1);
    for (size_t k = 0; k < W.protos.size(); k++) dayOf(k);
    shades(day); layLitter(day);
}
static std::map<size_t, std::vector<Inst>> gAsSet;      // the flowers (src/flora.cpp) as they were set, square by square
// The copies of a model as they were set, where the day works on them; else as they are
const Inst* Renderer::asWas(size_t k) const { const auto& I = world->inst[k]; const auto it = gAsSet.find(k); return it != gAsSet.end() && it->second.size() == I.size() ? it->second.data() : I.data(); }
// What the day that is shown makes of one model
void Renderer::dayOf(size_t k) {
    askAnew(k); const float day = dayShown; auto& W = *world; const bool summer = day > 125 && day < 310; {
        auto& P = W.protos[k]; const std::string& n = P.name; auto is = [&](const char* s) { return n.rfind(s, 0) == 0; }; auto ends = [&](const char* s) { return n.size() > 5 && n.compare(n.size() - 5, 5, s) == 0; };
        const bool blown = is("wind_plane") || is("wind_oak") || is("wind_oval"), twigs = is("fallen_twig"), old = !P.foliage && (is("litter_leaf") || is("leaf_drift") || is("leaf_plane")) /* last autumn's leaves in beds, woods and grass: most have rotted or been raked by summer, in December all lie there */; if (is("twig_shrub_")) live[k] = day < 85 || day > 318; else if (is("turf_leaf") || is("fu_redleaf") || is("fu_tanleaf") /* dead leaves that hung on at Furnald on 27 December */) live[k] = day > 318 || day < 85; else if (blown) live[k] = lain(day) > .01f; else if (is("hedge_fallen_")) live[k] = day > 288 && day < 345; else if (is("snowcap_")) live[k] = day > 300 || day < 105 /* in summer some hedges are taller, others not there */; else if (is("yule_")) live[k] = day > 334 || day < 7; else if (is("wire_")) live[k] = wireUp(day); else if (is("lent_")) live[k] = day > 75 && day < 303; else if (is("spring_")) live[k] = day > 93 && day < (is("spring_pansy") ? 165 : 124); else if (ends("_warm")) live[k] = warmHalf(day); else if (ends("_cold")) live[k] = !warmHalf(day); else if (is("garden_")) live[k] = day > 132 && day < 298 /* the kitchen garden before Schapiro: up from the middle of May, cleared in October (area_beds.cpp) */; else if (P.leafy) live[k] = day > 118 && day < 318;
        if (is("pale_hydr") && day != kWinterDay) for (auto& r : pg[k].r) for (uint32_t q = 0; q < r.count; q++) {      // oak-leaved hydrangeas: fresh green in the photograph of 29 April, wine-red in November, pale all winter
            auto& i = W.inst[k][r.first + q]; const float v = 222 + 33 * i.seed, g = smoothstep(98, 116, day) * (1 - smoothstep(286, 312, day)), a = smoothstep(286, 312, day) * (1 - smoothstep(322, 345, day)), o = std::max(0.f, 1 - g - a); const vec3 c = vec3{.62f, .74f, .42f} * g + vec3{.90f, .50f, .48f} * a + vec3{1, 1, 1} * o; i.c[0] = uint8_t(v * c.x); i.c[1] = uint8_t(v * c.y); i.c[2] = uint8_t(v * c.z);
        }
        if (is("flora_")) {      // src/flora.cpp keeps its own calendar; every day is worked out anew from the plant as it was set
            auto& O = gAsSet[k]; auto& I = W.inst[k]; if (O.size() != I.size()) O = I; bool any = false;
            for (auto& r : pg[k].r) { std::vector<Inst> no; uint32_t c = 0; for (uint32_t q = 0; q < r.count; q++) { Inst i = O[r.first + q]; if (floraOn(n, day, i)) I[r.first + c++] = i; else no.push_back(i); } r.on = c; any |= c > 0; for (auto& i : no) I[r.first + c++] = i; }
            live[k] = any; return; }
        if (is("shrub_")) { const bool warm = day > 112 && day < 322; for (auto& r : pg[k].r) { auto b = W.inst[k].begin() + r.first; r.on = warm ? uint32_t(std::stable_partition(b, b + r.count, [](const Inst& i) { return i.ex[3] != COLD_ONLY; }) - b) : r.count; } return; }
        if (!coldTrees().empty() && (is("tree_") || is("trefar_") || is("bole_"))) { const bool warm = day > 112 && day < 322; for (auto& r : pg[k].r) { auto b = W.inst[k].begin() + r.first; if (std::any_of(b, b + r.count, [](const Inst& i) { return coldTree(i.p); })) r.on = warm ? uint32_t(std::stable_partition(b, b + r.count, [](const Inst& i) { return !coldTree(i.p); }) - b) : r.count; } return; }
        const bool leaf = P.foliage && (is("leaf_") || is("leaffar_")), twig = (P.foliage && is("twig")) || is("shoot_"), dry = is("dry_"); if (!leaf && !twig && !dry && !twigs && !old && !(blown && live[k])) return; const float lies = twigs ? twigsLie(day) : old ? mixf(is("litter_leaf") ? .08f : .30f, 1.01f, lain(day)) : lain(day); auto& I = W.inst[k];
        parallelFor(int((pg[k].r.size() + 63) / 64), [&](int b) { for (size_t q = size_t(b) * 64; q < std::min(pg[k].r.size(), size_t(b + 1) * 64); q++) {
            auto& r = pg[k].r[q]; auto on = [&](Inst& i) { if (dry && i.ex[0] == LOCUST) return day > 250 && day < 345; /* pods, whether the leaves are gone or not */ if (day > 112 && day < 322 && (leaf || twig) && coldTree(i.p)) return false; if (blown || twigs || old) return i.seed < lies; const Foliage f = foliageOn(i.ex[0], day, i.seed); if (leaf) { i.ex[1] = uint8_t(clampf(f.leaf * 255 + .5f, 0, 255)); i.ex[2] = f.turned > 0 ? uint8_t(128 + clampf(f.turned * 127 + .5f, 0, 127)) : uint8_t(clampf((1 - f.young) * 127 + .5f, 0, 127)); if (!f.turned && !f.young) i.ex[2] = 127; i.ex[3] = uint8_t(clampf(f.bloom * 255 + .5f, 0, 255)); return i.ex[1] > 3 || i.ex[3] > 3; } return twig ? f.leaf < .985f : f.leaf < .10f && !summer && (day > 335 || day < (clings(i.ex[0]) ? 85 : i.ex[0] == JMAPLE ? 15 : 25)); };
            auto a = I.begin() + r.first; r.on = uint32_t(std::stable_partition(a, a + r.count, on) - a); } });
    }
}
// ---- what lies on the ground ----------------------------------------------------------------------------------------------
// How much a tree has dropped in the last weeks and what has become of it: rain, wind and the gardeners take away a tenth every day. Shares of its whole foliage, or of its flowers.
static float dropped(int kind, float day, float seed, bool petals, float& age) { float s = 0, o = 0; for (int j = 0; j < 30; j++) { const Foliage a = foliageOn(kind, day - j - 1, seed), b = foliageOn(kind, day - j, seed); const float q = std::max(0.f, petals ? a.bloom - b.bloom : day > 200 ? a.leaf - b.leaf : 0.f) * std::exp(-float(j) / (petals ? 3.5f : 7.f)); s += q; o += q * j; } if (!petals && day > 200) { const float q = .07f * smoothstep(266, 292, day) * foliageOn(kind, day, seed).leaf; s += q; o += 3 * q; } /* the first yellow leaves fall from trees that are still green (oct23 1898, 2222) */ age = s > 0 ? o / s : 0; return s; }
static uint8_t bitTo(float c, int bit) { return uint8_t((int(clampf(c, 0, 1) * 255 + .5f) & 254) | bit); }
void Renderer::layLitter(float day) {
    auto& W = *world; const float x0 = -190, y0 = -330, s = .5f; const int NX = 1104 /* as far as Morningside Drive and its wall: its trees stood in full autumn over a road without a leaf */, NY = 1320; std::vector<float> D; std::vector<uint8_t> px; Rng g(4711); size_t many = 0;
    if (day != kSummerDay && day != kWinterDay) for (auto& t : W.trees) {
        if (t.p.x < x0 - 12 || t.p.x > x0 + NX * s + 12 || t.p.y < y0 - 12 || t.p.y > y0 + NY * s + 12) continue; const int kind = leafKind(t.species); if (!kind) continue; float R, seed; treeCrown(t, R, seed);
        for (int petals = 0; petals < 2; petals++) {
            float age; const float m = dropped(kind, day, seed, petals, age); if (m < .01f) continue; if (D.empty()) { D.assign(size_t(NX) * NY, 0); px.assign(size_t(NX) * NY * 4, 0); } const Kind& K = kKinds[kind]; many++;
            const float cx = t.p.x + R * .28f, cy = t.p.y - R * .16f, far = R * (petals ? 2.3f : 3.4f), thick = m * (petals ? 2.4f : 3.8f); const int i0 = std::max(0, int((cx - far - x0) / s)), i1 = std::min(NX - 1, int((cx + far - x0) / s)), j0 = std::max(0, int((cy - far - y0) / s)), j1 = std::min(NY - 1, int((cy + far - y0) / s));      // the west wind carries them a little way, single ones two or three crowns far (deck before Pupin, 6 November 2026)
            const vec3 pet = petals ? K.flower == 0 ? vec3{.93f, .72f, .80f} : K.flower == 1 ? vec3{.96f, .86f, .89f} * vec3{1, K.petal.y, 1} : vec3{.95f, .94f, .92f} : vec3{}; const int form = petals ? 3 : K.sprout == 0 ? 1 : K.sprout == 2 ? 2 : 0;
            for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) {
                const float dx = x0 + (i + .5f) * s - cx, dy = y0 + (j + .5f) * s - cy, r = std::sqrt(dx * dx + dy * dy) / R, w = thick * (r < .75f ? 1.f : std::max(std::exp(-(r - .75f) * (r - .75f) * 3.2f), petals ? 0.f : .20f * std::exp(-(r - .75f) * 1.1f))); if (r > (petals ? 2.3f : 3.4f) || w < .003f) continue; const size_t q = size_t(j) * NX + i; D[q] += w;
                if (g.f() * D[q] > w) continue; const float u = g.f(), v = g.f(); vec3 c = petals ? pet * g.range(.94f, 1.03f) : v < .22f ? K.early : mix(K.full, K.full2, u); if (!petals) c = mix(c, vec3{.52f, .38f, .24f}, clampf((age - 1 + 6 * (g.f() - .5f)) / 8, 0, .9f)) * vec3{1, .90f, 1.06f} /* off the twig the green goes first: 3 November 2026, green to red .8 */; px[q * 4] = bitTo(c.x, form & 1); px[q * 4 + 1] = bitTo(c.y, form >> 1); px[q * 4 + 2] = bitTo(c.z, 0);
            }
        }
    }
    litterR = D.empty() ? vec4{0, 0, 0, 0} : vec4{x0, y0, 1 / (NX * s), 1 / (NY * s)}; if (!texLitter) { glGenTextures(1, &texLitter); D.empty() ? px.assign(4, 0) : px.resize(px.size()); }
    if (!px.empty()) {
        for (size_t q = 0; q < D.size(); q++) px[q * 4 + 3] = uint8_t(255 * (1 - std::exp(-D[q])) + .5f); glBindTexture(GL_TEXTURE_2D, texLitter); const bool any = !D.empty(); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, any ? NX : 1, any ? NY : 1, 0, GL_RGBA, GL_UNSIGNED_BYTE, px.data());
        for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, p, GL_LINEAR); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, p, GL_CLAMP_TO_EDGE);
    }
    // curled leaves to be seen from the side: handfuls of them on the ground near the eye, as thick as the map says
    int id[3]; for (int k = 0; k < 3; k++) { id[k] = W.proto("fall_leaves" + std::to_string(k)); if (id[k] < 0) return; W.inst[size_t(id[k])].clear(); pg[size_t(id[k])].r.clear(); }
    if (!D.empty()) for (const std::string& name : World::leafy()) {
        const bool soft = name == "lawn" || name == "ivy" || name == "mulch" || name == "leafbed" || name == "litter" || name == "blackmulch"; if (!soft && name != "brick" && name != "hex" && name != "courtbrick" && name != "plazabrick" && name != "paver" && name != "hallbrick") continue; double carry = 0;
        for (auto& t : W.laid(name)) {
            carry += length(cross(t.b - t.a, t.c - t.a)) * .5f * (name == "lawn" ? 5.f : soft ? 3.f : .45f);
            for (; carry >= 1; carry--) {
                float u = g.f(), v = g.f(); if (u + v > 1) { u = 1 - u; v = 1 - v; } const vec3 p = t.a + (t.b - t.a) * u + (t.c - t.a) * v; const int i = int((p.x - x0) / s), j = int((p.y - y0) / s); if (i < 0 || j < 0 || i >= NX || j >= NY) continue; const size_t q = size_t(j) * NX + i; const float keep = g.f(); if (px[q * 4 + 3] < 255 * .8f * keep + 2) continue;
                if ((px[q * 4] & 1) && (px[q * 4 + 1] & 1)) continue;      // petals lie flat
                const int k = px[q * 4] & 1 ? 0 : px[q * 4 + 1] & 1 ? 2 : 1; Inst n{}; n.p = p + vec3{0, 0, name == "lawn" ? .026f : name == "ivy" ? .07f : .003f}; n.yaw = g.f() * 6.283f; n.scale = g.range(.8f, 1.25f); n.seed = g.f(); const float b = g.range(.62f, .95f), dry = g.f() < .3f ? .8f : 1; n.c[0] = uint8_t(px[q * 4] * b); n.c[1] = uint8_t(px[q * 4 + 1] * b * dry); n.c[2] = uint8_t(px[q * 4 + 2] * b * dry); n.c[3] = 255; W.inst[size_t(id[k])].push_back(n);
            }
        }
    }
    size_t all = 0; for (int k = 0; k < 3; k++) { group(size_t(id[k])); all += W.inst[size_t(id[k])].size(); } if (many) fprintf(stderr, "day %.0f: %zu trees are shedding, %zu handfuls of leaves\n", day, many, all);
}
