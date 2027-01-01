#pragma once
#include "core.h"
#include <cstdint>
#include <vector>
struct Renderer; struct Mesh; struct Vtx;
// Two meshes go through the whole campus in one piece: the leaks and runs on the walls, and the clear glass. Their triangles stand in the order in which the houses were built, so a stretch of the list lies in one place. Each stretch gets a box,
// and a picture draws only those it can see, in the order they always had: what is blended comes out the same. Where no boxes were made (or another number of triangles is asked for than they were made from) the whole is drawn.
namespace sheets {
enum Which { STAINS, GLASS, MANY };
void cut(Which k, const Mesh& m);      // from a mesh that is there as a whole
void corners(Which k, size_t from, const Vtx* v, size_t n); void triangles(Which k, size_t from, size_t all, const uint32_t* i, size_t n);      // piece by piece, as a cooked world brings them (cook.cpp)
void draw(Renderer& r, Which k, int n, const vec4 pl[6], vec3 eye, float reach);      // n: numbers in the whole list; its vertex array is bound. reach: nothing of it shows farther away
}
