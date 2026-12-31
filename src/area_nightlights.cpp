// Small lights of Low Plaza that only the night shows, read off the owner's photographs of 4 and 5 December 2026 (18:07, 18:00).
// Fountains: white uplights on the floor of each basin, close to the pedestal; two are seen from the north-west, four are assumed. The bowl's underside is the brightest stone of the plaza.
// South edge of the plaza, on the landing above the steps: a bright strip half a metre wide with brighter lengths of a metre on it. Two cameras 40 m from each other put them at the same places to a metre (x -21 to 3), so they are no reflections.
// No lamp is seen from the north: it must sit low and look away from there. Its shape, and the row east of 3.1, are guesses.
#include "campus.h"
namespace {
const vec3 COOL{.95f, 1.f, 1.12f};
}  // namespace
void plazaNightLights(World& w) {      // called by area_fountain.cpp: a registration of its own would change the order in which equal areas are built (std::sort in campus.cpp), and with it every random draw after

    // the lamps at the foot of the pedestal (their housings: area_fountain.cpp, line "lamps at the foot"): on 5 December, 18:00, pedestal and bowl stand white and evenly lit, no water falling. Strength: twice what lies on Dodge's front in the same photograph
    for (vec2 at : {vec2{-23.55f, -71.f}, vec2{22.60f, -71.f}}) {
        float z = 0; for (int k = 0; k < 16; k++) z += w.groundZ(at.x + 3 * std::cos(k * PI / 8), at.y + 3 * std::sin(k * PI / 8)) / 16;
        for (int k = 0; k < 4; k++) { const float a = -.70f + k * PI / 2; w.lights.push_back({{at.x + .95f * std::cos(a), at.y + .95f * std::sin(a), z + .27f}, 5.f, {.90f, 1.f, 1.22f}, 180, 0, 3}); }
    }
    for (float x : {-21.3f, -19.f, -16.7f, -14.6f, -12.9f, -10.6f, -8.f, -5.6f, -2.4f, 3.1f, /* guessed */ 5.6f, 8.f, 10.4f, 12.8f, 15.2f, 17.6f}) w.lights.push_back({{x, -84.05f, w.groundZ(x, -84.05f) + .20f}, 2.6f, COOL, 150 + 135 * std::fabs(std::sin(x * 7)), 0, 4});
    // the two great lanterns beside Butler's door burn white (photograph of 9 September, 21:03); their panes: gbuffer.frag. Kind 5: as 1, but not in the fixed evening
    if (const int p = w.proto("butler_lantern"); p >= 0) for (auto& q : w.inst[size_t(p)]) { const float c = std::cos(q.yaw), s = std::sin(q.yaw); w.lights.push_back({{q.p.x + .98f * s, q.p.y - .98f * c, q.p.z + 2.23f}, 11.f, {1.f, .92f, .80f}, 1100, 0, 5}); }
    // Guesses: Low's two wall globes behind the columns, the eagle lamps at Butler's east door and the second bronze post before Philosophy. No picture taken after dark shows them, burning or not; a lamp at a door in use is taken to burn. They carry the 10 of a dead lamp, which holds in the fixed evening; by the free clock gbuffer.frag lets them burn
    struct Lamp { const char* n; float out, up, lm, r; }; for (const Lamp& l : {Lamp{"low_sconce", .50f, .895f, 700, 9}, Lamp{"butler_eaglelamp", 0, 3.16f, 900, 11}, Lamp{"campus_lamp_bronze", 0, 3.2f, 900, 12}})
        if (const int p = w.proto(l.n); p >= 0) for (auto& q : w.inst[size_t(p)]) if (q.ex[0] == 10) w.lights.push_back({{q.p.x + l.out * std::sin(q.yaw), q.p.y - l.out * std::cos(q.yaw), q.p.z + l.up}, l.r, {1.f, .84f, .58f}, l.lm, 0, 5});
    // the stone lantern on St Paul's dome glows yellow from within at dusk and lights the crown of the dome (film alumni, 7 to 12 s)
    w.lights.push_back({{86.15f, -.12f, 78.45f}, 9.f, {1.f, .80f, .46f}, 1400, 0, 5});
}
