// Who waits for the 1 train at 116th Street, gets out of it and rides on (src/platform.cpp).
#pragma once
#include <functional>
#include <memory>
#include <vector>
#include "core.h"
struct Camera; struct Moment; struct PersonDraw;
using PlatformSky = std::function<Moment(double)>;      // day, hour and weather at a second of the station's clock (train::clock)
void platformDraw(const Camera& cam, vec3 feet /* of the player: one makes room */, const PlatformSky& sky, int level /* People::OFF, FEW, FILMED */, bool still, std::vector<PersonDraw>& to);
// Between the last step and the street: the passengers go on up there as passers-by (timetable.h), and these come down as passengers. The same number is the same person.
struct Passenger { uint32_t id; double when; /* on the last step, by the station's clock */ vec3 at; bool up, light; /* without a bag */ float pace, warm; bool wet; };
std::vector<Passenger> platformLeaves(long train, int side, int level, const PlatformSky& sky); constexpr float PLATFORM_ROUND = 105;
struct Bones; struct Carry { std::shared_ptr<Bones> pose /* the last one before the change; then what the new one lacks of it */; bool first = true; float left = 0; void give(const Bones& b); void on(Bones& now, float dt); /* the difference goes within half a second: nobody changes their step in one picture */ };
struct Handed { vec3 at; float yaw, phase, late /* seconds: they catch up on the way */; int face; Carry carry; };
void platformAbove(uint32_t id, bool is);      // somebody walks up there under this number, or not any more: nobody is there twice
void platformTake(uint32_t id, const Handed& h);      // from the street: goes on below from there, in the same step
bool platformGives(uint32_t id, Handed& h);      // was drawn below in the last picture, and how
bool platformNear(vec3 eye);      // from there those on the stairs are drawn
bool platformHas(uint32_t id);      // does this device draw that passenger at all?
void platformShown(std::vector<uint32_t>& ids);      // for tests: who they were in the last picture
int platformTest();      // --platform-test: does anybody walk through somebody else, or jump
