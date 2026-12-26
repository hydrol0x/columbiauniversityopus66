// Wall lamp of the sixties as it hangs in the porches and on the plant rooms of the northern campus (tour 470, 514, 530, feb21 518): a dark cast housing with rounded edges, a bezel with four screws and a bowed pane of ribbed
// opal glass, brighter in the middle. Drawn in the frame that is set on m: x along the wall, the wall at y, the street on the side of -y; x, z the middle of the lamp.
#pragma once
#include "world.h"
// half cone of sheet metal with the light falling out of its foot (tour 530, kid 912)
void hoodLamp(MeshBuilder& m, float x, float y, float z, float h = .27f, float r0 = .062f, float r1 = .105f, Tint body = {36, 34, 38});
void wallPack(MeshBuilder& m, float x, float y, float z, float w = .28f, float h = .22f, float d = .115f, Tint body = {58, 54, 52}, float glow = 1);
