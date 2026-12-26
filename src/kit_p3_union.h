#pragma once
#include "union_kit.h"
namespace p3 {      // kit_p3_union.cpp: entrances of Union Theological Seminary
void jamesPortal(World& w, tc::Fr& F, float m, float zg);                 // field of limestone round the door of 90 Claremont Avenue, between the buttresses of the chapel's tower
void mainEntrance(World& w, float x, float m, float z, float hw, float zs, float r);      // glass front in the arch on Broadway at 121st Street: x its plane, looking east, m its middle
void lanternsAndBanners(World& w, float x, float m, float zg);
void refectoryFront(World& w, tc::Fr& F, float a0, float a1, float zf, un::Look& L);      // its face to the quadrangle up to the string at z 46.9
void brownPortal(World& w, tc::Fr& F, float m, float zf);                 // Brown Memorial Tower on Broadway: carved front of the doors under the great window, steps of granite between cheek blocks
void refectoryWing(World& w);                                             // Claremont Avenue between the chapel's tower and Claremont Hall: pointed windows, a stone bay, gables, blue seamed roof
void claremontDoor(World& w, tc::Fr& F);                                  // 100 Claremont Avenue: arches at the foot, glass doors, awning out to the kerb
void quadrangle(World& w, float z);                                          // beds, benches, tables, urns and lamps of the quadrangle
void courtDoor(World& w, tc::Fr& F, float m, float zf);                   // chapel tower, to the quadrangle: a pointed door over a fan of steps
}
