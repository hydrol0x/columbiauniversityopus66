// The ordinary houses of the blocks (area_blocks.cpp). street.cpp hands every house without a model of its own over to
// blockHouse first; what that turns down (colleges, churches, post-war buildings) keeps the plain front of street.cpp.
#pragma once
#include "roads.h"
bool blockHouse(World& w, Building& b, const std::vector<Rd>& rd, const std::vector<vec2>& shops);
void footing(const World& w, std::vector<WallFace>& F);      // street.cpp: the walls go down to the pavement
