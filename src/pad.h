// The first gamepad that is plugged in, in the browser too.
#pragma once
struct Pad { float lx = 0, ly = 0, rx = 0, ry = 0; bool a = false, b = false, x = false, y = false, fast = false, stick = false, hand = false /* left bumper */, pull = false /* left trigger */, up = false, down = false, left = false, right = false /* the cross */; bool any() const { return a || b || x || y || fast || stick || hand || pull || up || down || left || right || lx * lx + ly * ly > .06f || rx * rx + ry * ry > .06f; } };      // sticks -1..1, right and down positive
bool readPad(Pad& p);
