// Doors of oak under a Gothic arch, as the seminaries and Teachers College have them: a moulded casing that follows the arch, a transom, a head of blind or glazed tracery, and a pair of leaves of framed oak.
// Each is one instanced part with three levels, in the frame of doorkit.h: x across, z up from the floor, the street on the side of -y, y = 0 the face of the leaves, the origin on the floor where the leaves meet.
// Sizes and members after photographs of the Broadway door of Union Theological Seminary (2009, 2026) and of its door on Claremont Avenue (2026); see docs/flags/P3.md.
#pragma once
#include "doorkit.h"
#include "tc_kit.h"
namespace p3 {
enum Leaf {
    LIGHTS,   // three pointed lights over a row of square panels over a row of tall ones, brass plates and pulls
    STRAP,    // upright boards, a small leaded window, iron strap hinges with scrolls, a ring to pull
    TALL,     // a tall glazed light with a pointed head in each leaf, a panel at the foot; the leaves run up into the arch when there is no head
    PANELS,   // panels only
    SQUARES,  // two columns of raised squares
    GRID      // square panes in broad bars from the foot to the head, three across
};
struct Oak {
    std::string name; float w = 2.4f, zs = 1.9f, r = .9f; int k = 2;      // the opening in the stone at the depth of the door: width, springing over the floor, rise; kind of arch as in tc::Op
    float lw = 2.0f, lh = 2.05f;                                          // both leaves together, their height; lh 0: the leaves run up into the arch and fill it (TALL and PANELS)
    Leaf leaf = LIGHTS; int head = 7 /* lights of the tracery over the transom, 0: plain boards */; bool glazed = false /* the head has glass, else sunk panels */; bool iron = false /* handles of iron, not of brass */;
    int leaves = 2; Tint oak{214, 220, 118} /* green a little (2 to 4 %) over red: shaders/detail.glsl, oak(), paints golden oak then; red mahogany below, silver grey boards above */; float seed = .37f, casing = .10f /* breadth of the moulded frame */;
};
void oak(World& w, const Oak& s, vec3 p, float yaw);      // p: the floor in the middle of the opening, on the face of the leaves
}
