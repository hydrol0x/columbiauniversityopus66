// How the camera is carried. The mouse turns the aim, and the walker walks by the aim; the picture follows it: at once, softly, or like a small camera worn on the body.
#pragma once
#include "render.h"
#include "player.h"
struct CamFeel {
    enum { DIRECT, SMOOTH, BODY }; int mode = DIRECT; float strength = .6f;      // strength 0..1; at 0 every kind is as DIRECT
    void turn(Camera& c, const Walker& s, float dt);      // c comes in as the aim and goes out as the picture sees it: direction, roll, angle of view
    void shift(Camera& c, const Walker& s, float dt) const;      // then, when the camera stands in its place: what the mass of the camera does to it
    float lens() const { return mode == BODY ? strength : 0; }      // bulging picture, darker corners, slower exposure (post.frag)
    void reset() { on = false; }
private:
    struct Spring { float x = 0, v = 0; void step(float to, float w, float z, float h) { v += (w * w * (to - x) - 2 * z * w * v) * h; x += v * h; } };
    bool on = false; Spring yaw, pitch, roll, kick, px, py; float aimY = 0, aimP = 0, zoneY = 0, zoneP = 0, effort = 0, breath = 0, clock = 0, vx = 0, vy = 0;
};
