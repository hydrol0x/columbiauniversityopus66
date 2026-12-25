// What can be seen from where one stands, worked out beforehand (--see DIR): for every square of 16 m that one can walk, the places (cubes of 8 m) in which an eye there sees anything. By places and not by pieces, so one file serves
// all tiers and stays good when the world is cooked again. Whoever draws something asks with its box, so trees, far squares and people are served as walls are. Only for the picture: what casts a shadow may well be out of sight.
#pragma once
#include "core.h"
#include <cstdint>
#include <string>
struct Renderer;
struct Sight {
    static bool load(Renderer& r, const std::string& file);      // false: there is none, and everything is as if nothing were known
    static void look(vec3 eye);                                  // once a frame, before all lists; works only when another square is entered
    static bool known();                                         // something is known of the place where the eye is, and the switch "seen" is on
    static bool still(uint32_t piece);                           // Renderer::chunks; true also where nothing is known
    static bool group(uint32_t proto, uint32_t range);           // Renderer::pg[proto].r[range]
    static bool box(vec3 lo, vec3 hi);                           // anything else: far squares, pictures of plants, people, letters
    static uint32_t turn();                                      // another number each time that the answers change
};
int seeBake(int argc, char** argv);                              // --see DIR [tier]: writes DIR/seen.blk
