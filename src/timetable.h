// Who passes by, from where to where and when, for everybody who is on the campus at the same time (docs/ONLINE.md, "Passers-by"). All of it follows from the shared clock and the map: time is cut into rounds of twenty minutes, which begin
// at another moment for every place in the list; the number of the place and of the round are the dice that say who comes, by which door, whether they stand about or sit down on the way, with how many friends, and when. Nothing here
// depends on frames, on who looks, or on what was asked before, so that every browser finds the same people without a word being sent. How they get round each other on the way is each program's own affair (people_clock.cpp).
// Ways are looked for in slices: a browser has one thread for all of this and the picture.
#pragma once
#include "moment.h"
#include "nav.h"
#include <functional>
struct Timetable {
    struct Goal { vec3 p; float w; int node; uint8_t kind; };      // kinds as in People: 0 door, 1 the end of the map, 2 a place to stand about, 3 paths of the parks (not used)
    struct Seat { vec3 p; uint8_t kind; float w; int node; int first = -1 /* of those side by side */, place = 0 /* its number among them */; int key() const { return int(hash2(int(std::floor(p.x * 2 + .25f)), int(std::floor(p.y * 2 + .25f))) % 2300u); } /* by the place and not by the number: a telephone may know fewer benches */ };
    enum Mid : uint8_t { NONE, STANDS, SITS };
    struct Trip { uint32_t id = 0 /* who: people_clock gives friends the next numbers */; double begin = 0 /* leaves the door, or (SITS) about then */, rest = 0, on = 0 /* gets there and goes on again; rest of who STANDS is known with the way */, end = 0 /* about */; int from = -1, mid = -1 /* a goal or a seat */, to = -1; Mid kind = NONE; uint8_t party = 1; float pace = 1.35f, stay = 0; uint8_t train = 0 /* UP or DOWN the stairs of the station */; vec3 step{0, 0, 0} /* the last one, where they are at begin or at end */; float warm = 0; bool wet = false, light = false; uint8_t tries = 0; };
    struct Way { std::vector<vec3> p; std::vector<float> s /* metres from its start */, t /* seconds */; std::vector<vec3> nodes; std::vector<float> on /* every node the way goes by, which is what they walk along, and how far that is along the straightened one */; float metres() const { return s.empty() ? 0 : s.back(); } float seconds() const { return t.empty() ? 0 : t.back(); } vec3 at(float sec, float* gone = nullptr) const; vec3 along(float metres) const; };
    using Sky = std::function<Moment(double)>;      // day, hour and weather at that time
    void set(const Nav& n, std::vector<Goal> g, std::vector<Seat> s); bool ready() const { return nav && !goals.empty(); }
    static bool texts(const Trip& t);      // somebody who walks alone with both hands at the telephone
    int slots() const { return WALKS + int(seats.size()) + (trains ? RIDES : 0); }
    // The passengers of the station (platform.h) are passers-by as soon as they are on the last step, under the same number: who comes out goes to a door, who goes down has come from one. One round is one train
    enum : uint8_t { UP = 1, DOWN = 2 }; struct Rider { uint32_t id; double when; vec3 at; bool up, light; float pace, warm; bool wet; }; std::function<std::vector<Rider>(int64_t train, int side)> trains; static bool rides(uint32_t id) { return id >= 50000 && id < 100000; }
    static constexpr int TRAINS = 8 /* so many a side are known at a time */, EACH = 41, RIDES = TRAINS * 2 * EACH; static constexpr double EVERY = 105;
    bool door(Trip& o, int64_t seed) const;      // of a passenger of the station: where from, or where to
    const Trip* at(int slot, double t, const Sky& sky);      // who belongs to this place in the list now, if anybody; kept until the round is over
    void forget() { kept.assign(size_t(slots()), {}); looked = INT64_MIN; }      // another day, chosen by hand
    vec3 about(const Trip& r, double t) const;      // where they are, as the crow flies: before their way is known
    float near(const Trip& r, vec3 e) const;      // how near that takes them to e
    static constexpr int CROSS = 1350 /* as many as in the film of October 2023, as People::FILMED: --crowd counts both */, BROADWAY = CROSS + 800, AMSTERDAM = BROADWAY + 200 /* these stay on the two avenues, whose pavements were too empty with the first alone; by eye, more of them in the evening (make): outside looks called them deserted */, THROUGH = AMSTERDAM + 170 /* in by one gate and through College Walk, to the other or to a door on campus */, STREAM = THROUGH + 120 /* friends who meet somewhere and stand together for a while: a place looks alive by groups near by and not by single people far off */, WALKS = STREAM + 320 /* the change of lectures: for some two minutes from door to door over College Walk and the plaza, nobody else at other times. With the seats' keys (2300) at most LOTS, for the numbers in make() */, LOTS = 5300, ROUND = 1200; static float sitting(const Moment& m); float rush(double t, const Sky& sky);      // how much of a change of lectures it is, 0 to 1
         // which part of the seats is taken
    static constexpr int BUNCH = 8;      // so many places of the stream leave by the same door within half a minute
    static int stream(uint32_t id) { const int lot = id < 100000 ? -1 : int((id - 100000) / 8 % LOTS); return lot >= STREAM && lot < WALKS ? int((id - 100000) / 8 / LOTS) * 1000 + (lot - STREAM) / BUNCH : -1; }      // which bunch between two lectures somebody belongs to, or -1
    static float lane(uint32_t id, float keep, float room) { return stream(id) < 0 ? clampf(room - .6f, 0, 2.2f) * keep : clampf(room - .8f, 0, 3.6f) * (1.3f * keep - .3f); }      // metres to the right of the way: who comes out of a door with thirty others spreads over the open plaza, or they are one knot; room: metres to the next wall
    std::vector<Goal> goals; std::vector<Seat> seats; std::vector<uint8_t> hard;      // hard: links of the map on which one gets stuck, because they cut a corner over a bed or through a gap that is too narrow (one in eleven): only taken where there is no other way
private:
    const Nav* nav = nullptr; std::vector<float> sum; std::vector<int> spots /* where one stands about */; struct Kept { int64_t round = INT64_MIN; bool on = false; Trip trip; }; std::vector<Kept> kept; bool make(int slot, int64_t round, double begin, const Sky& sky, Trip& r) const; int64_t change(double t, const Sky& sky, bool& brisk); bool stream(int slot, int64_t when, bool brisk, const Sky& sky, Trip& r) const; bool rider(int slot, int64_t train, Trip& r); struct Run { int64_t train = INT64_MIN; std::vector<Rider> all; } runs[TRAINS][2]; int stairs[2] = {-1, -1}; int64_t looked = INT64_MIN, due = INT64_MIN; bool quick = false; /* the change of lectures that t belongs to */ int door(Rng& r) const; int far(Rng& r, vec3 from, bool doors) const;
};
float kerbWait(const Nav& nav, vec3 p, vec2 d, double utc);      // people.cpp
// One way from place to place, looked for bit by bit: the same as Nav::way with the corners cut, to the last figure, however it is sliced.
struct WaySearch {
    void begin(const Nav& n, vec3 a, int from, int to, vec3 b, uint32_t seed, float pace, const std::vector<uint8_t>* hard = nullptr /* Timetable::hard */, double when = 0 /* they set out, by the shared clock: then the lights on the way are those of that time; 0: some 18 seconds at each */); bool busy() const { return stage != 0; }
    int run(int work);      // so much of it, some .04 microseconds each (natively); what is left over of `work`, or 0
    bool found = false; Timetable::Way way;      // when it is no longer busy
private:
    const Nav* nav = nullptr; const std::vector<uint8_t>* hard_ = nullptr; std::vector<float> g; std::vector<int> from_, touched; std::vector<std::pair<float, int>> heap; int stage = 0, a_ = -1, b_ = -1, left = 0, i = 0; uint32_t seed_ = 0; float pace_ = 1.35f; bool kerb = false; double when_ = 0; vec3 pa, pb; std::vector<vec3> raw; float far(int k) const;
};
int timetableTest();      // part of ONLINETEST=1
