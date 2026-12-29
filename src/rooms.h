// What lies behind the windows: which window looks into which room, what kind of room it is, and when its lamps burn (rooms.cpp). The pictures of the rooms are made by tools/blender/rooms.py, shaders/rooms.glsl looks into them.
#pragma once
#include "world.h"
enum RoomUse : uint8_t { R_OFFICE, R_CLASS, R_LAB, R_LIBRARY, R_DORM, R_HOME, R_STAIR, R_LOBBY, R_USES };
struct Room {
    float x0 = 0, w = 4, z0 = 0, h = 3, depth = 5, dir = 0;      // left end along the wall, width, floor, height, depth; dir: yaw of the wall
    uint16_t pic = 0; bool flip = false; RoomUse use = R_OFFICE; uint8_t paint = 0; int storey = 0 /* building and floor, for halls whose lamps are switched by the floor; 0: by the room */; float seed = .5f /* of its first window */, glass = 0 /* m2 of pane */; vec3 at, out; bool hall = false /* behind a door: no blinds, whatever the pane was painted with */, always = false, film = true /* its lamps follow the seed in the lights that are matched with the films */;
};
extern std::vector<Room> gRooms;                  // number 0 is nobody's
float roomBusy(RoomUse use, float hour);          // share of such rooms with a light on
vec3 roomLamp(const Room& r, size_t id, bool dated, float hour, float lit, int plan = -1 /* of a house one can walk into: 1 it burns, 0 it is dark (burning.inl) */);      // colour and strength of its lamps, black if they are off. An ordinary office has 1
void hallPane(World& w, vec3 p, float yaw, float hw, float hh, float seed = .31f);      // a pane in a door (middle, half width and height): the building's hall is seen behind it (rooms.cpp). Lights over a pair of leaves: one for each leaf
void assignRooms(World& w);                       // call when all windows stand
