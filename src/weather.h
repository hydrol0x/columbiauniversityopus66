#pragma once
#include "world.h"
#include <atomic>
// weathering: distances to inner corners and ledges for flat faces, and stains drawn over them (weather.cpp, shaders/weather.glsl, shaders/stain.frag)
struct DirtFace { uint32_t at; int nv; vec3 n, T, B; float lo[2], hi[2], d; bool weather; };      // a flat face: where its corners stand in the list V and how many, axes along and up, extent, distance along n
uint16_t edgeCode(float d, bool inner);
void findLedges(World& w, std::vector<DirtFace>& F, std::vector<uint32_t>& V, const std::vector<uint8_t>& took, const bool* of, std::vector<uint64_t>& ed);      // took: triangles that are in F already; of: the materials that count
// A stain on a flat face: from the point p (its source) downwards, standing on a wall whose outward side is local -y of the yaw (as in MeshBuilder::frame). It reaches hw metres to either side and len
// metres down; the part from v0 to v1 metres below p is drawn (a run that crosses a ledge is put together from such parts). kind: see shaders/stain.frag. Tint: what the stain does to the stone (white: nothing).
enum { STAIN_LEAK = 1, STAIN_DRIPS, STAIN_WASH, STAIN_RUN };
void stain(World& w, vec3 p, float yaw, float hw, float len, int kind, float k, Tint t, int seed, float v0 = 0, float v1 = -1);
void airMarks(World& w, const struct Bvh& bv);      // under air conditioners (aircon.cpp), called while the ledges are sought
