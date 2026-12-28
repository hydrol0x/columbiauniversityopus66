// The FPV drone (the owner's wish): a small racing quadcopter that one takes from the wheel (key Q). While it flies one stands still with the goggles on and sees what its camera sees; E takes it up again. docs/PACKAGES.md, "Interactivity".
#pragma once
#include "gear.h"
#include "panel.h"
struct Player; struct Camera; struct World;
namespace drone {
struct Stick { float thrust = 0 /* -1 down .. 1 up */, yaw = 0 /* left */, ahead = 0, aside = 0 /* right */; bool fast = false, flip = false; float look = 0 /* the nose up, by a stick */; };      // -1..1 each
struct Craft { gear::Turn t; vec3 p, v, w /* turning, radians a second, in its own axes */; float motor[4] = {}, power = 0, tilt = .35f /* the camera's, up */; bool down = false /* lies there with its motors off */; float since = 0; };
void begin();                                             // its row in the wheel, its rows in the menu
int picture(); void picture(int k);                        // 0 action camera, 1 analog goggles, 2 film, 3 clean
bool out(); bool free(); void start(const Player& me, float yaw, int kind); void end();      // out: it is in the air or lies somewhere, and one looks through it
void turn(float dx, float dy);                            // the mouse, radians
void step(const Player& me, const Stick& s, bool lift /* E: set it on its feet again, or take it up */, float dt);      // flies in steps of 1/480 s
void look(Camera& c); void trouble(float& shake, float& weak, bool& still, float dt);      // how much its camera trembles, how weak the radio is, whether no new picture arrives at all
 const Craft& craft();
void show();                                              // puts it into gear::gGear
void draw(std::vector<float>& v, int w, int h, panel::Text text);      // the display over its picture
int model(); void place(vec3 p, gear::Turn t, float spin);       // one that stands there, for pictures
int test();                                               // hovers, climbs, falls, bounces: how many failed
}
