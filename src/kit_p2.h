// Parts for the fronts of Claremont Avenue and Riverside Drive that no other kit has: fences that follow the fall of the pavement. area_p2_kit.cpp.
#pragma once
#include "campus.h"
namespace p2 {
inline bool area(float x, float y) { return (x < -240 && x > -318 && y > -95 && y < 720) || (x < -205 && x > -228 && y > 470 && y < 720); }      // the houses between the Drive and Claremont Avenue
struct Fence {
    float kerbW = .20f, kerbH = .15f, h = .98f /* tip of the spears over the kerb */, post = 2.3f /* from one stouter bar to the next */; Tint kerb{206, 198, 184}, iron{33, 34, 35}; Mat stone = M_LIMESTONE;
    float gate = -1, gateW = .92f;      // the middle of a gate along the line, -1 none
    bool wall0 = false, wall1 = false;  // the ends are let into a wall
};
void fence(World& w, const std::vector<vec3>& line /* corners on the pavement, in the middle of the kerb */, const Fence& f);
struct Ent { int bin; char k; float hw, h /* crown over the floor */, rise /* of the arch, 0: straight head */; const char* no; const char* name = nullptr; float dx = 0 /* the door stands this far to the right of the middle of its bay */; };      // area_p2_entrances.cpp
const Ent* find(int bin); void parts(World& w);
inline float landing(const Ent& e) { return e.k == 'P' ? 1.75f : e.k == 'G' ? 1.15f : e.k == 'H' ? 1.0f : e.k == 'V' ? 2.05f : .42f; }      // depth of the platform before the leaves
inline float halfStoop(const Ent& e) { return e.k == 'G' ? 1.86f : e.k == 'P' ? 2.50f : e.k == 'H' ? 1.56f : e.k == 'V' ? 1.86f : e.hw + .42f; }
inline float halfFront(const Ent& e) { return e.k == 'H' ? 2.60f : 0; }
void entrance(World& w, const Face& F, const Ent& e, float x, float dz, float zh, Tint stone);      // surround, lamps, leaves; the wall has an opening e.hw to both sides of x from dz to zh, .40 deep
void msmPorch(World& w, const Face& F, float x, float zf, Tint stone);      // area_p2_msm122.cpp
void bareGround(World& w); void ihouseTerrace(World& w);      // area_p2_ground.cpp
void ihouseNorth(World& w);      // 524 Riverside Drive, area_p2_ihnorth.cpp
void claremont100(World& w, const Face& F, float x, float zb, Tint stone);      // area_p2_claremont100.cpp
void ihouseSide(World& w, const Face& F, float x, float z0, float z1);      // its door on Claremont Avenue, area_p2_ihouse.cpp
void ihousePark(World& w, const Face& F, float x);      // the door on Sakura Park, area_p2_ihpark.cpp
void ihousePortal(World& w, const Face& F, float x, float zf);      // area_p2_ihouse.cpp; the wall is open 1.50 m to both sides of x from the floor zf to 4.40 m over it
void paterno(World& w, const Face& F, float x0, float x1, float zt, Tint stone);      // area_p2_paterno.cpp: fills the front between x0 and x1 (15 m) from the pavement to zt
void msmCorner(World& w, const Face& F, bool west, float zb, Tint stone); void msmArches(World& w, const Face& F, const std::vector<float>& X, float zb, Tint stone);      // area_p2_msm.cpp
void msmTerrace(World& w, const Face& F, float deep, float zt, Tint stone);
void msmHall(World& w, const Face& F, float z1, Tint brick);
}
