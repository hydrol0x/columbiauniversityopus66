// The flight of a racing quadcopter with 5 inch blades, by itself: four motors, each with its own speed; a battery that gives way under load; the air each rotor meets; the controller that keeps the turning rates; what happens when it touches something.
// No renderer and no player in here (src/drone.cpp flies it). How it is worked out: docs/TECHNICAL.md, "Drone". Axes of the body: x ahead, y left, z up; its origin is the centre of mass.
#pragma once
#include "bvh.h"
#include "gear.h"
#include <functional>
namespace quad {
constexpr float MASS = .68f, G = 9.81f, H = 1 / 480.f, ARM = .0795f /* a motor stands so far ahead or behind and so far to the side */, MOST = 50.f /* N, what the four give together in still air once the battery has given way */;
struct Rotor { float n = 0 /* rad/s */, amps = 0, dirt = 0 /* how much of its own old wash it is breathing */, swirl = 0, push = 0 /* N */, duty = 0; };
struct Body { gear::Turn t; vec3 p, v, w /* turning, rad/s, in its own axes */; Rotor r[4] /* ahead right, behind right, ahead left, behind left */; vec3 sum /* the controller's patience */, last; float used = 0 /* mAh */, volts = 25.2f, amps = 0, dirt = 0, hit = 0 /* m/s of the hardest knock of this step */; bool touches = false; };
struct Want { vec3 rate /* rad/s */; float lift = 0 /* N, along its own z */; bool exact = true /* whoever flies makes up for a weak battery and for the air that rushes through the blades; false: the stick is the stick */, off = false; int turtle = 0 /* lying on its back: -1, 1 the motors of one side run backwards */; };
float open(float used);                         // volts of the resting battery of six cells after so many mAh
void step(Body& b, const Want& want, vec3 wind, float above /* the ground, m */, uint32_t& seed);      // forces for H
void move(Body& b, const Bvh& world);           // and where that takes it, with whatever stands in the way
}
