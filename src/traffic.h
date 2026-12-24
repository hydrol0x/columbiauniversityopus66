// Traffic: vehicles that drive (area_traffic.cpp). World metres, time in seconds; everything stands still while trafficStep is not called (stills).
#pragma once
#include "world.h"
struct Moving { vec3 p; vec2 d; float v, hl, hw; int kind; bool brake; int id = 0 /* stays with the vehicle; it may leave the model and come in again elsewhere */; float a = 0 /* m/s2 along the way, braking below zero */; int doors = 0 /* goes up by one each time a bus opens its doors and again when it shuts them (odd: open) */; };      // middle on the ground, heading, metres a second, half length, half width, kind (vehicles.h)
const std::vector<Moving>& movingCars(); std::vector<Moving> shadowMovers(vec3 eye, float far, size_t most);      // the second: the nearest ones that are not standing
int walkSign(vec2 crossing, vec2 dir);        // for someone who walks along dir over this crossing. 0 do not walk, 1 flashing: finish crossing, 2 walk; crossings without lights give 2
float walkLeft(vec2 crossing, vec2 dir);      // seconds until it is 0
extern bool (*peopleNear)(vec2 p, float r);   // set by whoever moves people: cars stop for them. null: nobody
void trafficStep(World& w, float dt, vec3 eye, bool walker = true);      // once a frame, before the picture is drawn; walker: somebody stands at eye, for whom cars stop
void trafficPush(vec2& p, float r, float z);  // moves a circle at height z out of the vehicles that drive
double trafficTime();
