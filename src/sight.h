// What can be seen from where one stands, worked out beforehand (--see DIR): for every square of 16 m that one can walk, the places (cubes of 8 m) in which an eye there sees anything. By places and not by pieces, so one file serves
// all tiers and stays good when the world is cooked again. Whoever draws something asks with its box, so trees, far squares and people are served as walls are. Only for the picture: what casts a shadow may well be out of sight.
#pragma once
#include "core.h"
#include <cstdint>
#include <string>
struct Renderer; struct Inst;
struct Sight {
    static bool load(Renderer& r, const std::string& file);      // false: there is none, and everything is as if nothing were known
    static bool split(const std::string& dir, vec3 gate);        // while a tier is cooked: what is known round the gate into seen.blk, for whoever comes in, the rest into seenrest.blk, which look() takes in when it has come
    static void look(vec3 eye);                                  // once a frame, before all lists; works only when another square is entered
    static void grouped(uint32_t proto);                         // from Renderer::group: the groups of this model are new
    static bool known();                                         // something is known of the place where the eye is, and the switch "seen" is on
    static bool still(uint32_t piece);                           // Renderer::chunks; true also where nothing is known
    static bool group(uint32_t proto, uint32_t range);           // Renderer::pg[proto].r[range]
    static const uint32_t* groups(uint32_t proto, size_t& n);    // all groups of a model that are seen, in their order; null: not known, each is to be asked with its box
    static bool box(vec3 lo, vec3 hi);                           // anything else: far squares, pictures of plants, people, letters
    static void tight(uint32_t proto, uint32_t range, vec3& lo, vec3& hi);      // the box of a group, and of one copy, as narrow as they really are; left as it is where that is not known
    static void tight(uint32_t proto, const Inst& i, vec3& lo, vec3& hi);
    static constexpr float MOST = 1.5f;                          // reach() at the most
    static float reach();                                        // finer versions of things reach so many times farther than they would without: what is saved is spent there
    static uint32_t turn();                                      // another number each time that the answers change
private:
    static void ask(vec3 eye);
    template <class Answer> static bool work(Answer& a, size_t portion);
};
struct Player; int seeWalk(Renderer& r, Player& me, const std::string& out);      // MISSING=OUT: a way over the campus, each picture with and without
int seeBake(int argc, char** argv);                              // --see DIR [threads x0,y0,x1,y1 minutes]: writes DIR/seen.blk, or goes on with it; --see DIR test N: looks from N chance places whether anything is missing
