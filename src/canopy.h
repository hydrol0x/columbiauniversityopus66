// Shade of the trees in leaf in the light of the probes (canopy.cpp). The baked volumes know buildings and ground only, since a crown is bare in January and full in July.
#pragma once
#include "seasons.h"
#include <future>
struct Renderer; vec3 leafColour(const struct CrownAt& c, const Foliage& f);      // light thrown back and let through, together
typedef unsigned int GLuint;
struct CrownAt { int form; vec3 p; float cs, sn, sx, sz; int kind; float seed; vec3 tint; };
#include <memory>
struct Canopy {
    typedef CrownAt Crown; struct Card { vec3 p; float area; };      // a crown is a form (square metres of leaf at a few hundred places) set down somewhere
    std::vector<std::vector<Card>> forms; std::vector<Crown> crowns; void build(const World& w);
    struct Net { int nx = 0, ny = 0, nz = 0; vec3 org, cell; std::vector<float> dense; std::vector<vec3> col; std::vector<int> top, low; };      // leaf area that a ray meets to the metre, colour of the leaves, highest and lowest layer of each column that holds any
    bool fill(Net& n, float day) const;
    void keep(int g, const struct Volume& v); void show(Renderer& R, float day); bool ahead(float day, float ms); std::vector<uint8_t> green; /* of each day of the year, from 1 on: does any tree have leaves or blossoms? Of a cooked world, whose crowns come only when they are needed */ bool wanted(float day) const { return green.empty() || day < 1 || day + 1 >= float(green.size()) || green[size_t(day)] || green[size_t(day) + 1]; }      // the volumes as they were baked; what the trees leave of them on this day
    GLuint floor = 0; vec4 floorR;      // of the open sky over the ground, the share that the crowns leave (gtao.frag); where it lies: corner, 1 / size
    GLuint tex[2] = {0, 0};      // what the bounce needs to know: colour that the leaves add, share of the bounce that is left (bounce.frag)
private:
    friend struct Cook; struct Base { int nx = 0, ny = 0, nz = 0; vec3 org, cell; std::vector<uint8_t> S; } base[2]; float shown = -1; bool bare[2] = {true, true}; std::vector<float> ground[2]; const World* world = nullptr; float asked = -1; struct Made { std::vector<uint8_t> S, C, F; bool any = false; } made[2]; struct Task; std::shared_ptr<Task> task; bool work(float day, double until = 1e300); void send(Renderer& R); std::future<void> job;      // last, so that it ends before what it works on goes
};
