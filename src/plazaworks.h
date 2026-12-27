// Granite walls of the terraces round Low Plaza (area_lowplaza.cpp), shared with the halls beside them.
#pragma once
#include "world.h"
const float PLAZA_T = .60f, PLAZA_TOP = 47.55f, PLAZA_UP = .20f;                           // thickness of the parapet, top of its coping (lidar of 2017, 1200 returns)
// Our ground lies .2 m above the city's lidar over the whole of the terraces and the plaza (46.37 for 46.16, 43.3 for 43.1): the walls go up with it, so that the parapet stands 1.39 m over the brick (sept 654, 1706)
struct PlazaGap { float x, w; };                                          // an opening with balusters: centre along the wall, width
void plazaWall(World& w, vec2 a, vec2 b, float zf, float e0, float e1, std::vector<PlazaGap> gaps, float soot0, float soot1, int seed, float maj = -1, PlazaGap win = {0, 0}, bool step = false, vec2 cut = {0, 0}, float front = 1.35f, vec2 mitre = {0, 0});      // from a to b with the face on the right; e0, e1 run past the ends; soot at either end; step: the broad step at its foot, front metres before the face, begins and ends so much inside the wall's ends (cut, negative: beyond them)
