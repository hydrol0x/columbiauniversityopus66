#pragma once
#include "world.h"
// A revolving door with four wings, its middle at c, seen from outside along +y of the frame turned by yaw: floor z0, top of the canopy z1, turn: how far the wings stand round (revolver.cpp)
void revolvingDoor(World& w, vec2 c, float yaw, float z0, float z1, float turn, uint32_t seed);
void doorNotice(World& w, vec3 at, float yaw, float wd, float ht, uint32_t seed);      // a sheet of paper stuck to a pane: grey lines, no words
