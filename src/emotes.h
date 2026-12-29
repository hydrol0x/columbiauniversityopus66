#pragma once
#include <cstdint>
#include <string>
// The wheel of gestures (ring.h): hold G, or the button at the top right of the page. Its nine fields, each with a small picture, always in the same places; the number of a field is its place from the top, clockwise.
namespace emotes {
void begin();            // the fields; once
int wheel();             // its number in ring.h
uint8_t taken();         // gesture::Pose of the field that was just taken, else 0
int test();              // part of USETEST=1
bool line(const std::string& l);      // "wheel FIELD" in lists for --shots and --film: for pictures of it; "wheel off"
}
