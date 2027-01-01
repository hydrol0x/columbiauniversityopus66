#pragma once
#include "core.h"
#include <cstdint>
#include <vector>
// What flies or rolls beside its owner (docs/ONLINE.md, "What is out"): drone, skateboard, pogo stick, bicycle. Whoever builds one says every picture where it is, and gets those of the others smoothed; the messages between are made here.
namespace out {
enum Kind : uint8_t { NOTHING, DRONE, SKATEBOARD, POGO, BICYCLE };      // up to 15; the server passes on what it does not know
struct Thing { uint8_t kind = NOTHING, state = 0 /* the kind's own: lamps, a jump, who rides it */; vec3 at; float yaw = 0, pitch = 0, roll = 0 /* radians; nose up, right side down */, speed = 0 /* m/s, 0 to 25.5 */; };
void mine(const Thing& t);                               // every picture while it is out. Sent ten times a second while it moves, every two seconds while it stands
void away();                                             // taken up again
struct Theirs { int id; Thing t; };
void behind(float seconds);                              // how old the people are who are shown: what they ride has to be as old
void step(double now, float dt);                         // once a picture (use::step does it)
const std::vector<Theirs>& others();                     // of this picture, a fifth of a second behind what they said; what is not heard of for six seconds is gone
void heard(const uint8_t* d, int n); void gone(int id); void forget();      // the net
int test();                                              // part of USETEST=1
}
