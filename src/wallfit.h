// Small things that are screwed to walls and ceilings: louvres with folded blades, floodlights on a yoke, card readers, switch boxes, hose connections, cover plates, the slim posts of door openers. Each is an instanced part
// with levels of detail, seen from outside like every wall: x to the right, y into the wall, z up; p is a point on the face of the wall.
#pragma once
#include "campus.h"
namespace wf {
void louvre(World& w, vec3 p /* middle of its foot */, float yaw, float W, float H, float pitch, float deep, Tint t, int bays = 1, float frame = .05f, bool wall = false /* dust has run down the wall below it */);
void flood(World& w, vec3 p, float yaw, Tint t);                                      // a small floodlight on a knuckle, tilted down
void can(World& w, vec3 p /* on the ceiling */, float yaw, float tilt, Tint t);       // a cylinder on a yoke under a canopy, the lamp sunk in it, its cable above; tilt towards -y of yaw
void box(World& w, vec3 p /* its middle */, float yaw, float W, float H, float D, Tint t, float down = 0, float up = 0 /* lengths of pipe */, bool lock = true);
void reader(World& w, vec3 p, float yaw);                                             // slim card reader
void hose(World& w, vec3 p /* between the two caps */, float yaw, Tint plate, Tint caps, const char* head, const char* line, bool sign = true);
void pack(World& w, vec3 p /* middle of its foot */, float yaw, bool on, Tint t);     // a cast wall lamp with a prism of ribbed glass before it
void bulkhead(World& w, vec3 p /* its middle */, float yaw, float W, float H, Tint t);      // a flat oblong lamp: ring, rounded lens
void cover(World& w, vec3 p /* its middle */, float yaw, float W, float H, Tint t);   // blank steel plate over a box in the wall
void post(World& w, vec3 p, float yaw, bool button);                                  // black post before a door: reader and, on the same side, the round button
}
