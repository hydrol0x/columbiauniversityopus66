// A player's own head (docs/OWNHEADS.md): one more head of the model that side A's people have, made of a file that comes while the game runs. headmath.* reads it, this draws it (ownhead.cpp, headhair.cpp, ownskin.cpp).
#pragma once
#include "core.h"
#include "headmath.h"
#include "headhair.h"
#include <memory>
struct PersonDraw;
namespace own {
const int PLACES = 40;
bool give(int place, const uint8_t* file, size_t n, int ready = -1 /* this one of gHair instead of the hair in the file, for tests */);      // the file is kept and read beside the picture; until it stands the body's own head is drawn. False: not such a file
bool light(const uint8_t* file, size_t n) /* the light copy (headlite.cpp) */; bool swap(int place, const uint8_t* file, size_t n) /* the other of the two files of the same head: nobody sees a change */; int finest() /* so many at once are drawn from the whole file */;
void cooked(int place, const uint8_t* p, size_t n);      // in a browser: what the worker has made of it (head::Cooked::bytes)
void drop(int place); bool has(int place); bool there(); /* the mean head is among the files */ bool ready(int place);
bool here();      // the files have come; nothing is read yet
const vec3* tones(int place);      // skin, hair, brow, iris at the rim and in the middle, arms and hands, linear light; null before it is read
float lift(float sun /* Frame::sunCol.y */); vec3 inSun(vec3 tone); float limbs(int build, float sun); float limbsLit(int build, float sun, vec3 tone); /* below 0: the factors for places in the sun, seven bits each, and above them the body, by whose pictures palms go */ vec3 arms(int build, vec3 skin);      // what PersonDraw::skin has to be for arms and hands of that tone
void offer(int id, const uint8_t* file, size_t n); void forget(int id); void wear(std::vector<PersonDraw>& to, int mine, const std::vector<int>& ids, vec3 eye);      // ownonline.cpp: the same by the numbers of players
void wait();                       // until everything that was asked for is there: for lists of pictures
}
