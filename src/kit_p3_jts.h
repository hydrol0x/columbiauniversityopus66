#pragma once
#include "union_kit.h"
namespace p3 { void jtsFront(World& w, tc::Fr& F, float H, un::Look& K, float zs);      // kit_p3_jts.cpp: the corner face of the tower, from the steps to the cornice at zs; H: half its width
void jtsCourt(World& w, un::Look& K);      // the court as rebuilt in 2017-22: roof of the light court with its fold, glass and brick towards the garden, back of the corner tower
void jtsGardenGround(World& w);            // beds and the winding path
void jtsWing(World& w, un::Look& K); }      // kit_p3_jtswing.cpp: the new wing on 122nd Street
