// The still world farther off than some tens of metres: each square of 64 m as one light mesh in three steps, which nobody can tell from the full one at its distance (docs/FAR.md). It goes through the same shaders as all else.
#pragma once
#include "core.h"
#include "render.h"
#include <cstdint>
#include <functional>
#include <string>
struct Renderer;
struct Distant {
    static bool load(Renderer& r, const std::string& file);      // false: there is none
    static bool on();                                            // it is there, and the switch "distant" is on
    static void look(Renderer& r, const Camera& c);              // once a frame, before all lists: which squares are far, in which step, and what has to be brought to the card
    static bool takes(int cell);                                 // Renderer::cells: all of this square is drawn from here, none of its runs
    static float upTo(int cell);                                 // of the others: only runs that reach nearer than this many metres, what lies beyond is drawn from here; 1e9: all of them
    static bool covers(int cell, float nearest, int tier);       // there is such a square, on the card or not, and it is fine enough for eyes from so many metres on: the cook leaves the light version of this cell out
    static bool ready(Renderer& r, const Camera& c);             // at the start, step by step: all squares round the eye, and those that show above the roofs, are on the card if they have no other version
    static void places(FILE* f);      // PACKLIST (nearby.cpp): where each square lies
    static void gate(Renderer& r, const Camera& c, std::vector<std::string>& files);      // the coarsest steps for which ready() waits when somebody comes in at c (Renderer::gateLists)
    static bool around(Renderer& r, const vec4 pl[6], vec3 eye, bool atOnce);      // a picture from another place is to be drawn (Occluder::look has been there): asks for the squares it shows; true: they are there
    static void stand(Renderer& r, const vec4 pl[6], const Camera& c);      // into a picture from another place: the squares that have no other version
    static bool has(uint32_t proto, uint32_t range);             // this group of parts is in the mesh of a square: never, parts stay copies of their models at every distance
    static void draw(Renderer& r, const vec4 pl[6], const Camera& c);                        // into the picture
    static void cast(Renderer& r, const float* lvp, const vec4 pl[6], int step);             // into a shadow map: the still world of all squares between the planes, near and far; step: 0 fine to 2 coarse; below zero: only squares whose full version is not there, for whoever draws that himself
    struct All; static void programs(Renderer& r); static void small(Renderer& r, const Camera& c); static int shades(const std::string& from, const std::string& to); static int lighten(const std::string& from, const std::string& to);      // far.blk and the squares of a world for telephones
    static void some(const std::string& dir, size_t many, const std::function<void(const std::vector<Slabs::Raw>&, const std::vector<uint64_t>&)>& f);      // the coarsest step of so many squares, for a test (corners.cpp)
    static int make(int argc, char** argv); static bool read(const std::string& dir, World& w, struct Player& me, Renderer& r, const char* kind, struct Full& f, std::vector<Ink>* ink, const std::function<bool(size_t, int)>& want);
};
int cornersMake(int argc, char** argv);                          // --corners COOKED OUT: programs and meshes of a cooked world for tools/check_corners.js (corners.cpp)
int shadesMake(int argc, char** argv);                           // --shades DIR OUT: from the squares in DIR what throws their shadows, OUT/shade0.blk for telephones and OUT/shade1.blk
int farMake(int argc, char** argv);                              // --far DIR3 OUT: writes OUT/far.blk and OUT/squarefar000.blk and so on, the same for all tiers, and then their shades
