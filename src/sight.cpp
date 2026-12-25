#include "sight.h"
#include "switches.h"
bool Sight::load(Renderer&, const std::string&) { return false; }
void Sight::look(vec3) {}
bool Sight::known() { return false; }
bool Sight::still(uint32_t) { return true; }
bool Sight::group(uint32_t, uint32_t) { return true; }
bool Sight::box(vec3, vec3) { return true; }
uint32_t Sight::turn() { return 0; }
#ifndef __EMSCRIPTEN__
int seeBake(int, char**) { return 1; }
#endif
