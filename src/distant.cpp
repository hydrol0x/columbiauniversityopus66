#include "distant.h"
#include "render.h"
bool Distant::load(Renderer&, const std::string&) { return false; }
bool Distant::on() { return false; }
void Distant::look(Renderer&, const Camera&) {}
bool Distant::takes(int) { return false; }
bool Distant::has(uint32_t, uint32_t) { return false; }
void Distant::draw(Renderer&, const vec4*, const Camera&) {}
void Distant::cast(Renderer&, const float*, const vec4*, int) {}
#ifndef __EMSCRIPTEN__
int farMake(int, char**) { return 1; }
#endif
