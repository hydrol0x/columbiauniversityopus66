// What tells how light a skin is and of what colour the light on it (light_tone.cpp). Logarithms of linear light throughout.
#pragma once
#include "head.h"
struct Sense {
    V3 skin, lit, dim, eye[2], under[2], teeth, lip, brow, ring, hair, neck, back, allMid, grey, top; double span[5] = {0, 0, 0, 0, 0}, eyeN[2] = {0, 0}, eyeTop[2] = {0, 0}, teethN = 0, hairN = 0, neckN = 0, backN = 0, all[6] = {0, 0, 0, 0, 0, 0}, hues[2] = {NAN, NAN}, low = NAN; int skins = 0, eyes = 0, lipN = 0, rings = 0;
    Vec<double> list() const;      // all of it in a row, to look at
};
void sense(Person& s, Sense& o, const Img& rest, const Img& lipU, const Img& lipL, const Img& facing /* 1 where the picture shows the place well */);
struct Tone { V3 skin, seen /* the same without the choice by hand */; double sure = 0 /* 0..1 */; };
V3 skinAt(double g); Tone weigh(const Sense& o, double lighter); double lum(V3 v);
struct Flat { double hard = 0; V3 mid; };      // how much light and shade there was beyond the round shape
void flatten(Img& r, const Img& w, Img& keep, Flat& f);
