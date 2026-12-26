// Heads of hair that the bodies have, laid over a head of somebody's own (headhair.cpp).
#pragma once
#include "core.h"
struct HairCorner { float p[3]; uint32_t n; uint16_t uv[2]; uint8_t b[4], w[4], x[4]; };      // as Corner in person.cpp
struct HairStock { std::vector<vec3> skull; std::vector<uint32_t> tri; vec3 eye; std::vector<HairCorner> v[3]; std::vector<uint32_t> i[3]; };
extern std::vector<HairStock> gHair;      // two for each body
struct SkullMap { static const int W = 48, H = 28; vec3 middle; float r[W * H]; void make(const vec3* at, size_t corners, const uint32_t* tri, size_t n, vec3 eye); float in(vec3 to, vec3& dir) const; };
struct HairStyle { int which = -1 /* of gHair, -1 none */; float cut = 0 /* nothing is left below that height on its own body, metres */; }; HairStyle hairStyle(int number /* in the list HAIR of ownhair.h */); vec3 hairTint(int build, int hair, vec3 colour);      // person.cpp, ownhair.h
struct HairFit { float puff = 1 /* how far it stands off, against how it was made */, down = 1 /* its length below the ears */, lift = .0015f; };
void hairLay(const HairStock& h, const SkullMap& from, const SkullMap& to, vec3 off, const HairFit& f, std::vector<HairCorner>& v, std::vector<uint32_t>& i, uint32_t first[4]);
