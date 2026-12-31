// Read before every source file when the program is built for Windows (CMakeLists.txt): the few things that are named or done otherwise there.
#pragma once
#include <stdlib.h>
#ifndef APIENTRY
#define APIENTRY __stdcall      // glcorearb.h would read all of windows.h for this one word, and windows.h takes near, far, small and hundreds of other words away from everybody
#endif
static inline int setenv(const char* name, const char* value, int over) { return !over && getenv(name) ? 0 : _putenv_s(name, value); }
static inline int getloadavg(double*, int) { return -1; }
static inline int unsetenv(const char* name) { return _putenv_s(name, ""); }
