// Traffic: vehicles that drive (area_traffic.cpp). World metres, time in seconds; everything stands still while trafficStep is not called (stills).
#pragma once
#include "world.h"
struct Moving { vec3 p; vec2 d; float v, hl, hw; int kind; bool brake; int id = 0 /* stays with the vehicle; it may leave the model and come in again elsewhere */; float a = 0 /* m/s2 along the way, braking below zero */; int doors = 0 /* goes up by one each time a bus opens its doors and again when it shuts them (odd: open) */; };      // middle on the ground, heading, metres a second, half length, half width, kind (vehicles.h)
const std::vector<Moving>& movingCars(); std::vector<Moving> shadowMovers(vec3 eye, float far, size_t most);      // the second: the nearest ones that are not standing
const std::vector<Moving>& trafficNow();      // the same, also in a picture for which no time passes
struct PersonDraw; void ridersDraw(vec3 eye, float warmth, bool wet, bool still, std::vector<PersonDraw>& to);      // who sits on the delivery bicycles, src/area_riders.cpp
struct CarLamp { vec3 p, d, c; float lm, half; int kind; };      // place (middle of the pair), direction (unit, the low beam points 1.2 degrees down; of a bus the way it heads), colour (linear, brightest channel 1), lumens of both together, how far each stands from the middle, 0 head 1 tail 2 inside of a bus
std::vector<CarLamp> carLamps(vec3 eye, size_t most = 16);      // of the vehicles that drive, those that matter most to somebody at eye, most important first; brightness is that of the night: scale it with LAMPS
int walkSign(vec2 crossing, vec2 dir);        // for someone who walks along dir over this crossing. 0 do not walk, 1 flashing: finish crossing, 2 walk; crossings without lights give 2
float walkLeft(vec2 crossing, vec2 dir);      // seconds until it is 0
float walkWait(vec2 crossing, vec2 dir, float need, double utc);      // seconds from that time of the shared clock (trafficLights) until it is 2 and stays so for `need` seconds; below 0: no lights there
extern bool (*peopleNear)(vec2 p, float r);   // set by whoever moves people: cars stop for them. null: nobody
void trafficSame(); /* a test */ void trafficStep(World& w, float dt, vec3 eye, bool walker = true);      // once a frame, before the picture is drawn; walker: somebody stands at eye, for whom cars stop
void trafficRest(World& w);       // instead of trafficStep while the game is held
void trafficAgain(World& w);      // all vehicles and lights as at the first call: for pictures that are compared
void trafficPush(vec2& p, float r, float z);  // moves a circle at height z out of the vehicles that drive
double trafficTime(); void trafficLights(double utc);      // the signals go by this clock from now on, the same for everybody online; not called: by their own, as natively

