// Which key does what: every single key can be changed on the page "Keys" of the menu. The program goes on asking for the key that a thing has from the start (GLFW_KEY_V for the next weather); keymap::at says which key of the
// keyboard that is now. Two things never share a key: whoever is given the key of another changes places with it. And the short notice that says what a key has just changed in the world, and how to take it back.
#pragma once
#include "panel.h"
namespace keymap {
int at(int key);                                   // the key to ask for; any that cannot be changed is itself
bool can(int key);                                 // can this one be changed?
int single(const std::string& word);               // "V", "Tab": that key, if it can be changed, else 0
int first(const std::string& words);               // "C, wheel": C
std::string name(int key);                         // what is printed on the key that does this now
std::string shown(const std::string& words);       // a label of the menu ("V", "R"), as it is now
std::string line(const std::string& text);         // the same in a line of help: "M for the map, T for day, hour and weather"
std::string hint(const std::string& keys);         // the keys of a thing, a second line after "|" for who plays with a gamepad, where {A} {B} {X} {Y} {RT} are its buttons: as it is now
bool give(int key, int to);                        // false: that key cannot be had
void reset(); bool changed(); void load(); void save();      // kept with the settings of the menu
void page(bool alone);                             // what is missing on the page "Keys", and the page "Gamepad"; alone: not in the browser
}
namespace notice {
void say(const std::string& what, const std::string& back = "");      // what has changed; how it comes back
void draw(std::vector<float>& v, int w, int h, float dt, panel::Text text);
const std::string& last();                         // for tests
}
int controlsTest();                                // CONTROLSTEST=1: keys, notices, gamepad and the first guess of the quality, without a window
