// The inside of St Paul's Chapel: a mesh of its own with light baked into its corners, drawn only through the open door or from within (b_chapel_inside.cpp, shaders/chapel.*).
#pragma once
#include "world.h"
struct Renderer; struct Camera;
namespace chapel {
bool within(vec3 p);                                     // in the room: under the vaults, behind the great door
bool barred(vec3 p);                                     // the great door is shut and stands here
bool wanted(const Renderer& r, const Camera& c, const vec4 pl[6]);      // can anything of it be seen?
void narrow(const Camera& c, vec4 pl[6]);                // from within, the world outside is only what the door shows
void draw(Renderer& r, const vec4 pl[6], const Camera& c);
int bakeInside(const std::string& out);                  // --chapellight FILE: traces the light and writes assets/world/chapel_light.pak
void leaves(MeshBuilder& b);                             // the two leaves of the great door, shut (b_stpauls_porch.cpp)
}
