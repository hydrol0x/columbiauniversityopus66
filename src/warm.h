// Programs that are compiled beside the start and the walk (warm.cpp). warmBegin: before init(), with ready() true from then on; warmWait: the ones that every picture needs stand; warmEnd: before the window goes.
#pragma once
struct Renderer; struct GLFWwindow; void warmBegin(Renderer& r, GLFWwindow* win); void warmWait(); void warmEnd(); extern void (*gWarmTold)(int made, int of);      // called after each program that is made before the first picture (render.cpp, warmStill)
int warmLeft();        // browser: programs for classes of materials that have been wanted and are not in use yet
int warmMaking();      // of these the ones that the driver is at
#ifndef __EMSCRIPTEN__
void warmReady(Renderer& r);      // a world that lies ready (cook.cpp), once its first block is there: the driver is handed all programs that the first picture needs and makes several beside each other while the rest is read
#include <string>
std::string progsEnd();      // render.cpp: the picture stands; a line for the log
#endif
