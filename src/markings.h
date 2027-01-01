// What is painted on the streets and let into them (area_markings.cpp). The marks are not geometry: they go into a table from which shaders/marks.glsl draws them on the asphalt.
#pragma once
#include "world.h"
#include <functional>
void addPatch(float x0, float y0, float x1, float y1, float tone, float seam = .03f, bool overPaint = false, float yaw = 0);      // cut open and filled again: how dark against the road round it, width of the tar along its edges
void addCover(float x, float y, float r, int pattern, float collar = 0, float tone = 1);      // cast cover: 0 waffle, 1 rings, 2 knobs; collar: half width of the newer paving round it, square when negative
void addCrack(vec2 a, vec2 b, float stray, float width, bool tar = false);                      // from a to b, wandering so far to either side
void addStripe(vec2 a, vec2 b, float half, float wear, float tone);                                // a painted line; tone as in shaders/marks.glsl, 3 the bleached green of a park walk
void addDrain(float x, float y, float hx, float hy);                                           // grate against the kerb
void zebras(World& w, const std::function<void(vec2 middle, vec2 along, float half, float halfBand)>& f);      // the crossings: vehicles do not stop there
void angledBays(const std::function<void(vec2 foot, vec2 in)>& f);                             // 120th Street, north side: the middle of each parking bay where it opens to the street, and the way in
void zebraGround(World& w);                                                                    // the park's own street data brings bars as triangles: where a fitted crossing lies they become plain road again
struct MarkTable { std::vector<uint32_t> px; int w = 0, h = 0, gw = 0, gh = 0; float x0 = 0, y0 = 0; }; void markTable(World& w, MarkTable& t);
using WalkPut = std::function<void(vec2 o, vec2 d, float hu, float hv, int kind, vec4 a, vec4 b, int layer)>; void walkMarks(World& w, const WalkPut& put);      // what lies on the flags of the streets (walkmarks.cpp)
