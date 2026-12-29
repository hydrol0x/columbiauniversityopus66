// Who waits for the 1 train at 116th Street, gets out of it and rides on (src/platform.cpp).
#pragma once
#include <vector>
struct Camera; struct Moment; struct PersonDraw; struct vec3;
void platformDraw(const Camera& cam, vec3 feet /* of the player: one makes room */, const Moment& m, int level /* People::OFF, FEW, FILMED */, bool still, std::vector<PersonDraw>& to);
int platformTest();      // --platform-test: does anybody walk through somebody else, or jump
