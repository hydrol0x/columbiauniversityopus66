#pragma once
#include "union_kit.h"
namespace p3 {      // kit_p3_union.cpp: entrances of Union Theological Seminary
void jamesPortal(World& w, tc::Fr& F, float m, float zg);                 // field of limestone round the door of 90 Claremont Avenue, between the buttresses of the chapel's tower
void mainEntrance(World& w, float x, float m, float z, float hw, float zs, float r);      // glass front in the arch on Broadway at 121st Street: x its plane, looking east, m its middle
void lanternsAndBanners(World& w, float x, float m, float zg);
void refectoryFront(World& w, tc::Fr& F, float a0, float a1, float zf, un::Look& L);      // its face to the quadrangle up to the string at z 46.9
void courtDoor(World& w, tc::Fr& F, float m, float zf);                   // chapel tower, to the quadrangle: a pointed door over a fan of steps
}
