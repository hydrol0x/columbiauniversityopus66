// Shop floors of the avenues (shops.cpp): the ground storey of one street wall, from the pavement to the belt under the second storey.
#pragma once
#include "world.h"
struct ShopWall { int bin; Face f; float z0, g0, g1, top; Mat stone = M_LIMESTONE; Tint st{214, 206, 192}; bool row = false; bool shallow = false /* a front before a wall that is there already: no room is built behind it */; };      // z0 foot of the wall, g0 g1 pavement at its left and right end, top: where the shop floor ends; stone and tint of the piers; row: a row of shops on a side street, shop beside shop
void shopFloor(World& w, const ShopWall& s);
std::vector<vec2> northShops();      // where shops stand north of 122nd Street (shops_north.inl)
bool shopWall(World& w, int bin, const Face& f, bool guess);      // whether this wall has shops at all; guess: what its place on the map suggests
void houseDoor(World& w, const Face& f, float x, float ground, Tint cloth, bool canopy);      // what stands round the door of an apartment house: two lanterns, and a canopy to the kerb
bool onAvenue(const Face& f);      // on the building line of Broadway or Amsterdam Avenue and facing it; close to a corner the nearest road is the side street
bool houseNumber(const Face& f, float u, float lo, float hi, std::string& number, std::string& street);      // the city's number for a door at u, taken once (area_shopprint.cpp)
void canopyPrint(World& w, vec3 p, float yaw, float hw, const std::string& number, const std::string& street);
void chalk(MeshBuilder& b, float s, int v);
void shopPrint(World& w);
