// Getting on the 1 train at 116th Street oneself (src/ride.cpp): what one bumps into on the platforms and in a car, who is carried along by it, and the arms of the turnstiles.
#pragma once
#include "core.h"
struct Bvh; struct Player;
namespace ride {
vec3 step(Player& me, float dt);      // once a frame after train::step and before the walker moves: by how much the car he stands in has carried him; the caller shifts walker, body and picture (Player::shift)
const Bvh* walls(const Bvh* room /* what else is solid there */);      // edge of the platforms with gaps at open doors, the car he is in or stands before; room alone away from the station
bool aboard(); float dark();      // in a car; how dark the picture is while the train is out of sight, 0 to 1
const char* words();      // to be shown meanwhile, or ""
bool use();      // E has been pressed: true if it meant this (to get off while it is dark)
void passes(vec3 feet);      // somebody walks there: the turnstile they are in turns with them. After step(), before the picture
int test(Player& me, void (*frame)(float dt, float ahead, float yaw));      // --ride-test: gets on, rides and gets off on both sides, stands in closing doors; how often that went wrong
}
