// Programs that are compiled beside the walk (warm.cpp). warmBegin: after init(), before the first frame; warmEnd: before the window goes.
#pragma once
struct Renderer; struct GLFWwindow; void warmBegin(Renderer& r, GLFWwindow* win); void warmEnd();
