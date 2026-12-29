// Bicycles (bikes.cpp). Front wheel toward +x, standing on z = 0 between the wheels, leaning a little to +y, where the post, rail or wall is that they are locked to.
#pragma once
#include "world.h"
enum BikeKind { BK_ROAD, BK_HYBRID, BK_CITY, BK_MOUNTAIN, BK_FIXED, BK_OLD, BK_EBIKE, BK_SHARE, BK_EBIKE_ORANGE, BK_EBIKE_CRATE, BK_SCOOTER, BK_SCOOTER_RAIL, BK_KINDS };
void parkBike(World& w, BikeKind k, vec3 p, float yaw, Tint paint);                       // paint: colour of the frame
void lockBike(World& w, BikeKind k, vec2 post, float yaw, Tint paint, float along = 0);   // frame against a post that stands at its left hand (+y); along: the post this far ahead of the middle of the frame
