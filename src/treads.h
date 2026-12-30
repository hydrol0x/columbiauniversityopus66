// Where the feet of passers-by stand on stairs. Laid over a finished pose, whoever made it (as the arms of gesture.cpp are), so nothing in person.cpp knows of it.
#pragma once
#include "person.h"
struct Bvh;
namespace treads {
struct Feet {      // what is remembered of one person between two pictures
    struct Foot { vec3 at /* where the middle of the shoe stands, or stood last */; float z = 0 /* the floor under it */; bool down = false; vec3 last /* where it will come down */; float lastZ = 0, part = 1, looked = 0; } f[2];
    vec3 was; float phase = 0, stride = 0, drop = 0 /* of the hips, metres */, sinks = 0 /* how fast they do */, much = 0 /* 0: as on level ground */; bool any = false;
};
// p, yaw: where they are, on the smooth height of the map. duty: the share of a stride for which a foot is down, 1 who stands. stairs: there are steps about here
void walk(Feet& s, Bones& b, const Bvh* world, vec3 p, float yaw, const PersonDraw& who, float phase, float duty, bool stairs, float dt, bool fresh);
void sit(Bones& b, const PersonDraw& who, vec3 p, float yaw, vec3 seat, float seatYaw);      // who sits on steps, sits down or gets up: the feet stay two steps down, before the edge of the one between, however small the body
float share(float v);      // of a stride, for which a foot is down at that speed
int asked();      // rays since the last call
}
