// Hair that is grown: guide strands from the scalp, which the engine dresses (src/headgrow.cpp). What a guide is stands in docs/OWNHEADS.md under "Strands".
#pragma once
#include "hair.h"
enum Lock { SMOOTH = 0 /* a lock of straight or waved hair */, RING = 1 /* a curl like a corkscrew */, COIL = 2 /* tight coils */, ROPE = 3 /* a loc */, BRAID = 4, FINE = 5 /* short thin hairs: hairline, nape, fades */, BRISTLE = 6 /* a beard's */ };
struct Guide { int type = SMOOTH; double wide = 5 /* the lock, mm across */, amp = 0, wave = 0 /* of its bends, mm */; Places p /* root to tip */; Vec<V3> c /* linear colour at each */; };
struct Groom { Vec<Guide> g; };
void even(Guide& g, int most, double step);                     // its points at even distances, no more than most
Vec<u8> groomOut(const Groom& g);                               // the bytes of the file, not packed yet
bool growBeard(Person& s, Thing& t, bool full, bool curled, double zb, const std::function<V3(double, double)>& body, double xb);
bool growHair(Person& s, Hair& o, Groom& out);
V3 ofItsOwn(const Person& s, V3 T, double& black);              // the colour of hair without the light it stood in; black: how surely it is black
