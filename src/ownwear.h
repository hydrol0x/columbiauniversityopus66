// What somebody has on, as hair meets it (ownwear.cpp)
#pragma once
#include "core.h"
#include "headmath.h"
#include <functional>
struct PersonDraw;
void wearKeep(int part, int build, int kind /* 0 clothes, 1 bags, 2 caps, 3 the hair under a cap (only for its edge) */, const std::vector<vec3>& tri);      // while the bodies are loaded: three places for each triangle
uint32_t wearKey(const PersonDraw& d);      // changes when hair has to be laid anew
void wearOver(const PersonDraw& d, vec3 head /* the bone of the head on this body */, std::vector<head::Skin>& skin, const std::vector<uint8_t>& kinds, std::vector<head::Free>& v, std::vector<uint32_t>& i, const std::vector<uint32_t>& tie /* head::Cooked::tie */, uint32_t beard /* from here on in i it is neither hair nor beard */, int flags);      // hair comes to lie on the clothes, and under a cap
bool personWears(int part, const PersonDraw& d);      // person.cpp
