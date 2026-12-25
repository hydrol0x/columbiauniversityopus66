// How a player looks: the JSON of docs/ONLINE.md ("look") turned into the person the engine draws.
#pragma once
#include <string>
struct PersonDraw;
bool lookDraw(const std::string& json, PersonDraw& d);      // body, hair, clothes and colours; place, pose and face stay as they are. false: not a look, d is unchanged
