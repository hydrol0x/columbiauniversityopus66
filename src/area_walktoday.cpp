// What grows in the four long beds of College Walk since 2025, besides the trees (walkToday() in trees.cpp): on either side of each bench bay a dark broad-leaved evergreen, a closed cone, and between the pair of one plot a low
// clipped hedge along the walk, in which the lamp stands. Measured by side A in three photographs of 16 April, 19 November and 4 December 2026, each figure about .7 m sure. The bays, benches and kerbs: area_edging.cpp and others.
#include "campus.h"
#include "seasons.h"
#include "bays.h"
void hedgeRow(vec2 a, vec2 d, float L, float wd, float h, int ends);      // area_hedges.cpp
namespace {
const float BAY = 2 * walkbay::HALF, STEP = 11.7f, OUT = 1.1f;      // length of a bay, from bay to bay, how far an evergreen stands from its end
void build(World& w) {
    if (!walkCherries()) return; Rng g(1911);
    for (int north = 0; north < 2; north++) for (int east = 0; east < 2; east++) {
        const float y = north ? walkbay::YN - 1.25f : walkbay::YS + 1.25f, first = walkbay::X[east ? 5 : 4], s = east ? 1.f : -1.f;
        for (int k = 0; k < 5; k++) {
            const float x = first + s * STEP * k; for (float e : {-1.f, 1.f}) { const float px = x + e * (BAY / 2 + OUT) + g.range(-.12f, .12f), h = g.range(2.05f, 2.75f); if (std::fabs(px) > 48.6f) plant(w, "holly", px, y + g.range(-.1f, .1f), g.range(.56f, .64f), h, {uint8_t(138 + g.i(18)), uint8_t(150 + g.i(18)), uint8_t(142 + g.i(14))}); }
            if (k < 4) { const float a = x + s * (BAY / 2 + OUT + .85f), L = STEP - BAY - 2 * (OUT + .85f); hedgeRow({s > 0 ? a : a - L, y}, {1, 0}, L, .75f, .52f, 3); }
        } }
    if (const float x = 59.4f, y = -99.7f; w.proto("hydrant") >= 0) w.put("hydrant", {x, y, w.groundZ(x, y) - .06f}, -PI / 2 - .35f, 0, 0, {46, 47, 51}, .92f, .3f);      // sunk a little and turned from the drive: photograph of 19 November 2026
}
Own reg({}, build, 2);
}
