// Granite walls of the terraces round Low Plaza (area_lowplaza.cpp), shared with the halls beside them.
#pragma once
#include "world.h"
const float PLAZA_T = .60f, PLAZA_TOP = 47.55f;                           // thickness of the parapet, top of its coping (lidar of 2017, 1200 returns)
struct PlazaGap { float x, w; };                                          // an opening with balusters: centre along the wall, width
void plazaWall(World& w, vec2 a, vec2 b, float zf, float e0, float e1, std::vector<PlazaGap> gaps, float soot0, float soot1, int seed, float maj = -1, PlazaGap win = {0, 0});      // from a to b with the face on the right; e0, e1 run past the ends; soot at either end
