// stow.h: the meshes of trees and plants, two gigabytes that are made early in the building and wanted again only when they go to the graphics card, lie packed in between (stow.cpp).
#pragma once
#include "world.h"
#include <bitset>
namespace kept { struct File; }
namespace stow {
extern bool on;                                  // only for starts whose every step knows of it (main.cpp): the tests read the meshes where they are
void plants(World& w);                           // packs what is there and lets go of the plain meshes
bool has(size_t k);                              // this model is packed: its lod[] are empty until somebody opens it
size_t corners(const World& w, size_t k, int l), indices(const World& w, size_t k, int l);      // how many there are, packed or not
std::bitset<128> mats(const World& w, size_t k);                                                // what it is made of, likewise
struct Open { Open(const World& w, size_t k); ~Open(); Open(const Open&) = delete; World& w; size_t k; bool did; };      // plain while this stands. Each model by one thread at a time
void back(World& w, size_t k); void back(World& w);      // plain for good: whoever takes the mesh drops it
void settled(World& w);                          // after the world was read or built: packed or plain, as `on` says
void drop();                                     // nothing is packed any more
void keeps(kept::File& f);                       // the kept world holds them as they are
}
