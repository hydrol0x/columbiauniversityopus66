// A pressure washer to carry about: a lance with its motor and battery in the handle and a bottle of water under it. Fire (left mouse button) sends out a flat fan of water that washes stone, brick and concrete clean where it goes; the wet dries again, the clean strip stays.
#pragma once
#include "gear.h"
struct Camera;
namespace washer {
int model(); void begin(); bool on(); void start(); void end();
void step(Player& me, const Camera& view, bool fire, float dt);      // after the walker has moved and the camera has been set
void show(); void place(vec3 p, gear::Turn t, bool water = false);
int test();
}
