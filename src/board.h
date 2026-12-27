// The skateboard (the owner's wish): from the wheel (key Q). W pushes off, S drags a foot, A and D lean into a turn, Space held bends the knees and let go jumps (with Shift the board flips under one), A and D in the air turn round, E gets off.
#pragma once
#include "gear.h"
struct Player;
namespace board {
struct Keys { float ahead = 0, aside = 0; bool jump = false, flip = false; };
void begin(); bool on(); void start(Player& me, float yaw); void end();
float step(Player& me, const Keys& k, float yaw, float pitch, float dt);      // moves the walker with it; how far the board has turned, radians: the view turns along
void show(); int model(); void place(vec3 p, gear::Turn t);
float speed(); int test();
}
