#pragma once
#include "tc_kit.h"
namespace p3 {      // kit_p3_tc.cpp: what stands on the pavement before Teachers College
struct TcTone { Tint stone, stoneD, cope, dark, brick, sash; };
void zankelPorch(World& w, const TcTone& t, float yWall);      // the main door on 120th Street: arch, oak, stairs, piers with globes, the brick wall with the name
void booth(World& w, vec2 c);                                                                   // the guards' booth on 120th Street
void pier(World& w, vec2 p, float yaw, float h, const TcTone& t);                        // square brownstone pier with a stepped cap
void hoops(World& w, vec2 a, vec2 b, const TcTone& t, float kerb = .30f, float h = .52f, bool ends = false);      // low railing of iron hoops on a stone kerb between two piers
void cellar(World& w, tc::Fr& F, float a, float W, float z0, float z1, Tint bars, const TcTone& t, float seed, float y = 0);     // cellar window in a reveal behind bars that bend back into the wall
void bars(World& w, tc::Fr& F, float a, float W, float z0, float z1, float y, Tint t);      // window bars that turn back into the wall, on ties of flat iron
void carvedDoor(World& w, tc::Fr& F, float a, float z0, const TcTone& t);                // small round-arched door between pilasters under a carved block, on both side streets of Horace Mann
void archDoor(World& w, tc::Fr& F, float a, float z0, float zs, float hw, float y, Tint oak, const char* name);      // pair of oak leaves with a glazed head under a round arch
void doricPortal(World& w, tc::Fr& F, float a, float zf, const char* name, const char* name2, const TcTone& t);      // porch of Thompson Hall
void russellDoors(World& w, tc::Fr& F, float c, float y, float zf, float hw, float zs, float r, const TcTone& t);
void boxLamp(World& w, vec3 p, float yaw);
void lampGlobe(World& w, vec3 p);                                                             // black post with a white globe
}
