// The blocks in which the finished world is written down and read again (cook.cpp).
#pragma once
#include <string>
#include <vector>
struct World; struct Player; struct Renderer; struct Ark;
struct Cook {
    World& w; Player& me; Renderer& r; int tier = 2;
    enum { OWN = 5 };                            // blocks with a content of their own; the others are slices of meshes
    int blocks() const;                          // how many there are; 1 until the first has been read, which knows
    std::string name(int k) const;
    void block(Ark& a, int k);                   // writes or reads one of them, in their order
    int rest(int k, std::string* needs = nullptr, const char** words = nullptr);      // and what each device does for itself: programs, pictures, people
    void prepare();                              // before writing: makes the meshes as light as the tier wants them
    // meshes that go to the graphics card piece by piece
    struct Big { int what = 0, size = 0; uint64_t n = 0; }; std::vector<Big> big; struct Slice { int big; uint64_t from, n; }; std::vector<Slice> slice; void cut(); std::vector<unsigned> id;
};
int cookWrite(World& w, Player& me, Renderer& r, const std::string& dir, int tier);      // --cook DIR TIER
bool cookRead(World& w, Player& me, Renderer& r, const std::string& dir);                // --cooked DIR
