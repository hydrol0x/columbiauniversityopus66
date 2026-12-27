// The pogo stick (the owner's wish): from the wheel (key Q). It hops by itself; W A S D lean it, so one hops that way, Space held while it is pressed down makes the next hop high, S alone slows, E gets off.
#pragma once
#include "gear.h"
struct Player;
namespace pogo {
struct Keys { float ahead = 0, aside = 0; bool high = false; };
void begin(); bool on(); void start(Player& me, float yaw); void end(); void step(Player& me, const Keys& k, float yaw, float pitch, float dt); void show(); int model(); void place(vec3 p, gear::Turn t); int test();
}
