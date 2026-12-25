// Leaves near the eye: within some eight metres every spray of a crown, further off a flat card (trees.cpp), stands there leaf by leaf (sprigs.cpp).
#pragma once
#include "world.h"
struct Ark;
struct SprigCards { struct Cell { vec3 lo, hi; uint32_t first, n; }; std::vector<Cell> cells; std::vector<Vtx> card; void ark(Ark& a); };      // the first corner of every card of one tree, sorted into cells of two metres
void sprigCards(int proto, const Mesh& m);      // called by makeTree for the nearest crown
const SprigCards* sprigsOf(int proto);
constexpr float kSprigFar = 7.f, kSprigFine = 2.2f;      // the same numbers stand in season.glsl
constexpr int kSprigs = 12;      // sprays: the tiles of leaf0, leaf1 and leaf2
bool sprigMeshes(std::vector<Vtx>& v, std::vector<uint32_t>& i, uint32_t first[kSprigs][2], uint32_t count[kSprigs][2]);
