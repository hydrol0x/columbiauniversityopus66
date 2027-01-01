// Low kerbs laid when the world is loaded (area_lowkerbs.cpp), beside those of assets/world/ramps.bin (area_ramps.cpp)
#pragma once
#include "world.h"
#include <array>
struct LowKerb { vec2 o, in; float half, deep, flare; int kind; };      // middle on the edge of the road, direction into the pavement, half its width, how far the slab climbs, breadth of a flare; kind 0 a crossing (studded plates), 1 through an island, 2 a drive
const std::vector<LowKerb>& lowKerbsAdded(); const std::vector<LowKerb>& lowKerbsLaid(); /* those and the ones of the file, as they were laid: a pour of its own each, paving_slabs.cpp */ void lowKerbs(World& w);
const std::vector<std::array<float, 4>>& kerbRamps();      // area_ramps.cpp: those of the file
// Where vehicles cross a pavement: middle of the way between the walls or posts, direction from the road into it, its breadth. The kerb there is searched for along the way
struct Drive { vec2 at, in; float wide; }; inline const Drive DRIVES[] = {
    {{251.9f, -198.3f}, {0, -1}, 6.0f},       // the hospital's car park, 115th Street
    {{-249.1f, 193.2f}, {-1, 0}, 5.1f},       // garage of the Interchurch Center, Claremont Avenue
    {{281.9f, -24.4f}, {-1, 0}, 3.4f},        // the lane beside East Campus, Morningside Drive
};
