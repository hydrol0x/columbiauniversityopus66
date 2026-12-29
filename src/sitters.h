// People who sit at the tables of a room: who, when and on which chair comes from the clock that all share and from the place of the chair, so that nothing is sent and everybody sees the same ones. The player goes first: a chair that somebody has, has asked for
// or walks to is never given away, and nobody comes or goes where the player could see it. docs/PASSERSBY.md
#pragma once
#include <functional>
#include "people.h"
struct PersonDraw; struct Camera;
namespace sitters {
void step(double utc, float hour, float day /* of the year, as Moment::day */, const Camera& shown, const std::function<bool(vec3)>& kept /* a player has that seat, or is on the way to it */, bool on, bool now = false /* for pictures: all of it at once */);
void draw(double t, float dt, const Camera& c, vec3 sun /* the way to it; {0, 0, 0}: it does not shine */, std::vector<PersonDraw>& to);
bool due(vec3 seat);      // somebody sits there, or should by the clock, whether this device draws them or not: no seat for a player
int dues(int& all);      // in the room of the last step(): so many chairs at tables are kept, of so many
float fill(const std::string& house, const std::string& room, float hour, float day);      // which share of its chairs is taken
std::string said(), who();
extern int most;      // so many are drawn at most, -1: as the tier has it
}
