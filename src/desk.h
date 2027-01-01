// What somebody does who sits at a table (inside::Chair) and holds nothing: rests the arms there, writes, types, chin on the hand. From the number, the seat and the clock, so nothing of it is sent.
// The arms are in gesture::apply, the reader's hands too; here is who does what, and the things that lie before them.
#pragma once
#include "gear.h"
struct PersonDraw;
namespace desk {
enum Way : uint8_t { REST /* from one way to another by this one */, WORK /* writes or types */, CHIN, WAYS }; enum Thing : uint8_t { NOTHING, NOTES, LAPTOP, MEAL /* a tray with a plate, a fork and a cup; WORK is to eat then */, BREAD /* the same with a sandwich in both hands */, THINGS };
struct Work { long beat = -1; uint8_t way = REST, thing = NOTHING; bool dealt = false, left = false /* the hand under the chin: the right one, but for who holds a pen in it */; mutable bool held = false; mutable vec3 tool, toolUp, toolTop, cup, cupUp; /* where fork or sandwich and the cup are, in the world: gesture::apply says it, lay() shows it */ mutable gear::Frame was[3]; mutable bool moved = false; /* in the last picture */ float on = 0 /* 0 to 1: how much of the way */, out = 0 /* the thing has come onto the table and is open */; };
void step(Work& w, int id, vec3 seat, double t, float dt, bool hands /* both are free */, uint8_t thing /* what lies before them: a player has only what they chose, nothing yet */, int build /* 0, 5, 6, 7: no chin on the left hand, for beside that fist skin comes through the pullover */);
uint8_t lot(int id, vec3 seat);      // for other people: pad, laptop or nothing
inline bool eats(uint8_t thing) { return thing >= MEAL; }
uint8_t food(int id, vec3 seat);      // for other people in a dining hall: MEAL or BREAD
struct Meal { float gather = 0 /* over the plate */, up = 0 /* fork or sandwich, 0 to 1 at the mouth */, grasp = 0 /* the left hand is at the cup */, cup = 0 /* that is up */, sip = 0 /* and tilted */, jaw = 0 /* for Lips: opens for the bite, then chews */; bool full = false /* something is on the fork */; vec2 spot /* of the plate */; };
Meal meal(float time, float own);      // each in a rhythm of their own: a bite, now and then a sip, sometimes neither
float jaw(uint32_t who);      // of whom lay() has been called for in this picture: for whoever moves the lips
struct Pen { vec3 tip, up; }; Pen penAt(float time, float own, float on);      // the pen in the axes of the pad: up to HELD of the way it lies beside it and the hand comes for it, then they go to the paper together
constexpr float HELD = .42f; float taken(float on);      // 0 lies, 1 writes
vec3 tip(float time, float own);      // the pen: ahead of the middle of the page, to the left, up; metres
void dark(uint32_t who);      // after lay(): no sun comes there
void lay(const Work& w, uint32_t who, vec3 edge /* the middle of the edge before them */, float yaw, float time);      // it lies there in this picture
void carry(const Work& w, uint32_t who, uint8_t thing, vec3 at, float yaw);      // MEAL or BREAD on its tray in somebody's hands; w only for what it remembers
void show();      // after gear::gGear has been emptied
void give(int id, uint8_t thing); uint8_t has(int id);      // what a player has chosen to have before them; nothing until they do
}
