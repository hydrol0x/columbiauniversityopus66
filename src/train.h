// The 1 train at 116th Street: what a car is made of (built with the station, src/in_subway.cpp) and where the trains are at this moment. They come and go by a clock of their own, one on each side.
#pragma once
#include "core.h"
#include <string>
namespace inside { struct Kit; }
namespace train {
struct Now { float y = 0 /* how far the train is from where it stops, metres, in the way it goes (below 0: still to come) */, v = 0 /* metres a second */, door = 0 /* 0 shut .. 1 open */; bool here = false /* any of it between the ends of the tunnel */; };
constexpr int POLES = 8; inline vec2 pole(int n) { return {n & 1 ? .30f : -.30f, -5.6f + 1.6f * float(n)}; }      // where the poles of a car stand, from its middle; the same for a car that is turned round
Now now(int side /* +1 uptown, the eastern track; -1 downtown */); void step(float dt); void sync(double seconds) /* online: true seconds since 1970 by the server, so that everybody sees the same train and the same people waiting for it */; double clock() /* seconds since some moment; a round of the trains is 105 of them, and the downtown train comes 55 later: now() */; inline bool below(vec3 p) { return std::fabs(p.x + 142) < 14 && p.y > -230 && p.y < -40 && p.z < 37.2f; } /* is one on its platforms (the street lies higher) */ void set(float seconds /* where in its round the uptown train is; tests */);
void cars(inside::Kit& k, float xc /* the middle of the station */, float track /* from there to the middle of a local track */, float platform /* height */, float front, float back /* the ends of a standing train: north, south */);
bool moved(const std::string& thing, vec3& p, float xc = -142.f);      // the place of a part of a train at this moment; false: it is not to be seen
bool part(const std::string& thing);
constexpr float TILLS[3] = {8.02f, 7.30f, 6.58f}, FARE = -74.3f, HALLZ = 33.70f + 17 * .182f; /* the turnstiles from the middle track, the line they stand on, their floor */ constexpr int GATES = 6, TURNS = 12; void rest(); int gate(vec3 feet) /* between which turnstiles somebody is just going through, -1: none */; float turn(int gate, float y) /* its arms go round with them: 0 .. 1, a third of a round; the lane says where they are and nothing is remembered */;
float loud(vec3 ear, float& how /* 0 rolling .. 1 braking */);      // for the sound
}
