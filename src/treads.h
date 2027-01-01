// Where the feet of passers-by stand on stairs. Laid over a finished pose, whoever made it (as the arms of gesture.cpp are), so nothing in person.cpp knows of it.
#pragma once
#include "person.h"
struct Bvh;
namespace treads {
struct Feet {      // what is remembered of one person between two pictures
    struct Foot { vec3 at /* where the middle of the shoe stands, or stood last */; float z = 0 /* the floor under it */; bool down = false; vec3 last /* where it will come down */; float lastZ = 0, part = 1, looked = 0; } f[2];
    vec3 was; float phase = 0, stride = 0, drop = 0 /* of the hips, metres */, sinks = 0 /* how fast they do */, much = 0 /* 0: as on level ground */; bool any = false;
    vec3 came, goal /* the middle of the tread for the foot that comes down next */; float given = 0, lag = 0 /* of the legs' own clock on steps against the one they were given */, pitch = 0 /* less than 0: goes down */; int aim = -1 /* whose foot the goal is */; bool kept = false;
};
// One tread a step: the legs have a clock of their own on a flight, which has each foot over the middle of the next tread when it comes down. Ask it before the pose is made, and give walk() the same. Away from steps it falls back into the one of the level within a few steps
float clock(Feet& s, const Bvh* world, vec3 p, float yaw, float phase, float duty, bool stairs, bool fresh);
// p, yaw: where they are, on the smooth height of the map. duty: the share of a stride for which a foot is down, 1 who stands. stairs: there are steps about here
void walk(Feet& s, Bones& b, const Bvh* world, vec3 p, float yaw, const PersonDraw& who, float phase, float duty, bool stairs, float dt, bool fresh);
// Who stands: shoes stay where they are, wherever hips and heading go; when a foot has come to stand too far from where the pose has it, it is lifted and set there, one after the other. So nobody turns like a figure on a disc, and nobody slides from one pose into the next
struct Planted { struct Foot { vec3 at, from; float yaw = 0, was = 0 /* it had when it was lifted */, t = 1 /* 0 to 1: of its step */, rests = 9 /* seconds since the last one */; } f[2]; float on = 0 /* how much of it */, drop = 0; bool any = false; };
void stay(Planted& s, Bones& b, vec3 p, float yaw, const PersonDraw& who, bool stands, float dt, bool fresh);
void sit(Bones& b, const PersonDraw& who, vec3 p, float yaw, vec3 seat, float seatYaw);      // who sits on steps, sits down or gets up: the feet stay two steps down, before the edge of the one between, however small the body
void lay(Bones& b, const PersonDraw& who, bool held, bool both);      // who sits: a hand that was recorded for other legs and came out in or under a thigh lies on it instead. held: the right one has something in it and stays turned as it is; both: they hold it together
// Two who sit side by side and turn to each other: how much room there is between their heads, with hair, the peak of a cap and headphones, less than none where they meet. So much of it may be given up (0 to 1, in a crowded row up to 1.6: the chest turned less, the back straighter, the head away) that they keep REACH
constexpr float REACH = .25f; struct Sits { PersonIn in; vec3 p; float yaw = 0, side = 0 /* the friend is at their left 1 or right -1 */; }; PersonIn gives(PersonIn in, float side, float much); float between(const PersonDraw& a, const Sits& A, const PersonDraw& b, const Sits& B) /* how much both have to give */;
float share(float v);      // of a stride, for which a foot is down at that speed
int asked();      // rays since the last call
}
