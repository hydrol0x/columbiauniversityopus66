// What somebody has done to the surfaces of the world while playing: washed clean, made wet, drawn on with chalk. The world is cut into cubes of 2 m; whoever paints on a face of the world gets a small picture (512 by 512) for that cube and that way of facing, laid flat over the face. Drawn into the picture before it is lit, so that light, rain and shadows treat it like the stone itself.
#pragma once
#include "core.h"
struct Renderer; struct Camera;
namespace washed {
// a stroke from a to b on a surface that faces n; r: half its width in metres; how clean (0..1) and how wet (0..1) it leaves what it touches
void wash(vec3 a, vec3 b, vec3 n, float r, float clean, float wet);
void chalk(vec3 a, vec3 b, vec3 n, float r, float much, int colour);      // colour 0..7; washing takes chalk away
void forget();                          // everything as it was
int tiles();                            // pictures in use
void draw(Renderer& r, const Camera& c, float dt);      // called by the renderer, before the weather
}
