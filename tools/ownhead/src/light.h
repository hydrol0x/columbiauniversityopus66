// What tells how light a skin is and of what colour the light on it (light_tone.cpp). Logarithms of linear light throughout.
#pragma once
#include "head.h"
struct Sense {
    V3 skin, lit, dim, eye[2], under[2], teeth, lip, brow, ring, hair, neck, back, allMid, grey, top; double span[5] = {0, 0, 0, 0, 0}, eyeN[2] = {0, 0}, eyeTop[2] = {0, 0}, teethN = 0, hairN = 0, neckN = 0, backN = 0, all[6] = {0, 0, 0, 0, 0, 0}, hues[2] = {NAN, NAN}, low = NAN; double hard = 0; bool brim = false; int skins = 0, eyes = 0, lipN = 0, rings = 0;
    Vec<double> list() const;      // all of it in a row, to look at
};
void sense(Person& s, Sense& o, const Img& rest, const Img& lipU, const Img& lipL, const Img& facing /* 1 where the picture shows the place well */);
struct Tone { double unsure = 0 /* over 0: the face is dim in the photograph and the skin reckoned much lighter than it looks: worth a question. 1 + how far "lighter" can still lift it, 0..1 */; V3 shown /* cheeks and brow as they are to come out */, skin, seen /* the same without the choice by hand */; double hue = 0 /* 0..1, how much the colour is to be the photograph's */, sure = 0 /* 0..1 */, far = 0 /* how far from that it was seen */, warm = 0 /* 0..1, the whites of the eyes or the teeth say that the light is warm, and the picture does not deny it */, own = 0 /* 0..1, the whites are white: a strong colour is the skin's */; };
V3 veil(const Person& s, int e); /* what the lens before an eye mirrors, linear; 0 without glasses */ V3 skinAt(double g); double reckon(const Sense& o); Tone weigh(const Sense& o, double lighter, V3 shown, V3 even, V3 mid); double lum(V3 v);
void calm(const Img& r, const Img& w, const Img& wL, const Img& cs /* how squarely a place is seen */, const Img& shade /* taken for beard, but it is not */, double fair /* 0..1, a pale skin */, double dim /* 0..1, and in little light */, double lift /* 0..1: made lighter by hand, and what was a gleam in the photograph would be a patch */, Img& l, double* light /* 2: how far bright and dark, and the colours, lie apart */);
Img pushHalf(const Img& x, const Img& w);
