// Where people can walk: a map of half-metre squares, on one or two storeys, and a net of ways laid over it. Made by `morningside --nav FILE` from the finished world and kept in assets/world/nav.bin.
#pragma once
#include "core.h"
struct World; struct Player; struct SurfTri;
struct Nav {
    static constexpr float C = .5f, X0 = -640, Y0 = -760; static constexpr int T = 32, TW = 80, TH = 95;      // side of a square; squares to a tile, tiles across and along
    enum Kind : uint8_t { NONE, PAVED, LAWN, CROSS, STAIR, ROAD };      // ROAD: only on the way over a street where no stripes are
    struct Cell { uint16_t z = 0; uint8_t kind = NONE, room = 0; float h() const { return z * .01f - 20; } };      // height in centimetres; room: free space to every side, in eighths of a metre
    struct Tile { Cell c[T * T]; };
    std::vector<int> tile[2]; std::vector<Tile> tiles;      // tile[storey][number], -1 empty; the upper storey is the first
    struct Node { vec3 p; float room; uint8_t kind; int first, count; }; struct Link { int to; float cost; }; std::vector<Node> nodes; std::vector<Link> links;
    const Cell* at(int i, int j, int storey) const { if (i < 0 || j < 0 || i >= T * TW || j >= T * TH) return nullptr; const int t = tile[storey][size_t(j / T * TW + i / T)]; if (t < 0) return nullptr; const Cell* c = &tiles[size_t(t)].c[(j % T) * T + i % T]; return c->kind ? c : nullptr; }
    static int ix(float x) { return int(std::floor((x - X0) / C)); } static int iy(float y) { return int(std::floor((y - Y0) / C)); }
    const Cell* under(vec3 p, float slack = .45f) const { const int i = ix(p.x), j = iy(p.y); const Cell* b = nullptr; float d = slack; for (int s = 0; s < 2; s++) if (const Cell* c = at(i, j, s)) { const float e = std::fabs(c->h() - p.z); if (e < d) { d = e; b = c; } } return b; }      // the square one stands on
    float height(vec3 p) const;      // smooth height of the ground near p, steps as a slope
    bool clear(vec3 a, vec3 b, float room, bool lawn) const;      // can one walk straight from a to b with so much space to either side, without treading on grass?
    int nearest(vec3 p, float r) const;      // node
    bool way(int a, int b, std::vector<vec3>& out, float lawn, uint32_t seed) const;      // from node to node; lawn: how much longer a way over grass feels; seed: everybody finds other ways a little shorter
    bool load(const std::string& file); bool save(const std::string& file) const; void index(); bool barred = false; static const World* world /* whose beds load() closes, set before anybody reads the map: who has no passers-by must find the same ways for the characters of those who are gone (stroll.cpp) as who has them */; void bar(const std::vector<SurfTri>& beds, size_t discs = ~size_t(0) /* from here on they are not beds but the feet of solid things */);      // nobody walks there: the beds, which maps made before 27 December 2026 took for paving
    struct Firm { const char* name; float r; }; static const std::vector<Firm>& firm();      // things that became solid after the map was made, and how far they reach from their middle: Player::build makes them solid, the crowd bars the squares round them
    static void stand(const World& w, std::vector<SurfTri>& to);      // a disc on the ground round each of them
    std::vector<std::vector<int>> cells;      // nodes by squares of 16 m
};
void navBake(World& w, const Player& me, Nav& n);
