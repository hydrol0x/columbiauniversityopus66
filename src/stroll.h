// The walks of those whose player has logged out (docs/ONLINE.md, "Logged out"). Where somebody is follows from their number, from when and where they were left, and from the clock: a pure function, so that every browser shows
// the same without the server saying anything, whenever it looks. Time is cut into legs: in each one goes from one stop on the campus paths to the next and stands there until the leg is over. Whole numbers name the stops, and what is
// computed with fractions is computed by the same program everywhere; nothing here may depend on frames, on the order of things or on what was asked before.
#pragma once
#include "nav.h"
struct Stroll {
    struct Who { int id = 0; double since = 0; vec3 from; float heading = 0; };      // unix seconds; where they stood then
    struct Stop { vec3 p; float yaw = 0; int node = -1; };
    enum Pose : uint8_t { IDLE, LEAN, POCKETS, PHONE, CALL, POSES };
    struct Leg {      // one walk with the rest after it
        int no = -1; double begin = 0, end = 0, go = 0 /* sets off */, come = 0 /* stands again */; Stop a, b; float v = 0, len = 0, skip = 0, in = 0, out = 0 /* how far they turn before and after it */; uint8_t pose = IDLE, before = IDLE; std::vector<vec4> way /* w: how far it is from the start, uphill counts for more */;
    };
    struct At { vec3 p; float yaw = 0, v = 0, slope = 0; float rest = -1 /* seconds since they stopped, -1 on the way */, left = 0 /* seconds until they go on */; uint8_t pose = IDLE; };
    bool open(const Nav& n);                             // finds the stops; the map must stay
    bool ready() const { return nav && !spots.empty(); }
    int leg(const Who& w, double t) const;               // which one they are on at that time
    void plan(const Who& w, int no, Leg& out) const;     // finds the way: up to some milliseconds
    At at(const Leg& l, double t) const;
    int spot(int id, int no) const; Stop stop(int id, int no) const;
    static double begin(int id, int no);
    std::vector<std::vector<int>> spots;                 // nodes of the map, by places
private:
    const Nav* nav = nullptr; int first(const Who& w) const;
};
