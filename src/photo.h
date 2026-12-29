// A photograph with one's own telephone, also of oneself with a friend (docs/INTERACT.md, 24). 0 takes it out and puts it away, C turns it round, E or the left button takes the picture. The others see the arm and the telephone (gesture::PHOTO, SELFIE);
// the picture stays on one's own device, without names, letters or anything else that is not there to be seen.
#pragma once
#include "person.h"
#include "player.h"
#include <string>
#include <vector>
namespace photo {
enum What : int { TOGGLE, TURN, SHOOT };
void ask(int what);                       // a key, a button of the page, a finger
void step(Player& me, bool able, float dt);      // able: on foot or seated, no window open
bool ready() /* one looks at its screen */; bool out(); bool turned();                // is it in the hand; does it look back at its owner
uint8_t pose();                           // for use::step: what the arm does, 0 nothing
bool sees(Camera& c, const Player& me, const PersonDraw* body, float shape /* breadth of the picture over its height */, float dt);      // the picture is the telephone's: c becomes its eye. body: as it was drawn last
Walker eyes(const Walker& w);              // the player as he is, but he looks into the lens that looks back at him
void take(int W, int H, unsigned framebuffer);      // after the picture, before the letters over it
float dark(float dt);                     // 1 while the shutter is shut
float hint();                             // how much of the line with its keys is there
std::string news();                       // once: what to tell the player
int state();                              // for the page: 0 away, 1 looks ahead, 2 looks back
bool line(const std::string& l);           // "photo out|turn|shoot" in scripts of --film
int taken(); const std::string& last();   // for tests: how many, and the last one as a JPEG
}
