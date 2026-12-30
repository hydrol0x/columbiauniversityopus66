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
            const float x = first + s * STEP * k; for (float e : {-1.f, 1.f}) { const float px = x + e * (BAY / 2 + OUT) + g.range(-.12f, .12f), h = g.range(2.05f, 2.75f); const float dy = g.range(-.1f, .1f), r = g.range(.56f, .70f); const Tint leaf{uint8_t(114 + g.i(14)), uint8_t(126 + g.i(14)), uint8_t(116 + g.i(12))}; if (std::fabs(px) > 48.6f && (east || e < 0) /* on the west side one to a bay: 10 December 2026 */) plant(w, "youngholly", px, y + dy, r, east ? h : h * .86f, leaf); }
            if (k < 4) { const float a = x + s * (BAY / 2 + OUT + .85f), L = STEP - BAY - 2 * (OUT + .85f); hedgeRow({s > 0 ? a : a - L, y}, {1, 0}, L, .75f, .52f, 3); }
        } }
    if (const float x = 59.4f, y = -99.7f; w.proto("hydrant") >= 0) w.put("hydrant", {x, y, w.groundZ(x, y) - .06f}, -PI / 2 - .35f, 0, 0, {46, 47, 51}, .92f, .3f);      // sunk a little and turned from the drive: photograph of 19 November 2026
}
// South Lawn since 2026: between the kerb of the middle path and the lawns' hedges one low row of yew, clipped by hand and never quite even, broken at the benches and at the gates (17 November 2026)
void middlePath(World& w) {
    Rng g(1117); const float bench[4] = {-137.0f, -152.3f, -167.3f, -182.6f}, gate[2] = {-132.8f, -160.4f};
    for (int side = 0; side < 2; side++) for (float y = -131.0f; y > -190.6f; y -= .60f) {
        const float v = y + g.range(-.06f, .06f); bool free = true; for (float b : bench) free = free && std::fabs(v - b) > 1.72f; for (float b : gate) free = free && std::fabs(v - b) > 1.20f; if (!free) continue;
        const float slow = .5f + .5f * std::sin(y * .83f + side * 2.1f), r = (side ? .43f : .50f) * g.range(.94f, 1.12f), h = mixf(.52f, .64f, slow) * g.range(.94f, 1.06f); const float lit = g.range(0, 1);
        plant(w, "yewrow", (side ? -9.16f : 8.43f) + g.range(-.04f, .04f), v, r, h, {uint8_t(214 + 22 * lit), uint8_t(214 + 18 * lit), uint8_t(196 + 14 * lit)});
    }
    plant(w, "magnolia", 46.7f, -41.0f, 2.10f, 5.6f);      // an evergreen with broad leaves before Buell Hall
}
Own reg({}, build, 2); Own path({}, middlePath, 2);
}
