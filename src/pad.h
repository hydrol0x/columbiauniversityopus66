// The first gamepad that is plugged in, in the browser too.
#pragma once
struct Pad { float lx = 0, ly = 0, rx = 0, ry = 0; bool a = false, b = false, x = false, y = false, fast = false, stick = false; };      // sticks -1..1, right and down positive
bool readPad(Pad& p);
