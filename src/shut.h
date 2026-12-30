#pragma once
#include "world.h"
struct Ark;
// Models that nobody bumps into but that close the view: columns, windows in their holes, panes, shades. The camera behind the walker stops before them (Player::look): each has a box that stretches with its copies
namespace shut {
void make(const World& w);                                    // where the meshes are: which of them do, found by rays through them; railings, hoops and grilles do not
void ark(Ark& a);                                             // into the cooked world and out of it
void round(const World& w, vec3 feet, vec3 head);             // once for each place of the camera: those near by, as they stand now
float before(vec3 a, vec3 e, float most, bool slim = false);     // how far one sees along a ray before one of them; slim: narrow ones count too
bool in(vec3 p);                                              // does this place lie in one that the head is not in?
extern bool off; void shutWorld(const World* w); void tell(vec3 a, vec3 e, float most);
}
