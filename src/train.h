// The 1 train at 116th Street: what a car is made of (built with the station, src/in_subway.cpp) and where the trains are at this moment. They come and go by a clock of their own, one on each side.
#pragma once
#include "core.h"
#include <string>
namespace inside { struct Kit; }
namespace train {
struct Now { float y = 0 /* how far the train is from where it stops, metres, in the way it goes (below 0: still to come) */, v = 0 /* metres a second */, door = 0 /* 0 shut .. 1 open */; bool here = false /* any of it between the ends of the tunnel */; };
Now now(int side /* +1 uptown, the eastern track; -1 downtown */); void step(float dt); void sync(double seconds) /* online: true seconds since 1970 by the server, so that everybody sees the same train and the same people waiting for it */; double clock() /* seconds since some moment; a round of the trains is 105 of them, and the downtown train comes 55 later: now() */; inline bool below(vec3 p) { return std::fabs(p.x + 142) < 14 && p.y > -230 && p.y < -40 && p.z < 37.2f; } /* is one on its platforms (the street lies higher) */ void set(float seconds /* where in its round the uptown train is; tests */);
void cars(inside::Kit& k, float xc /* the middle of the station */, float track /* from there to the middle of a local track */, float platform /* height */, float front, float back /* the ends of a standing train: north, south */);
bool moved(const std::string& thing, vec3& p, float xc = -142.f);      // the place of a part of a train at this moment; false: it is not to be seen
bool part(const std::string& thing);
float loud(vec3 ear, float& how /* 0 rolling .. 1 braking */);      // for the sound
}
