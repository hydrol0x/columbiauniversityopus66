// A room to try the kit on: walls with windows and a door, a coffered ceiling, two columns, a flight of stairs. Built nowhere on the campus: "morningside --inside testroom tests/inside_testroom.txt OUT".
#include "inside_kit.h"
using namespace inside;
namespace {
const float X0 = 600, Y0 = 600, FL = 40, W = 12, D = 9, H = 5.2f, T = .6f;
void build(Kit& k) {
    const int hall = k.room("Hall", {{{X0, Y0, FL}, {X0 + W, Y0 + D, FL + H}}}); k.entrance({X0 + W / 2, Y0 - T}, 0, 1.8f, FL, FL + 2.7f, 2, 2.4f, .2f);
    Frame f; f.nx = 2; f.ny = 4; for (float x : {2.2f, 9.8f}) k.window({X0 + x, Y0 - T}, 0, 1.4f, FL + .9f, FL + 3.9f, f); for (float y : {2.2f, 4.6f, 7.f}) k.window({X0 - T, Y0 + y}, -PI / 2, 1.3f, FL + .9f, FL + 3.8f, f, true);
    WallLook w; w.dado = 1.05f; w.crown = .34f; w.crownKind = 2; w.base = .2f; DoorLook d; d.leaves = 2; d.transom = .5f; k.door({X0 + 3, Y0 + D}, 0, 1.7f, FL, 2.3f, d);
    k.walls(rect(X0, Y0, X0 + W, Y0 + D), FL, FL + H, w); k.floor(rect(X0, Y0, X0 + W, Y0 + D), FL, look::PARQUET); k.coffers({X0, Y0}, {X0 + W, Y0 + D}, FL + H, 6, 4, .28f, .30f, look::CEILING, look::CEILING.tint({226, 224, 216}));
    for (float x : {4.f, 8.f}) k.column({X0 + x, Y0 + 6.2f, FL}, H, .24f, 2, look::CONNEMARA, look::GILT, look::CARRARA); k.stair({X0 + W - 1.2f, Y0 + 2.5f, FL}, 0, 1.6f, 9, .16f, .30f); k.slab({X0 + W - 2.0f, Y0 + 5.2f, FL}, {X0 + W, Y0 + D, FL + 1.44f}, look::CARRARA);
    for (float x : {3.f, 6.f, 9.f}) k.light({X0 + x, Y0 + 4.5f, FL + 3.6f}, 2200, 0, NEUTRALC, .12f); for (float x : {3.f, 6.f, 9.f}) k.ball({X0 + x, Y0 + 4.5f, FL + 3.6f}, .14f, look::GLOBE); (void)hall;
}
Reg reg("testroom", "Test room", build);
}
