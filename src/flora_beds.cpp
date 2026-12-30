// Which bed holds what in the warm half of the year. Order and places of the two mixed borders south of the walls of Low Plaza after the walk of early autumn (seconds 78 to 92 in the west, 478 to 494 in the east).
#include "kept.h"
#include "flora.h"
#include "campus.h"
namespace {
struct Spot { const char* sp; float x, y, h, r; };      // h, r: 0 as usual
void set(World& w, std::initializer_list<Spot> L, float dx = 0, float dy = 0) { for (auto& q : L) flora(w, q.sp, q.x + dx, q.y + dy, q.h, q.r); }
// The two borders below Low Plaza lie against its walls, whose face stands at y -121.25. What grows there stands before the wall and only looks over the coping (kid 88 s): so far off that no leaf comes through, and no wider than the bed
float before(float y, float& r) { r = std::min(r, 1.30f); return std::min(y, -121.35f - r); }
void atWall(World& w, std::initializer_list<Spot> L) { for (auto q : L) { if (q.r > 0) q.y = before(q.y, q.r); flora(w, q.sp, q.x, q.y, q.h, q.r); } }
// a drift: plants of one kind set out in staggered rows over a rectangle, a little out of line
void drift(World& w, const char* sp, float x0, float y0, float x1, float y1, float gap, float h = 0, float share = 1) {
    const int nx = std::max(1, int(std::fabs(x1 - x0) / gap + .5f)), ny = std::max(1, int(std::fabs(y1 - y0) / (gap * .87f) + .5f));
    for (int j = 0; j < ny; j++) for (int i = 0; i < nx; i++) { const float u = hashf(int(x0 * 31) + i * 7 + j * 131, int(y0 * 31) + i * 3), v = std::fmod(u * 71, 1.f), q = std::fmod(u * 37, 1.f); if (q > share) continue; flora(w, sp, mixf(x0, x1, (i + .5f + (j & 1 ? .25f : -.25f) + (u - .5f) * .4f) / nx), mixf(y0, y1, (j + .5f + (v - .5f) * .4f) / ny), h > 0 ? h * mixf(.86f, 1.12f, q) : 0); }
}
// shrubs that make way for the summer planting: evergreens are drawn in the cold half only, the summer leaves of the others go altogether
void clear(World& w, float x0, float y0, float x1, float y1, std::initializer_list<const char*> keep = {}, bool forGood = false) {
    if (getenv("SHRUBAT")) for (size_t k = 0; k < w.protos.size(); k++) { int c = 0; for (auto& i : w.inst[k]) c += i.p.x > x0 && i.p.x < x1 && i.p.y > y0 && i.p.y < y1; if (c) fprintf(stderr, "cleared: %s %d\n", w.protos[k].name.c_str(), c); }
    for (size_t k = 0; k < w.protos.size(); k++) { const std::string& n = w.protos[k].name; if ((n.rfind("shrub_", 0) && n.rfind("leaf_shrub", 0)) || n.rfind("shrub_hedge_", 0) == 0 /* the body of a hedge stays, so its leaves do */) continue; bool stay = false; for (auto* q : keep) stay |= n.find(q) != std::string::npos; if (stay) continue; auto& I = w.inst[k]; const bool leaf = n[0] == 'l'; if (leaf) I.erase(std::remove_if(I.begin(), I.end(), [&](const Inst& i) { return i.p.x > x0 && i.p.x < x1 && i.p.y > y0 && i.p.y < y1; }), I.end());
        else if (forGood) I.erase(std::remove_if(I.begin(), I.end(), [&](const Inst& i) { return i.p.x > x0 && i.p.x < x1 && i.p.y > y0 && i.p.y < y1; }), I.end()); else for (auto& i : I) if (i.p.x > x0 && i.p.x < x1 && i.p.y > y0 && i.p.y < y1) i.ex[3] = COLD_ONLY; }
}
// black iron hoops, one behind the other, that keep feet out of a bed
void hoops(World& w, vec2 a, vec2 b) {
    if (w.proto("hoops_warm") < 0) { Proto P; P.name = "hoops_warm"; P.nlod = 3; P.dist[0] = 7; P.dist[1] = 25; P.dist[2] = 110; P.radius = .75f; P.collide = false; for (int l = 0; l < 3; l++) { MeshBuilder m; m.tint = {38, 39, 40}; for (int k = 0; k < 5; k++) { const float x = -.5f + .2f * k + .1f, y = (k & 1) * .014f; std::vector<vec3> q{{x - .13f, y, -.05f}}; const int n = l == 0 ? 10 : l == 1 ? 5 : 3; for (int i = 0; i <= n; i++) { const float t = PI * i / n; q.push_back({x - .13f * std::cos(t), y, .27f + .13f * std::sin(t)}); } q.push_back({x + .13f, y, -.05f}); m.tube(q, l == 2 ? .010f : .0075f, l == 0 ? 6 : 3, M_IRON); } P.lod[l].v = m.v; P.lod[l].i = m.i; } w.addProto(std::move(P)); }
    const float L = length(b - a); const int n = std::max(1, int(L + .5f)); const vec2 d = (b - a) * (1 / L); for (int i = 0; i < n; i++) { const vec2 p = a + d * (L * (i + .5f) / n); w.put("hoops_warm", {p.x, p.y, w.groundZ(p.x, p.y)}, std::atan2(d.y, d.x) + .015f * std::sin(i * 2.3f), 0, .06f * std::sin(i * 5.1f), {}, 1); }
}
void goldDome(World& w, float x, float y, float r, float h, Tint t = {196, 226, 200});
// The big plants of both borders as they stood on 17 November 2026 (the owner's photograph from Butler's terrace, places good to half a metre); on 23 November and 10 December they were still there, so the winter planting of the films of 2021 is gone.
void domeWood(World& w, float x, float y, float r, float h, bool cold = false) { for (const char* n : {"shrub_thicketwood_0", "twig_shrub_thicket_0"}) { const int k = w.proto(n); if (k < 0 || (cold && n[0] == 't')) continue; w.put(n, {x, y, w.groundZ(x, y)}, x, r / 1.05f - 1, h / 1.85f - 1, {}, 1, .5f); if (cold) w.inst[size_t(k)].back().ex[3] = COLD_ONLY; } }      // cold: the leaves of summer bring stems of their own
void westBorder(World& w) {
    clear(w, -42.9f, -124.2f, -22.6f, -120.2f, {}, true);
    atWall(w, {{"oakleaf", -26.1f, -121.9f, 1.70f, 1.05f}, {"oakleaf", -25.3f, -122.6f, 1.15f, .75f}, {"hibiscus", -36.3f, -121.4f, 3.6f, 1.25f}, {"barberry", -24.4f, -122.7f, 1.75f, .72f}, {"dogwood", -31.9f, -121.0f, 1.7f, .75f}, {"hydrangea", -36.1f, -121.6f, 1.25f, .7f}, {"hydrangea", -38.9f, -121.4f, 1.3f, .7f},
        {"barberry", -26.3f, -123.35f, .76f, .62f}, {"barberry", -28.6f, -123.40f, .86f, .58f}, {"barberry", -35.9f, -123.50f, .78f, .56f}, {"barberry", -39.35f, -123.50f, .72f, .50f},
        {"hosta_gold", -29.75f, -123.72f}, {"hosta_gold", -33.2f, -123.72f}, {"hosta_gold", -30.05f, -122.95f}, {"hosta_gold", -36.7f, -123.75f, .36f, .36f}, {"hydrangea", -30.9f, -122.80f, 1.05f, .70f}, {"hydrangea", -29.8f, -122.2f, 1.15f, .70f}, {"hydrangea", -32.0f, -122.65f, 1.0f, .60f}, {"hydrangea", -36.7f, -122.6f, 1.15f, .75f}, {"hydrangea", -37.8f, -122.8f, 1.0f, .62f},
        {"joepye", -39.3f, -122.55f, 1.85f, .72f}, {"joepye", -38.5f, -122.1f, 1.65f, .60f}, {"joepye", -40.25f, -122.6f, 1.7f, .62f}, {"joepye", -27.4f, -122.5f, 1.15f, .50f}, {"joepye", -39.8f, -121.95f, 1.8f, .62f}, {"rose", -25.4f, -122.4f, .85f, .5f}, {"rose", -27.0f, -122.1f, 1.0f, .55f}, {"arborcone", -23.3f, -121.9f, 3.6f, .55f}, {"arborcone", -41.9f, -121.9f, 3.4f, .52f}, {"barberry", -24.8f, -123.55f, .84f, .62f}, {"hydrangea", -25.0f, -122.0f, .85f, .5f}});
    set(w, {{"purpledome", -25.9f, -122.35f, 4.3f, 1.95f}, {"purpledome", -38.8f, -122.35f, 4.2f, 1.75f}});
    domeWood(w, -25.9f, -122.65f, 1.1f, 4.0f, true); domeWood(w, -36.3f, -122.6f, 1.1f, 3.3f); domeWood(w, -38.8f, -122.65f, 1.1f, 3.8f, true); for (vec4 q : {vec4{-23.65f, -123.30f, .54f, .64f}, vec4{-23.95f, -122.1f, .50f, .60f}}) warmShrub(w, "box", 1, .75f, 1.f, {q.x, q.y, w.groundZ(q.x, q.y)}, q.z, q.w, q.x * 9, {160, 174, 126});
    drift(w, "impatiens", -28.2f, -123.85f, -26.95f, -122.85f, .30f); drift(w, "impatiens", -33.0f, -124.05f, -31.1f, -123.05f, .31f); drift(w, "impatiens", -38.8f, -124.08f, -36.4f, -123.15f, .31f); drift(w, "impatiens", -42.1f, -124.05f, -39.9f, -122.95f, .31f);
    drift(w, "salvia", -28.3f, -124.10f, -27.1f, -123.70f, .27f); drift(w, "salvia", -31.6f, -124.10f, -30.2f, -123.45f, .26f); drift(w, "salvia", -35.3f, -124.10f, -33.6f, -123.35f, .26f); drift(w, "salvia", -38.8f, -124.10f, -37.7f, -123.75f, .28f); drift(w, "salvia", -26.0f, -124.0f, -25.2f, -123.6f, .28f);
    drift(w, "phlox", -34.8f, -123.30f, -32.5f, -122.3f, .36f, .85f); drift(w, "phlox", -36.1f, -122.95f, -34.8f, -121.9f, .36f, 1.15f); drift(w, "anemone", -34.2f, -122.7f, -32.4f, -122.0f, .46f, 1.0f); drift(w, "phlox", -29.0f, -122.8f, -28.0f, -122.2f, .36f, 1.0f); drift(w, "coneflower", -26.0f, -123.0f, -25.1f, -122.6f, .36f);
    drift(w, "tulip_pink", -38.8f, -124.05f, -36.4f, -122.9f, .24f); drift(w, "tulip_white", -34.6f, -124.05f, -31.4f, -123.0f, .24f); drift(w, "tulip_pink", -30.4f, -124.05f, -29.3f, -123.1f, .24f); drift(w, "tulip_red", -28.2f, -124.05f, -27.0f, -122.8f, .24f);      // which colours stood here in spring is not on any picture: a guess
    drift(w, "pachysandra", -42.2f, -124.12f, -25.0f, -123.72f, .27f); drift(w, "pachysandra", -25.0f, -123.95f, -22.9f, -121.0f, .32f); hoops(w, {-41.9f, -123.93f}, {-24.9f, -123.93f}); drift(w, "impatiens_violet", -43.2f, -128.6f, -42.5f, -127.6f, .32f);      // round the corner of the hedge across the walk
    atWall(w, {{"laurel", -27.8f, -122.0f, 1.45f, .85f}, {"laurel", -29.1f, -122.05f, 1.40f, .85f}, {"laurel", -39.6f, -122.1f, 1.45f, .85f}, {"laurel", -40.8f, -122.05f, 1.40f, .85f}}); goldDome(w, -30.1f, -121.45f, 1.15f, 2.4f, {250, 246, 220}); goldDome(w, -33.6f, -121.4f, 1.05f, 2.25f, {250, 246, 220});      // the western ones are quite yellow (86)
}
// golden cypress clipped to one smooth low dome (484)
void goldDome(World& w, float x, float y, float r, float h, Tint t) { float each = r * .76f; y = before(y, each); for (int k = 0; k < 2; k++) flora(w, "goldthread", x + r * (k ? .30f : -.30f), y, h * (k ? 1.f : .94f), each, t); }
void eastBorder(World& w) {
    clear(w, 21.8f, -124.2f, 42.4f, -120.2f, {}, true);
    atWall(w, {{"barberry", 22.75f, -123.40f, .98f, .64f}, {"oakleaf", 23.2f, -122.2f, 1.6f, 1.05f}, {"joepye", 27.0f, -122.0f, 1.75f, .72f}, {"paledome", 27.8f, -121.6f, 2.2f, 1.20f}, {"joepye", 29.4f, -123.0f, 1.8f, .70f}, {"joepye", 26.4f, -122.9f, 1.8f, .70f}, {"paledome", 31.7f, -121.6f, 3.0f, 1.15f}, {"joepye", 33.0f, -122.9f, 1.9f, .75f}, {"barberry", 23.8f, -122.6f, 2.2f, .92f}, {"dogwood", 38.5f, -121.5f, 1.35f, .7f},
        {"barberry", 29.2f, -123.42f, .84f, .54f}, {"barberry", 25.9f, -123.55f, .64f, .46f}, {"hosta_gold", 28.2f, -123.72f}, {"hosta_gold", 27.7f, -123.05f}, {"hosta", 33.4f, -123.55f}, {"hosta_gold", 31.6f, -123.72f}, {"hydrangea", 27.2f, -122.45f, 1.15f, .74f}, {"hydrangea", 33.0f, -123.0f, 1.05f, .70f}, {"hydrangea", 33.9f, -122.8f, 1.10f, .72f}, {"oakleaf", 37.9f, -123.1f, 1.05f, .85f}, {"oakleaf", 36.3f, -123.2f, .95f, .75f}, {"shrubrose", 39.2f, -122.75f, 1.35f, .85f}, {"shrubrose", 40.3f, -122.9f, 1.15f, .75f}, {"barberry", 36.1f, -123.55f, .66f, .46f}, {"arborcone", 41.4f, -122.0f, 3.7f, .50f}, {"arborcone", 22.5f, -121.9f, 3.6f, .46f}});
    set(w, {{"purpledome", 25.0f, -122.35f, 4.4f, 1.95f}, {"purpledome", 38.3f, -122.35f, 4.5f, 2.05f}});      // vases of bare stems: the crowns begin above the coping and lean out over it (17 November 2026)
    domeWood(w, 25.0f, -122.65f, 1.15f, 4.2f, true); domeWood(w, 38.3f, -122.65f, 1.15f, 4.2f, true); warmShrub(w, "box", 0, .45f, .70f, {41.45f, -123.35f, w.groundZ(41.45f, -123.35f)}, .46f, .86f, 1.f, {160, 174, 126});
    drift(w, "impatiens", 26.2f, -123.70f, 27.4f, -122.95f, .31f); drift(w, "impatiens", 30.0f, -124.05f, 31.2f, -122.95f, .31f); drift(w, "impatiens", 31.9f, -124.05f, 33.0f, -123.1f, .31f); drift(w, "impatiens", 38.6f, -124.05f, 41.9f, -123.1f, .31f);
    drift(w, "salvia", 26.5f, -124.10f, 27.8f, -123.65f, .27f); drift(w, "salvia", 23.5f, -123.9f, 24.5f, -123.55f, .30f); drift(w, "impatiens_violet", 23.3f, -124.05f, 24.7f, -123.75f, .27f); drift(w, "impatiens_violet", 33.7f, -124.10f, 35.4f, -123.6f, .27f); drift(w, "geranium", 34.9f, -124.05f, 38.4f, -123.55f, .40f); atWall(w, {{"laurel", 24.5f, -121.95f, 1.45f, .85f}, {"laurel", 25.8f, -121.9f, 1.40f, .85f}, {"laurel", 36.2f, -122.05f, 1.50f, .90f}, {"laurel", 37.6f, -122.1f, 1.45f, .85f}, {"hydrangea", 24.3f, -123.0f, 1.0f, .62f}, {"hydrangea", 25.3f, -122.75f, 1.05f, .60f}}); drift(w, "impatiens", 24.6f, -124.05f, 26.1f, -123.5f, .30f);
    drift(w, "anemone", 33.4f, -123.2f, 35.7f, -122.2f, .40f, 1.25f); drift(w, "anemone", 38.2f, -122.6f, 39.7f, -121.9f, .42f, 1.55f); drift(w, "phlox", 25.8f, -122.9f, 27.0f, -121.9f, .36f, 1.0f); drift(w, "phlox", 30.4f, -123.5f, 32.3f, -122.5f, .34f, .95f); goldDome(w, 34.4f, -121.5f, 1.45f, 2.7f, {240, 226, 190}); goldDome(w, 29.6f, -121.5f, 1.25f, 2.6f, {226, 196, 160}); drift(w, "impatiens_white", 28.2f, -123.1f, 29.0f, -122.75f, .32f);
    drift(w, "pachysandra", 22.4f, -124.12f, 42.2f, -123.72f, .27f); hoops(w, {22.5f, -123.93f}, {41.9f, -123.93f});
    drift(w, "tulip_white", 26.3f, -124.05f, 28.0f, -122.9f, .24f); drift(w, "tulip_pink", 30.2f, -124.05f, 33.0f, -123.0f, .24f); drift(w, "tulip_red", 38.8f, -124.05f, 41.2f, -123.0f, .24f);
}
// the two beds beside Butler Library's ramps, mirror images of each other: purple column beech, clipped cone (which stands there all year), hydrangeas with leaves like an oak's, cream-edged euonymus, hostas over the kerb (224 to 236, 282 to 298; summer film 2284 to 2300, 2542 to 2602)
void ramps(World& w) {
    coldTrees().push_back({-27.2f, -210.0f, 2.2f});
    clear(w, 23.4f, -211.4f, 44.2f, -208.1f, {"cone", "egg", "tall"}); clear(w, -43.6f, -212.2f, -22.8f, -208.1f, {"cone", "egg", "tall"});
    set(w, {{"beech", 28.7f, -210.1f, 6.4f, .78f} /* a narrow column, orange brown on 3 November 2026 */, {"euonymus", 26.2f, -208.9f, .80f, .62f}, {"euonymus", 30.6f, -208.95f, 1.12f, .85f}, {"hosta", 25.0f, -208.8f}, {"hosta_rim", 27.4f, -208.75f}, {"hosta_rim", 28.3f, -208.8f, .46f, .46f}, {"laurel", 25.2f, -209.8f}, {"laurel", 26.3f, -210.2f}, {"anemone", 24.4f, -209.5f, 1.15f, .4f}, {"anemone", 25.7f, -209.3f, 1.05f, .34f}, {"hosta", 31.0f, -208.75f}, {"hosta", 31.9f, -208.7f, .40f, .40f},
        {"rhodo", 34.4f, -209.8f, 2.15f, 1.35f}, {"hydrangea_blue", 36.6f, -209.2f, .95f, .62f}, {"hydrangea_blue", 37.3f, -209.5f, 1.0f, .62f}, {"hosta_rim", 36.6f, -208.7f, .42f, .44f}, {"hosta", 37.4f, -208.65f}, {"oakleaf_big", 38.6f, -209.7f, 2.05f, 1.20f}, {"oakleaf_big", 40.2f, -210.0f, 2.20f, 1.25f}, {"oakleaf", 39.6f, -208.95f, 1.15f, .75f}, {"euonymus", 41.6f, -209.2f, .95f, .75f}, {"euonymus", 42.6f, -209.5f, .85f, .62f}});
    drift(w, "boxleaf", 33.2f, -208.95f, 36.0f, -208.45f, .52f, .52f); drift(w, "spirea", 41.0f, -208.75f, 43.9f, -208.3f, .46f); drift(w, "geranium", 23.8f, -208.75f, 33.0f, -208.10f, .46f); drift(w, "pachysandra", 24.0f, -210.9f, 43.6f, -208.2f, .42f, 0, .75f);
    set(w, {{"yewcone", -26.5f, -210.1f, 6.8f, .80f} /* dark green on the same day */, {"euonymus", -24.3f, -209.4f, .85f, .60f}, {"boxleaf", -25.3f, -208.85f, .72f, .52f}, {"hosta_rim", -29.3f, -208.75f}, {"hosta_rim", -30.2f, -208.85f, .62f, .60f}, {"laurel", -28.3f, -209.6f}, {"laurel", -29.3f, -209.8f}, {"laurel", -30.4f, -209.9f}, {"laurel", -27.2f, -208.95f, .7f, .5f}, {"euonymus", -32.3f, -208.9f, 1.05f, .74f}, {"hosta", -31.3f, -208.7f, .42f, .42f},
        {"rhodo", -35.1f, -209.9f, 2.1f, 1.30f}, {"rhodo", -37.3f, -210.2f, 1.75f, 1.15f}, {"oakleaf", -36.6f, -208.95f, .95f, .75f}, {"anemone", -35.8f, -208.75f, .95f, .36f}, {"anemone", -36.4f, -209.4f, 1.15f, .40f}, {"laurel", -38.6f, -209.8f, 1.0f, .75f}, {"laurel", -39.7f, -210.1f, 1.0f, .75f}, {"hosta", -38.2f, -208.75f, .52f, .56f}, {"hosta", -39.2f, -208.7f}, {"oakleaf_big", -40.7f, -209.8f, 1.95f, 1.15f}, {"oakleaf_big", -24.1f, -210.0f, 1.85f, 1.05f}, {"hydrangea", -42.2f, -209.1f, 1.0f, .65f}});
    drift(w, "boxleaf", -35.0f, -208.95f, -33.1f, -208.45f, .52f, .52f); drift(w, "anemone", -41.5f, -208.75f, -35.4f, -208.25f, .55f, .62f, .40f); drift(w, "pachysandra", -43.2f, -210.9f, -23.2f, -208.2f, .42f, 0, .75f);
}
// mauve asters over the hedge of the dining terrace before John Jay, spikes of lilyturf at its foot (316 to 330)
void johnJay(World& w) { clear(w, 55.6f, -230.3f, 74.2f, -229.6f); drift(w, "liriope", 55.8f, -230.2f, 73.8f, -229.75f, .30f); drift(w, "aster_mauve", 57.4f, -231.75f, 72.6f, -231.35f, .50f, 1.46f, .9f); drift(w, "lilyspike", 56.0f, -230.15f, 73.4f, -229.8f, .42f, 0, .22f); }
}
void onlyIn(World& w, const char* proto, bool warm, float x, float y, float r) {
    const int k = w.proto(proto); if (k < 0) return; const std::string n = std::string(proto) + (warm ? "_warm" : "_cold"); std::vector<Inst> mine; auto near = [&](const Inst& i) { return length(vec2{i.p.x - x, i.p.y - y}) < r; }; for (auto& i : w.inst[size_t(k)]) if (near(i)) mine.push_back(i); if (mine.empty()) { fprintf(stderr, "onlyIn: no %s at %.1f %.1f\n", proto, x, y); return; }
    if (w.proto(n) < 0) { Proto q = w.protos[size_t(k)]; q.name = n; w.addProto(std::move(q)); } auto& I = w.inst[size_t(k)]; I.erase(std::remove_if(I.begin(), I.end(), near), I.end()); auto& J = w.inst[size_t(w.proto(n))]; J.insert(J.end(), mine.begin(), mine.end());
}
namespace {
// what the walk of early autumn found in other places than the tour in December
void furniture(World& w) {
    for (vec2 q : {vec2{-58.7f, -139.0f}, vec2{-63.4f, -138.85f}, vec2{-68.1f, -138.65f}}) onlyIn(w, "tb_strap3", false, q.x, q.y, .5f);
    for (float x : {-61.4f, -66.0f}) { onlyIn(w, "pz_planter", false, x, -137.8f, .4f); clear(w, x - .5f, -138.3f, x + .5f, -137.3f); }
    for (vec2 q : {vec2{-80.75f, -156.6f}, vec2{-80.95f, -163.9f}, vec2{-81.0f, -169.0f}, vec2{-91.75f, -161.7f}}) { onlyIn(w, "tb_cafe", false, q.x, q.y, .3f); onlyIn(w, "tb_chair", false, q.x, q.y, 1.4f); }
}
}
std::vector<vec3>& coldTrees() { static std::vector<vec3> L; return L; }
void keepsFlora(kept::File& f) { f(coldTrees()); }
void floraHoops(World& w, vec2 a, vec2 b) { hoops(w, a, b); }
void clearBed(World& w, float x0, float y0, float x1, float y1) { clear(w, x0, y0, x1, y1); }
void floraBeds(World& w) { floraLibrary(w); furniture(w); westBorder(w); eastBorder(w); ramps(w); johnJay(w); floraPlaza(w); floraDoors(w); floraLawns(w); floraEarl(w); }
