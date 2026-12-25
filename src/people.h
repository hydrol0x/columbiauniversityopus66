// The other people on the campus and on the pavements round it: who they are, where they go, how they get out of each other's way. They are drawn by person.cpp.
#pragma once
#include "moment.h"
#include "nav.h"
#include "bvh.h"
#include <atomic>
#include <thread>
struct Player; struct PersonDraw; struct Bones; struct Camera;
struct Folk {
    enum Act : uint8_t { WALK, WAIT /* at a kerb */, STAND, TALK, PHONE, SIT }; Act act = WALK;
    vec3 p, was; float yaw = 0, pace = 1.35f /* what this one likes to walk, metres a second */, v = 0 /* how fast now */, phase = 0, slope = 0;
    std::vector<vec3> way; int at = 0 /* the corner now walked to */, goal = -1, lead = -1 /* walks with this one */; int8_t side = 0; float keep = 0 /* how far to the right */, left = 0 /* seconds until something else is done */, think = 0, stuck = 0, wait = 0, best = 1e9f /* nearest yet to the corner */, since = 0 /* seconds without coming nearer */, plain = 0 /* seconds to go from corner to corner without cutting any */;  int bestAt = -1; float dt = 0, look = 0, lookTo = 0; float yaw0 = 0; bool asked = false, grass = false, on = false, gone = false; int seat = -1; uint32_t id = 0;
    vec3 aim; float d2 = 1e9f /* to the camera, squared */; vec2 lean{0, 0}; int foot = -1 /* that came down in this frame: 0 left, 1 right */;
    enum Pose : uint8_t { GAIT, IDLE, LISTEN, SPEAK, SIT0 /* and five more */, IDLE2 = SIT0 + 6 /* weight on one leg */, IDLE3 /* hands in the pockets */, LISTEN2 /* arms folded */, SPEAK2, BENCH2 /* a leg over the other */, STEP2 /* elbows on the knees */, LAWN0 /* leaning back, crossed legs, arms round the knees, lying */, POSES = LAWN0 + 4 }; uint8_t wears = 0 /* once known 1, + 2 a bag in the left hand, + 4 a skirt */; uint8_t pose = GAIT; float fade = 0 /* how much of it is shown over the gait */, down = 0 /* 0 stands, 1 sits */; vec3 from /* where one stood before sitting down */; bool up = false;
    enum Hold : uint8_t { NOTHING, PHONING, CALLING, CUP, UMBRELLA, STRAP, BIKE, CASE, LEAD }; uint8_t hold = NOTHING; float arm = 0; uint8_t beside = 0 /* 1 pushes a bicycle, 2 draws a suitcase, 3 has a towel on the grass, 4 has a dog on a lead at the right hand (dogs.cpp) */; bool owner = false /* one of those who walk their dog in the parks, round and round */; float rest = 0 /* seconds to stand still because the dog wants to: set by dogs.cpp, counted down here */; float roll = 0 /* of its wheels */;
};
struct People {
    enum { OFF, FEW, FILMED }; /* as filmed: in a view as many as in the film of 23 October; few: a third of them */ void build(const World& w, const Bvh& col); void prepare(const World& w, const Bvh& c) { world = &w; col = &c; } /* build() once they are first wanted, beside the game */ void set(int level) { want = level; } int level() const { return want; }
    void stage(const Moment& m, vec3 eye); /* everybody anew for this day and hour, at once and the same ones every time: for a single picture */ bool stale(const Moment& m) const; /* those who are about belong to another day or hour */
    void step(const Moment& m, vec3 eye, vec3 feet, vec2 vel, float dt);      // eye: of the camera; feet, vel: of the player, whom everybody walks round
    void draw(const Camera& cam, std::vector<PersonDraw>& to, bool still = false);      // the nearest of those who may be seen, posed; still: nothing moves between two pictures
    ~People(); std::vector<Folk> all; bool near(vec2 p, float r) const; int count() const { return nOn; } bool ready() const { return built; } bool placing() const { return built && want != OFF && !full; } const Nav& map() const { return nav; } bool hidden(vec3 from, vec3 dir, float far) const { return col && col->occluded(from, dir, far); }
    static float crowd(const Moment& m, bool campus); static float warmth(const Moment& m);      // how many are about, 1 on a working day at noon; degrees Celsius
private:
    struct Goal { vec3 p; float w; int node; uint8_t kind; /* 0 door, 1 the end of the map, 2 a place to stand about, 3 a path in one of the parks: only for who has a dog */ }; struct Seat { vec3 p; float yaw; uint8_t kind /* 0 bench, 1 step, 2 lawn */; int by = -1; float w; vec3 front; int node = -1; };
    Nav nav; std::atomic<bool> built{false}; std::thread builder; const World* world = nullptr; const Bvh* col = nullptr; std::vector<Goal> goals; std::vector<Seat> seats; std::vector<float> sum; std::vector<int> park; int nDog = 0; int want = OFF, nOn = 0, made = 0, tries = 0; bool full = false; Rng g{77}; Moment now, placed; float clock = 0, held = 0; int round = 0; void again(); float owners() const { return want == FEW ? 28.f : 84.f; /* with a dog in the parks, one for each sixty metres of path */ } float most() const { return want == FEW ? 110.f : 320.f; } int turn = 0; std::map<int, std::vector<int>> cell; vec3 eye, feet; vec2 pv;
    bool seen(vec3 p, float r) const; bool atEye(vec3 p, float r) const; int pick(vec3 from, bool hidden); bool trip(Folk& f, int from, int to); bool start(Folk& f, bool anywhere, bool dog = false); int inPark(Rng& r, vec3 from) const; float dogs() const; void party(Folk& f, int n); void company(Folk& f); void next(Folk& f); void walk(Folk& f, float dt, bool close); void sit(Folk& f, int seat); bool toSeat(Folk& f); float sitters() const; bool lawns() const; bool suits(Folk& f, const Seat& q); int wears(Folk& f); void beside(Folk& f); bool level(const std::vector<vec3>& way) const; void body(Folk& f, float dt); int nSit = 0; int slot(); void leave(Folk& f); void follow(Folk& f, float dt); bool aside(Folk& f, float dt); vec2 avoid(Folk& f, vec2 dir, float& slow, float dt); bool step(Folk& f, vec2 dir, float dist);
    // ways are looked for by a thread of its own: some for those who will come next, some for those who stand there and want to go on
    struct Errand { int who = -1, round = 0; uint32_t id = 0; int from = -1, to = -1, at = -1, seat = -1, end = -1; bool dog = false; vec3 p; std::vector<vec3> way; }; std::vector<Errand> ready_, ask, done; struct Works; Works* works = nullptr; void work(); void errands(); int far(Rng& r, vec3 from) const;
    struct Shown { int who = -1; uint32_t id = 0; int age = 0; std::shared_ptr<Bones> b; }; std::vector<Shown> shown; std::map<int, size_t> index_; int drawn = 0;
};
extern People gPeople;
