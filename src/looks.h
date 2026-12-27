// Four things that the work for the browser changed in the picture outdoors. In the program for the desktop each of them is out, and the picture is the one that was there before; "--looks shade,kept,eye,people" (or all, none) puts them in, together or by itself.
// In a browser all are in. They hold for a whole run: the texts of the programs depend on them. In rooms the shade and the eye are always the new ones, for there was nothing before.
//   shade   the sun's shadow from two lots of looks, for what stands close and for what stands far off, with an edge for each (light.frag)
//   kept    shadow maps that lie round the walker and are kept (the switch of the same name, sunmaps.cpp)
//   eye     Butler's windows light up one after the other at dusk (facade.glsl)
//   people  long hair lies over a coat and a scarf and not in them (person.vert). Skin, eyes, hands and the camera's ear for faces, which once hung on this, are the same for all since the landing of 27 December
#pragma once
#include <string>
enum { LOOK_SHADE = 1, LOOK_KEPT = 2, LOOK_EYE = 4, LOOK_PEOPLE = 8, LOOK_ALL = 15 };
int looks(); bool setLooks(const std::string& names); std::string lookDefs();      // setLooks before the world is loaded
