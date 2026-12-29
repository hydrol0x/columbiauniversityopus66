// What people do with their arms: wave, point, clap, call somebody, a high five, a hand on a door or a plate, leaning back on the steps. Laid over a pose that is finished (Bones, person.h), whoever made it: the walk,
// the clips of standing and sitting go on beneath it, and nothing in person.cpp knows of it. All in the space of the person: x ahead, y left, z up, metres of somebody of 1.75 m, as Bones are.
#pragma once
#include "person.h"
#include "player.h"
#include "desk.h"
namespace stances { struct Stance; }
namespace gesture {
enum Pose : uint8_t { NONE, WAVE, POINT, CLAP, COME, OFFER /* a hand held up for a high five */, STEPS /* sits on a step, not on a bench */, BACK /* there, leaning back on the elbows */, THUMB, SHRUG, CHEER, BOW, PHOTO /* holds a telephone before the eyes */, SELFIE /* and at arm's length, looking back */, POSES }; constexpr float SIPS = 2.1f; constexpr uint8_t SIP = 15 /* there too: drinks from what it holds */, OPENS = 14 /* in the byte of the hands only: has just set a door going (inside::opens) */; inline bool seated(uint8_t p) { return p == STEPS || p == BACK; }      // the lower half of the byte for hands and pose in docs/ONLINE.md; the upper half is what the hand holds, nothing yet
constexpr float MEET = .66f;      // seconds from the word of the server until two palms meet
struct Reach { vec3 at; vec3 way{0, 0, 1} /* where the fingers point */, palm{1, 0, 0} /* where the palm looks */; float grip = .12f /* 0 open .. 1 fist */; bool on = false, keeps = false /* with what is carried in that hand: a cup into a bin */; };      // a hand that goes to a place in the world: a door, a plate
struct Arms {      // what is kept of one person from picture to picture
    uint8_t pose = NONE; float t = 0 /* seconds in it */, up[2] = {0, 0} /* 0 hangs .. 1 there: left, right */; float turn = 0, tilt = 0 /* of the chest, radians, for what is behind or far */; float beat = 0; vec3 last[2] /* wrist against the shoulder */, dir[2], palm[2], pole[2]; float grip[2] = {.12f, .12f}, index[2] = {.12f, .12f}, thumb[2] = {-1, -1}, hips = 0 /* bent forward there */; float met = -1 /* seconds since two hands have found each other, -1: none */; vec3 mate /* where the palms meet, in the world */;
    float seat = 0 /* 1: sits on steps */, back = 0 /* leans back */, press = 0; bool gone = false /* has let go of what it reached for */; int claps = 0; float brolly = 0 /* 0 none .. 1 held up */, read = 0 /* the head is over a book */; uint8_t carried = 0; int doing[2] = {0, 0} /* what this hand is at */; float turns[2] = {0, 0} /* 1 .. 0: it goes over from that to something else */; vec3 from[2][4]; float held[2][3] = {}, rig[2] = {0, 0}; Bones was; bool fresh = true, any = false; float height = 1, broad = 1;
};
enum Carry : uint8_t { EMPTY, BROLLY, CUP }; struct In { uint8_t carry = EMPTY; float sip = -1 /* seconds since the cup began to rise */; /* in the right hand; what else the right one does the left one does then, and what needs both is done without it */ uint8_t pose = NONE, seat = NONE /* STEPS or BACK */; bool first = false /* through one's own eyes */; float view = 0, pitch = 0 /* where they look: against the heading, radians */; float sit = 0; Steps on /* the flight they sit on, in metres of the world */; const Reach* reach = nullptr; bool tray = false /* carries one before them, desk::carry() */; bool desk = false, reads = false /* a book lies there */; const desk::Work* work = nullptr /* or what they do there (desk.h) */; vec3 edge /* sits at a table: the middle of its edge before them, in the world */; float time = 0; float dt = 0; uint32_t who = 0; const stances::Stance* way = nullptr /* of sitting on a step (stand.h) */; };
void start(Arms& a, uint8_t pose);                       // begins it, also again
void meet(Arms& a, vec3 palms);                          // a high five: the palms are to meet there in MEET seconds
void blend(Bones& b, const Bones& to, int build, float k);   // from one pose into another, every bone turned on its own arc
float leaning(const Arms& a);                            // 0..1
bool busy(const Arms& a);                                // is there anything to be seen of it?
int apply(Arms& a, PersonDraw& d, const In& in);         // changes d.now, and d.before to what was shown last. Returns 1 in the picture in which two palms come together (a clap, a high five), else 0
float lasts(uint8_t pose);                               // seconds that a tap of the key gives
vec3 hand(const PersonDraw& d, int right);               // the middle of the palm in the world, as it is drawn
vec3 shoulder(const PersonDraw& d, int right);
vec3 trayAt(const PersonDraw& d);                         // the middle of a tray that is carried
uint8_t shows(const Arms& a);                            // which of the things carried (Carry) is to be seen in the right hand now
vec3 palmsMeet(const PersonDraw& a, const PersonDraw& b);      // where the right hands of two people come together
bool line(const std::string& l, std::vector<PersonDraw>& people);      // "gesture NAME SECONDS [VIEW PITCH]" in lists of --shots: for the last person of the list, as it is after so long
int test();                                              // GESTURETEST=1: reach, bones that keep their length, nothing that jumps; how many failed
}
