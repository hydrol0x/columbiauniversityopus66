// The sled (the owner's wish): from the wheel (key Q), where snow lies. It slides down by itself; W pushes with the hands, S digs the heels in, A and D steer with the feet, E gets off. Its runners leave two grooves in the snow (prints.h).
#pragma once
#include "gear.h"
struct Player;
namespace sled {
struct Keys { float ahead = 0, aside = 0; };
void begin(); bool on(); bool start(Player& me, float yaw); void end();      // start: false, and nothing happens, where no snow lies
float step(Player& me, const Keys& k, float yaw, float pitch, float dt);      // moves the walker with it; how far the sled has turned, radians
void show(); int model(); void place(vec3 p, gear::Turn t);
float speed(); int test();
}
