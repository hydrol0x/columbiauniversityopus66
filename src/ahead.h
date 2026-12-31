// Pieces of a cooked world (nearby.cpp) made ready on a helper thread: read, unpacked, sorted and packed for the card, so that between two pictures only the handing over is left. In a headset, where a picture has 14 ms, a piece
// that was read between two of them (7 ms, up to 50 for a large one) was a jerk at every other step.
#pragma once
#include "slabs.h"
#include "world.h"
#include <condition_variable>
#include <cstdint>
#include <deque>
#include <map>
#include <memory>
#include <mutex>
#include <set>
#include <string>
#include <thread>
#include <vector>
Thin thinned(const std::vector<Vtx>& v, std::vector<uint32_t>& i);      // appends the lighter steps of a thing (slabs.h) to i
struct Made {
    std::vector<Vtx> v; std::vector<uint64_t> e; std::vector<uint32_t> i; bool good = false; double at = 0 /* when it was ready */; int turns = 0 /* so often it could have been taken since */;
    struct Kind { uint32_t first, count; uint8_t cls; }; std::vector<std::vector<Kind>> kinds;      // of each run of a square: its triangles class by class
    struct Stretch { size_t c0 = 0, c1 = 0 /* its runs, counted from the first of the square */, from = 0, end = 0 /* its indices */; Slabs::Mesh mesh; std::vector<uint32_t> i; }; std::vector<Stretch> part;
    struct One { int t = -1; bool good = false; Slabs::Mesh mesh; std::vector<uint32_t> i; Thin thin; }; std::vector<One> thing;
};
struct Job {
    enum { SQUARE, PACK, MOVE }; int kind = SQUARE; size_t k = 0; std::string file; int tier = 0; bool sides = false; uint32_t nv = 0, ni = 0; std::vector<uint32_t> counts;      // indices of each run of a square
    struct Want { int t; uint32_t at, size, nv, ni; bool thin; /* with its lighter steps */ }; std::vector<Want> want;
};
void makeSquare(const Job& j, Made& m), cutSquare(const Job& j, Made& m), makeThings(const Job& j, Made& m);
struct Ahead {
    static bool on;      // from the moment one walks (main.cpp); before that everything is brought at once
    static int helpers;      // threads that do it: one beside the walk, for what stands round the start several (nearLoads, nearby.cpp)
    void ask(Job&& j); bool asked(int kind, size_t k); size_t busy(int kind); void several(int n); std::unique_ptr<Made> take(int kind, size_t k); std::unique_ptr<Made> next(int kind, size_t& k); void tidy(double now); ~Ahead();
private:
    using Key = std::pair<int, size_t>; std::mutex m; std::condition_variable cv; std::deque<Job> todo; std::set<Key> out; std::map<Key, std::unique_ptr<Made>> ready; std::vector<std::thread> helper; bool quit = false; void work(int nth);
};
