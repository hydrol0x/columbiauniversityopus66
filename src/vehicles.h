// What the parked rows (area_vehicles.cpp) and the traffic (area_traffic.cpp) share.
#pragma once
#include "roads.h"
enum { LIGHTS = 1, BRAKE = 2, DUSK = 4 /* only in the evening */, NOON = 8 /* only by day */, MOVES = 16 /* driven by area_traffic.cpp */, LEFT = 32, RIGHT = 64 /* turn signals, while they are lit */ };      // switches of one vehicle, read by the shaders (Inst::ex[0])
// ex[1], ex[2]: metres driven since the last picture x 65535; ex[3]: turn of the wheels, 256 for a full one; c[3]: steering, 128 straight on, 127 steps for .6 rad to either side
enum { SEDAN, SUV, HATCH, CAB, VAN, SHUTTLE, BUS, SUVL, TRUCK, FOOD, KITCHEN, SEDANB /* ten years old and more */, SUVB, MINIVAN, PICKUP, REFUSE, VANLOW /* the older kind with a low roof */, COACH, SCHOOL, EBIKE /* with somebody on it: area_riders.cpp */, KINDS };
struct Kind { const char* n; float hl, hw, wf, wr, R; };      // model, half length and width, places of the axles, radius of the wheels
extern const Kind KIND_OF[KINDS]; int kindThere(int k);          // k, or what stands in for it when there is no such model
struct Spot { vec2 p, d; float hl; }; extern std::vector<Spot> parkedAt;
float kerbAt(vec2 c, vec2 n, float far = 17); bool roadAt(vec2 p); Tint tintOf(int k, Rng& g);
bool laneAt(const Rd& r, vec2 c, vec2 d, int lane, float& x, float other = 1e9f);      // middle of that lane, metres to the right of the street's middle; lanes count from the middle outward
const vec2 MORE_SIGNALS[] = {{-151.5f, -591.9f}, {-132.9f, -591.8f}, {134.5f, 727.f}};      // junctions with lights that the survey has none for: Broadway at 110th, Amsterdam at 125th
struct Clear { float x0, y0, x1, y1; }; const Clear KEEP_CLEAR[] = {{-206, -104.5f, -168, -92}, {175, -352, 193, -344} /* the emergency entrance on 113th Street */, {137, -481.2f, 143.5f, -467.9f}, {137, -565.9f, 143.5f, -555.1f} /* across the drives of the cathedral close */};      // no parked cars whose middle lies within: docks of the hire bicycles on 116th Street west of Broadway, north side (area_clutter.cpp)
void trafficBuild(World& w); void trafficTrack(World& w, const std::vector<vec2>& p, float v, float gap, bool street, uint64_t seed);      // a way of its own (the parkway), with a car about every `gap` metres
