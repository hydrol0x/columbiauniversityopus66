#pragma once
#include "world.h"
void keepOffWalls(World& w);      // after the last tree: which copies must give way to a house
vec2 bentBy(const Inst& i, vec2 q);      // where a point of the copy i comes to stand, from its foot, in the world's directions
inline float upBy(const Inst& i) { return i.hh < -1.5f ? 0.f : i.hh; }      // what a copy is taller than its model, as a share: in trees that give way the field holds the planes
