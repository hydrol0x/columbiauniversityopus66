// Snowballs (from the wheel, key Q, where snow lies): the left mouse button held winds up, let go it flies; it bursts where it lands. The next one is taken up from the snow at one's feet.
#pragma once
#include "gear.h"
struct Camera;
namespace snowball {
int model(); void begin(); bool on(); bool start(); void end();      // start: false where no snow lies
void step(Player& me, const Camera& view, bool fire, float dt);      // after the walker has moved and the camera has been set
void show(); int test();
}
