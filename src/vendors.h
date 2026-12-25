// Things of the pavement that are looked at from close by: area_vendors.cpp
#pragma once
#include "world.h"
void coffeeCart(MeshBuilder& m, int l);                   // front to -y, 2.3 m long, on the ground; l: 0 near, 1 middle, 2 far
void halalCart(MeshBuilder& m, int l);                    // 2.5 m
void coffeeGlass(World& w, vec3 at, float yaw);           // the panes of its show case
void streetDrum(MeshBuilder& m, int l, int kind);         // steel bin with door, 1 m high; 0 paper, 1 litter, 2 bottles
