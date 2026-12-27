// What one can take in hand from the wheel (key Q): each thing is one row, made in the file of that thing with add(); docs/PACKAGES.md, "Interactivity", ours.
#pragma once
#include "ring.h"
namespace things {
enum Sign { HANDS, DRONE, BOARD, POGO, WASHER, SLED, SNOWBALL, CHALK, OWL, UMBRELLA, COFFEE, SIGNS }; void draw(ring::Pen& p, Sign s);      // their small pictures
int wheel();                                      // the wheel of the things
}
