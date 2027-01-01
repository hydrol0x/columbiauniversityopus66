// The blocks in which the finished world is written down and read again (cook.cpp).
#pragma once
#include <string>
#include <vector>
#include "render.h"
struct Player; struct Ark;
struct Cook {
    World& w; Player& me; Renderer& r; int tier = 2; bool last = false;      /* writing: no other tier follows, so what has been used can go */
    enum { WORLD, WALK, LIFE, MAPS, CHAPEL, PEOPLE, WALKFAR, GRASS, LETTERS, HORIZON, BIRDS, TURF, WALKRING, CROWNS, RAINMAP, SNOWMAP, COPIES, OWN = COPIES + 4 };      // blocks with a content of their own; the others are slices of meshes
    int blocks() const;                          // how many there are; 1 until the first has been read, which knows
    void letGo(int k);                           // after block k of the last world has been written (cook.cpp)
    std::string name(int k) const;
    bool late(int k) const; std::vector<int> lates() const;      // those that nobody has to wait for at the gate, in the order in which they are wanted
    static bool asked(int k) { return k >= CROWNS && k <= SNOWMAP; } bool wished(int k) const;      // blocks that only some days need: the light under leaves, what rain and snow lie on. They are brought when the first such day is shown (main.cpp: wishes)
    bool bits(Ark& a, int k, int& at); int bit = -1; bool going = false;      // the same block bit by bit, for one that comes late
    void turfArk(Ark& a, bool far); void coverArk(Ark& a, bool far);
    void block(Ark& a, int k);                   // writes or reads one of them, in their order
    int rest(int k, std::string* needs = nullptr, const char** words = nullptr);      // and what each device does for itself: programs, pictures, people
    int alone = 0;                               // so many of the first of those steps want no block of the world (known once rest was asked)
    int several(const std::string& dir, const std::string& tiers); void near(const std::string& dir); void arrays(); bool thing(int k) const; void prepare(); void readable(std::vector<Ink>& ink, std::vector<Renderer::PrintGroup>& g);                              // before writing: makes the meshes as light as the tier wants them
    // meshes that go to the graphics card piece by piece
    struct Big { int what = 0, size = 0; uint64_t n = 0; unsigned from = 0; /* while writing: the buffer of the card that holds it, if it is written as it is */; uint64_t need = ~0ull; /* so much of it before one enters */ }; std::vector<Big> big; struct Slice { int big; uint64_t from, n; }; std::vector<Slice> slice; void cut(); std::vector<unsigned> id; int brought = 0; uint32_t format = 5; /* of the folder that is read */
};
int cookWrite(World& w, Player& me, Renderer& r, const std::string& dir, const std::string& tiers);      // --cook DIR 012: writes DIR0, DIR1, DIR2
void crownsWhole(const World& w);      // measured when a world is built (Renderer::build); cookWrite refuses one whose far crowns are narrower than the near ones
std::string& cookedDir();      // where the blocks of this world lie, with the last slash
bool cookRead(World& w, Player& me, Renderer& r, const std::string& dir, bool toCook = false);                // --cooked DIR
