// What somebody does who sits at a table (inside::Chair) and holds nothing: rests the arms there, writes, types, chin on the hand. From the number, the seat and the clock, so nothing of it is sent.
// The arms are in gesture::apply, the reader's hands too; here is who does what, and the things that lie before them.
#pragma once
#include "gear.h"
struct PersonDraw;
namespace desk {
enum Way : uint8_t { REST /* from one way to another by this one */, WORK /* writes or types */, CHIN, WAYS }; enum Thing : uint8_t { NOTHING, NOTES, LAPTOP };
struct Work { long beat = -1; uint8_t way = REST, thing = NOTHING; bool dealt = false, left = false /* the hand under the chin: the right one, but for who holds a pen in it */; float on = 0 /* 0 to 1: how much of the way */, out = 0 /* the thing has come onto the table and is open */; };
void step(Work& w, int id, vec3 seat, double t, float dt, bool hands /* both are free */, uint8_t thing /* what lies before them: a player has only what they chose, nothing yet */, int build /* 0, 5, 6, 7: no chin on the left hand, for beside that fist skin comes through the pullover */);
uint8_t lot(int id, vec3 seat);      // for other people: pad, laptop or nothing
vec3 tip(float time, float own);      // the pen: ahead of the middle of the page, to the left, up; metres
void lay(const Work& w, uint32_t who, vec3 edge /* the middle of the edge before them */, float yaw, float time);      // it lies there in this picture
void show();      // after gear::gGear has been emptied
void give(int id, uint8_t thing); uint8_t has(int id);      // what a player has chosen to have before them; nothing until they do
}
