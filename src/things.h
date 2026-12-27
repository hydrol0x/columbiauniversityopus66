// What one can take in hand from the wheel (key Q): each thing is one row, made in the file of that thing with add(); docs/PACKAGES.md, "Interactivity", ours.
#pragma once
#include "ring.h"
namespace gear { struct Turn; }
namespace things {
enum Sign { HANDS, DRONE, BOARD, POGO, WASHER, SLED, SNOWBALL, CHALK, OWL, UMBRELLA, COFFEE, SIGNS }; void draw(ring::Pen& p, Sign s);      // their small pictures
int wheel();                                      // the wheel of the things
struct Pose { float yaw, pitch, roll; }; Pose pose(const gear::Turn& t);      // the angles from which gear::facing makes this turn
void online(float dt); int testOnline();          // src/gearnet.cpp: what the others see of ours, and we of theirs
}
