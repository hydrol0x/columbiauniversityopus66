// Surfaces in one plane: which of them is in front (ties.cpp).
#pragma once
#include "world.h"
size_t settleTies(Mesh& m, const std::function<vec3(const Vtx&)>* at = nullptr /* where a corner lies, for models that are stretched */, bool threads = true);      // writes the places into the normals; how many triangles lie on others
void settleModels(World& w);
float nearPlane(const struct Bvh& col, vec3 eye, float pitch);      // how near the picture has to begin
