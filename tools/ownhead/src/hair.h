// Hair, caps and scarves: what the pieces of the work hand to each other. hair.cpp: the shell round the head and the picture on it; hair_paint.cpp: strands painted where nobody looked, and the strip of locks; hair_locks.cpp: the cards; hair_ready.cpp: heads of hair to choose from.
#pragma once
#include "head.h"
const int NA = 112, NTOP = 30, NLOW = 40, NR = NTOP + NLOW, TW = 1024, TH = 640, SIDE = 1024, FW = 256, FH = 160;      // columns; rows down to the ears, below, all; the shell's picture; the whole picture; the field of growth
const double CZ = 1.668;                                       // the shell is a ball above, a pipe below this height
const int SLOTS = 16, SLOTW = SIDE / SLOTS, SLOTY = TH + 8, SLOTH = SIDE - SLOTY;      // the strip of locks under the shell's picture, roots above
enum Curl { STRAIGHT, WAVY, CURLY, COILS, LOCS };
struct Slot { V3 colour; int kind = 0; double w = 13, l = 100; };      // one lock of the strip: its middle colour (linear), what it is (0 many strands, 1 a wisp, 2 little coils, 3 a loc, 4 stubble), how wide and long in millimetres it was painted
struct Hair {
    double wavy = 1 /* how waved long hair is: below .1 smooth, from .85 on in full waves */; std::string what, kind; bool isLong = false; double faded = 0 /* how far the sides are cut down to the skin */, cx = 0, zb = 1.545, top = 0, phi = 0, zlow = 0, coh = 0, ear[2] = {0, 0}, end[2] = {CZ, CZ}, sides[2] = {0, 0}; Vec<double> az, pol, z, r, rin; Img H /* what covers the head, in the photograph */;
    Img at3, n3, in3 /* place and slope of the shell and the skin under it for each pixel of its picture */, cs /* how squarely it was seen */, col, alpha, sure, scalp /* where hair grows */; Vec<V3> grow /* FW x FH: which way hair runs */; V3 mean, low /* of the sides and the nape */, tilt /* how colour goes with light and dark */; Img flow /* noise drawn out along the strands, about 0 +- 1 */; Slot slot[SLOTS]; Vec<V3> steps /* shades of this hair from dark to light */; double earX[2] = {0, 0}, earTop[2] = {CZ, CZ}, earLow[2] = {CZ, CZ}, burn[2] = {0, 0} /* where the ears are; how much hair stands before them */; int curl = STRAIGHT, sort = -1 /* what hairKind says: 0 straight, 1 waved, 2 curls, 3 coils, 4 locs, 5 braids, 6 cornrows, 7 cropped */; bool made = false /* not from the picture */; int tied = 0 /* behind: 1 a knot, 2 a tail */; double comb = 0 /* to the own left, + */; bool crop = false /* a few millimetres long */, hood = false /* cloth that goes on round neck and shoulders */; bool screws = false /* curls wide enough to be drawn each as a screw */, tails = false /* tied or smooth above, curls hang from it */; double rag = 9 /* how broken its outline is */, back = 0 /* 1: at the temples strands run level, to the back */; double wave = 0, band[3] = {.12, .16, .16} /* how lively the tone is in the fine, middle, large */;
    double& R(int j, int i) { return r[(size_t)j * (NA + 1) + i]; } double R(int j, int i) const { return r[(size_t)j * (NA + 1) + i]; } double& In(int j, int i) { return rin[(size_t)j * (NA + 1) + i]; } double In(int j, int i) const { return rin[(size_t)j * (NA + 1) + i]; }
    V3 place(double rad, double row, double a) const;      // on the ray of a row and an angle
    void rowOf(V3 p, double& row, double& col, double& rad) const;      // where a place lies: row and column as numbers in between, and how far out
    double radius(const Vec<double>& g, double row, double col) const;      // between the corners
    V3 on(double row, double col) const { return place(radius(r, row, col), row, -PI + 2 * PI * col / NA); }
    double standing(V3 p) const;      // 1 where hair stands, towards 0 where it is cut so short that it belongs to the skin
    V3 slope(double row, double col) const; V3 growth(double row, double col) const;
};
struct Paint { Img tone, cover; };
// hair.cpp
void shell(Person& s, Hair& o); void settle(Person& s, Hair& o); bool dress(Person& s, Hair& o); void roots(Person& s, const Hair& o); void shorn(Person& s, Hair& o); void layOut(Hair& o); void earsOf(const Person& s, Hair& o); void inner(const Person& s, Hair& o, bool ears); void soften(Vec<double>& g, double sigma); Img whereItGrows(const Person& s, const Hair& o); void thinOut(Hair& o, Img& alpha, const Img* seen); void growFrom(Hair& o, const Img* seen, const Img* trust); Img flowing(const Hair& o, u32 seed, int reach);
// hair_kind.cpp
int hairKind(const Person& s, const Hair& o, double p[8]);      // which of Hair::sort it is, or -1; after shell()
// hair_cloth.cpp
bool isHood(const Person& s); void clothMask(const Person& s, Hair& o); void clothOn(const Hair& o, const Img& col, const Img& low, const Img& sure, Img& syn); void clothMesh(const Hair& o, Mesh& m); void hairUnder(Person& s, const Hair& o); bool peak(const Hair& o, Mesh& m, bool near);
// hair_tied.cpp
const int TIEDF = 14; double tiedBack(Person& s, const Hair& o, double* get);
// hair_paint.cpp
struct Path { Places p; Vec<V3> n, t; Vec<double> row, col; int size() const { return (int)p.size(); } }; bool follow(const Hair& o, double row, double col, double length, int seg, double spin, Path& q, bool free = false);      // down over the shell from a place, as hair grows there
Img strandsOn(const Hair& o, Rng& rng); void strip(Hair& o, Rng& rng, Paint& out);
// hair_locks.cpp
void shellMesh(const Hair& o, Mesh& m, int stepR, int stepA); void finishMesh(const Person& s, Mesh& m); void pictures(const Hair& o, const Paint& strip, Thing& t); V3 shade(const Hair& o, double row, double col);
