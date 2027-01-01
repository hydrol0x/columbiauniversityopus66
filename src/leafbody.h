// The body of a door's leaf that turns: inside::open() cuts it out of a front that was only ever seen from before it, shut. See leafbody.cpp and tools/leaf_check.cpp.
#pragma once
#include "world.h"
namespace inside {
struct LeafBody { bool made = false; float y0 = 0, y1 = 0; int back = 0, edge = 0, plate = 0; /* faces added */ };
std::vector<uint8_t> leafCase(Mesh& m, float W, float H, float side);      // 1: triangles of the case round the door, which stay; 2: of the other leaf's edge, which go
LeafBody closeLeaf(Mesh& m, float W, float H, float side, bool pair);      // m: x from the hinges, y into the house from where the leaf hangs, z from its foot; W its breadth; side: +1 the hinges are at its +x end, 0, and it reaches to -W; pair: it meets another leaf, not a jamb
}
