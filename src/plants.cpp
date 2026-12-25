#include "plants.h"
#include "render.h"
bool Plants::load(Renderer&, const std::string&) { return false; }
bool Plants::on() { return false; }
void Plants::look(Renderer&, const Camera&) {}
float Plants::from(uint32_t) { return 1e9f; }
void Plants::draw(Renderer&, const vec4*, const Camera&) {}
void Plants::cast(Renderer&, const float*, const vec4*) {}
#ifndef __EMSCRIPTEN__
int plantsMake(int, char**) { return 1; }
#endif
