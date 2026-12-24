// House numbers over the doors of the apartment houses on Morningside Drive: cut into the entablature of the porch, or in white on the edge of a marquee. Only numbers that are known.
#include "blocks.h"
#include "lettering.h"
void houseNumber(World& w, int bin, vec3 at, float yaw, bool marquee) {
    static const struct { int bin; const char* no; } N[] = {{1056040, "44"}, {1056052, "50"}, {1056053, "54"}, {1059506, "88"}, {1059512, "90"}, {1059518, "100"}, {1059519, "106"}};
    for (auto& n : N) if (n.bin == bin) { MeshBuilder& b = w.st; b.frame({at.x, at.y, 0}, yaw); Type t; t.face = marquee ? T_HELV : T_ROMAN; t.cap = marquee ? .16f : .17f; t.ink = marquee ? Tint{222, 220, 210} : Tint{74, 66, 56}; t.m = M_PAINT; type(b, ahead(0, 0, at.z), n.no, t); b.frame({0, 0, 0}); b.tint = {}; }
}
