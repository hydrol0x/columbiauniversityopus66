// Coarser versions of the still world for the distance (coarse.cpp): only lists of corners, the corners themselves are the ones that are there.
#pragma once
#include "world.h"
#include <functional>
const int COARSE = 2; const float COARSE_OFF[COARSE] = {.03f, .08f};      // by so many metres a surface may lie beside its true place in each version
const float COARSE_PIXEL = .22f;                                              // a version serves from where that is so much of a pixel
// index: triangles of one cell of the world, fixed(corner): another cell has a corner at that place, so it stays. For every version the numbers of the triangles that are left, in their old order, and their corners.
struct CoarseList { std::vector<uint32_t> tri, corner; };
void coarsen(const std::vector<Vtx>& v, const std::vector<uint64_t>& sides /* of the faces, see src/edges.cpp */, const uint32_t* index, size_t triangles, const std::function<bool(uint32_t)>& fixed, CoarseList out[COARSE]);
int shareFar(World& w);      // before the models are sent: which things are drawn as another one from afar
