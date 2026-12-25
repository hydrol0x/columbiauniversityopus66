#pragma once
#include "world.h"
// The plates that open a door for somebody in a wheelchair: one name each, and the door it belongs to, so that a press can open that door. Places: src/pushplates.cpp.
struct PushPlate { const char *name, *door; int kind /* 0 moulded post, 1 plain post, 2 grey post with a cap, 3 post with a stepped head, 4 steel plate on a wall, 5 blue plate on a wall */; vec3 at /* foot of a post, middle of a plate on a wall */; float yaw /* of the post's front */; int face /* side of the post with the plate: 0 front, 1 right, 2 back, 3 left */; int reader /* side with the card reader, -1 none */; bool known /* seen in a film; else the side is a guess */; };
extern const PushPlate kPushPlates[]; extern const int kPushPlateCount;
