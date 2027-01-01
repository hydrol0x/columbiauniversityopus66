// How much the picture may cost, for the player to choose in the menu (Graphics, Quality), natively. "High" is the picture as it always was; the lower ones leave out what hold.cpp leaves out in a browser that cannot keep up, and
// draw fewer pixels. All of it changes while one plays without making a program anew (a full remake() broke one laptop); only textures and shadow maps wait for the next start, for the programs know their size.
#pragma once
#include <string>
struct Renderer;
namespace grade {
enum { LOWEST, LOW, MEDIUM, HIGH, GRADES };
struct Machine { std::string card; int video = 0 /* MB on the card, 0: not told */, memory = 0 /* MB */; bool apple = false; };
int guess(const Machine& m);                       // the first choice; what is not known gets HIGH
void start(Renderer& r, int& textures);            // before the first program is made: the grade of last time, or a guess
void rows(Renderer& r);                            // the choice in the menu, before the rows that it sets
void set(Renderer& r, int grade); int now();
struct Slow { double time = 0, wait = 8; int pictures = 0, bad = 0; bool next(double interval, bool plain); };      // the decision alone, so that it can be tested
bool watch(Renderer& r, double interval, bool plain);      // once a picture: a first guess that was too high comes down by itself; true: just now
std::string said();                                // "Medium was chosen for: Apple M1, 8 GB"
}
