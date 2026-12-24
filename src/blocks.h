// The ordinary houses of the blocks (area_blocks.cpp). street.cpp hands every house without a model of its own over to
// blockHouse first; what that turns down (colleges, churches, post-war buildings) keeps the plain front of street.cpp.
#pragma once
#include "roads.h"
bool blockHouse(World& w, Building& b, const std::vector<Rd>& rd, const std::vector<vec2>& shops);
void footing(const World& w, std::vector<WallFace>& F);      // street.cpp: the walls go down to the pavement
// a rear or party wall for the city shader (shaders/rears.glsl): its old paint, patches and signs by lot, its topmost courses laid anew. nb windows across, storeys fh high counted from z0
void rearQuads(World& w, int bin, const WallFace& f, int kind, Tint t, bool party, int nb, float z0, float fh);
void redBrick(Tint& t, Mat m);      // the tints of red brick were chosen for a sheet that was red itself; brings them to the brick of the photographs
Tint roofCoat(int bin, float z);  // the coat of a flat roof, by lot; one part in three at another height has its own
void blockParts(World& w);        // the prototypes bk_... of the ordinary houses, made once
void houseNumber(World& w, int bin, vec3 at, float yaw, bool marquee);      // over the door, if it is known (area_housenumbers.cpp)
