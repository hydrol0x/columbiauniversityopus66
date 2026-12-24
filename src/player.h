// The walker: how a person moves over the campus, and where the eye is. What others draw and play (person.*, footsteps) they read from Walker, once a frame.
#pragma once
#include "bvh.h"
#include "world.h"
struct Camera;
struct Walker {
    vec3 feet, vel;                      // where the soles are, in metres; how fast they go, metres a second (vel.z in the air)
    float heading = 0, view = 0, pitch = 0;      // radians, 0 looks along +X, anticlockwise: where the hips point, where the eyes look
    float speed = 0;                     // over the ground, metres a second
    float walk = 0, jog = 0, sprint = 0, crouch = 0;     // how much of each: walk + jog + sprint is 0 standing and 1 on the move; crouch 0 upright, 1 down
    enum Stand { GROUND, RISING, FALLING }; Stand stand = GROUND; bool onGround() const { return stand == GROUND; }
    float air = 0;                       // seconds since the ground was left, 0 on it
    bool jumped = false, landed = false; float landSpeed = 0;     // true in the one frame in which it happens; landSpeed (metres a second, downwards) keeps the last value
    float sinceLand = 9, jumpIn = 0;     // seconds since that landing; seconds since the jump was asked for, while the knees still bend, else 0
    float slope = 0;                     // rise per metre in the direction of travel (of the hips when standing); steps count as the slope of the flight
    vec3 normal{0, 0, 1};                // of the ground
    float step = 0;                      // height of the step taken in this frame, up is positive, 0 on the level
    float phase = 0, stride = 1.4f;      // the walking cycle, 0..1: at 0 the left heel touches down, at .5 the right one; it goes on by distance / stride (metres for two steps)
    int foot = -1;                       // the foot that touches down in this frame: 0 left, 1 right, else -1
    uint32_t footfalls = 0, jumps = 0, landings = 0; bool leftFoot = false;      // the same as counters that only go up, for whoever does not look at every frame; leftFoot: which foot came down last
    int mat = M_SIDEWALK;                // Mat of the surface underfoot (world.h)
    bool first = true, flying = false;   // first person: the eye is in the head; flying: nobody to be seen or heard
    float eye = 1.70f;                   // height of the eye over the soles, as it is in this frame
    float ground = 0;                    // height of the ground without its steps, for hips and camera; feet.z is the true floor
    float camera = 0;                    // metres from the camera to the head, 0 in first person: hide the body when it is under about .5
};
struct Intent { float ahead = 0, aside = 0, up = 0; bool run = false, jump = false; float yaw = 0, pitch = 0; };     // what the player wants, from keys or from a script
struct Player {
    World* w = nullptr; Bvh col; Walker s; vec3 eyeAt;      // col: what one bumps into; the id of a triangle is its Mat, 255 for unseen ones
    void build(World& w);                                    // collision, from the finished world
    void teleport(float x, float y, float yawDeg);
    void fly(bool on);
    void update(const Intent& in, float dt);
    void look(Camera& c) const;                              // puts the camera where the eye is
    // the walker's own ground probe and pushing out of walls, also for the robot
    float floorAt(vec3 p, float up, float down) const; float ceilingOver(vec3 p) const; bool shellAt(vec3 p) const; vec3 slide(vec3 p, vec3 d) const; bool freeAt(vec3 p) const;
private:
    float vz = 0, bob = 0, from = 0, tried = 0; bool any = false, jumpHeld = false; vec3 good; void report(const Intent& in, vec3 was, float dt);
};
int reachMap(Player& me, float x, float y, vec2 lo, vec2 hi, const char* file);      // where one can walk to, for tools: REACH=file with --walk
float floorUnder(vec3 p, float up, float down);      // the floor below p, looked for from so much above it to so much below it; -1e9: none. One ray against the collision mesh.
