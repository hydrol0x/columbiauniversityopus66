// The meshes of a cooked world on the graphics card: in slabs of a few megabytes, taken when something needs room and given back when nothing lies in them any more. One large buffer had to be as large as the worst place asked for,
// for good, and a driver may copy all of it whenever a piece is written into it while the card still reads.
// Corners lie there in 24 bytes (things) or 16 (squares of the still world, near and far) instead of 32 or 40, and lose nothing that was in the files: places in the steps in which they were cooked, pictures' places too.
#pragma once
#include "gl.h"
#include "world.h"
#include <cstdint>
#include <functional>
#include <map>
#include <string>
#include <vector>
extern bool gPacked;      // a cooked world is shown: its corners lie packed, and the programs that draw it know (Renderer::make)
struct Slabs {
    // A number says in which slab an index lies and which one it is there: so runs of the still world and versions of things go on being one number wherever they are listed
    static constexpr int PLACE = 22; static constexpr uint32_t NONE = ~0u; static uint32_t slabOf(uint32_t first) { return first >> PLACE; } static uint32_t placeOf(uint32_t first) { return first & ((1u << PLACE) - 1); }
    struct Spot { uint32_t at = NONE /* its first index */, ni = 0, v0 = 0, nv = 0, p0 = 0, np = 0, s0 = 0, ns = 0 /* lines of the two tables */; bool in() const { return at != NONE; } };
    enum Kind { THINGS, SQUARES, SHADES /* places alone, for shadow maps */ };
    // where a thing's mesh has its corner and how wide its steps are: 1 / 4096 m, and `s` times as much on top where a mesh is wider than 16 m
    struct Seat { int32_t o[3] = {0, 0, 0}; uint32_t s = 0; };
    // What goes to the card. things: Corner24; squares: Corner16, whose colours, slopes and tiles lie in a table beside them, each kind once, and in a second one the metres to the sides of the face (src/edges.cpp), tiers 1 and 2
    struct Mesh { std::vector<uint8_t> v; std::vector<uint32_t> table /* four numbers a row */; std::vector<uint64_t> sides; uint32_t nv = 0; Seat seat; };
    struct Raw { int32_t p[3]; uint32_t n; int32_t uv[2]; uint8_t c[4], e[4]; };      // a corner in whole numbers: as Ark::corners has it, and the far squares
    struct ThingsIn { int step = 0; size_t from = 0; int32_t lo[3], hi[3]; int64_t s = 1; }; static bool thingsBit(const Vtx* v, size_t n, Mesh& to, ThingsIn& p, size_t many);      // the same as things, so many corners at a time; true: there is more
    static void things(const Vtx* v, size_t n, Mesh& to); static void squares(const Raw* v, const uint64_t* sides, size_t n, bool far, Mesh& to); struct SquaresIn { size_t from = 0; std::vector<uint32_t> slot, slot2; }; static bool squaresBit(const Raw* v, const uint64_t* sides, size_t n, bool far, Mesh& to, SquaresIn& p, size_t many);      // the same, so many corners at a time; true: there is more
    static void squares(const Vtx* v, const uint64_t* sides, size_t n, Mesh& to); struct Place { uint16_t x, y, z, tile; }; static Place place(int32_t x, int32_t y, int32_t z);      // of a far square, in its steps
    struct Gaps {      // what is free, by where it begins
        std::map<uint32_t, uint32_t> free; void give(uint32_t at, uint32_t n); bool take(uint32_t n, uint32_t& at); uint32_t most() const { uint32_t m = 0; for (auto& f : free) m = std::max(m, f.second); return m; } };
    struct Slab { GLuint vao = 0, vb = 0, ib = 0, table = 0, side = 0; int shelf = 0; bool wide = false /* indices of four bytes */; uint32_t nv = 0, ni = 0, rows = 0, used = 0; Gaps v, i, t, s; };

    Slabs(Kind kind, uint32_t corners, uint32_t indices, uint32_t rows, bool wide = false) : kind(kind), corners(corners), indices(indices), rows(rows), wide(wide) {}
    static bool large; /* so are the large buffers of a world that was not cooked */ static bool turned();      // put() turns every triangle, its last corner to the front, and while they are drawn the first one counts (shares.cpp); with small programs whoever calls put() has done so
    bool put(Spot& s, Mesh& m, const uint32_t* i, uint32_t ni, int shelf = 0);      // false: the card has no more room. shelf: only meshes of one shelf share a slab, for they are drawn together
    void drop(Spot& s); void clear();
    int sparse(const std::function<bool(int)>& leave = nullptr) const; bool thin(size_t slab) const;      // a slab that holds so little that the others could take it in, but none that is to be let be; -1: none
    int avoid = -1;                                                             // put() leaves this one alone and takes no new one: while it is being emptied
    void bind(size_t slab) const;                                              // its vertex array, and on the units TABLE and TABLE + 1 its tables
    GLenum any();                                                               // one of them, be it empty: to compile programs with; says how wide its indices are
    GLenum type(size_t slab) const { return of[slab].wide ? GL_UNSIGNED_INT : GL_UNSIGNED_SHORT; } size_t size(size_t slab) const { return of[slab].wide ? 4 : 2; }
    void draw(const std::vector<uint32_t>& first, const std::vector<GLsizei>& n);      // runs of triangles, slab by slab, in each in their order
    static constexpr int TABLE = 16, ROW = 512, SIDES = 2;                                  // the unit of the table: beyond those the fragment shaders use; rows of it in one line of the picture; for so many rows a slab has room for one of the second table
    size_t bytes = 0 /* taken */, held = 0 /* of it in use */; bool sides = false; std::vector<Slab> of; Kind kind; uint32_t corners, indices, rows; bool wide; uint32_t room(int shelf) const { return kind != THINGS ? indices : indices / 16 * (shelf == 0 ? 17 : (shelf & 3) == 1 ? 20 : (shelf & 3) == 2 ? 10 : 16); }      // of things: a trunk has 3.6 numbers for each corner, a sheet of leaves 1.6
    static size_t all();                                                        // bytes of all of them together
private:
    size_t take(uint32_t nv, uint32_t ni, uint32_t rows, bool wide, int shelf); void give(size_t k);
};
// Where gCan.first is set the first corner counts all the time (shares.cpp), but for what is drawn while one of these stands: its flat values differ from corner to corner, and its triangles have not been turned
struct LastCorner { LastCorner(); ~LastCorner(); };
