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
// The meshes of all models on the card, for a cook that only writes them down: without a graphics card that is two and a half gigabytes of this computer's memory. They wait here packed, and go piece by piece as they are written (main.cpp: tier 3 alone)
struct Card {
    bool on = false; struct Piece { uint64_t from; uint32_t n; std::vector<uint8_t> d; }; std::vector<Piece> v, i; uint64_t nv = 0, ni = 0;
    void put(uint64_t from, const Vtx* p, size_t n); void put(uint64_t from, const uint32_t* p, size_t n);      // in their order
    bool take(uint64_t from, size_t n, Vtx* p); bool take(uint64_t from, size_t n, uint32_t* p);                // in their order too: what has been read is gone
};
extern Card card;
void keeps(kept::File& f);                       // the kept world holds them as they are
}
