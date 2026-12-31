// What kept.cpp asks of the system, on Windows (winfile.cpp): windows.h itself stays out of the other files.
#pragma once
#include <cstddef>
#include <cstdint>
#include <string>
namespace winfile {
const uint8_t* map(const char* path, size_t& length);      // the whole file, to read; nullptr: it is not there or empty
void unmap(const uint8_t* p);
double freeBytes(const char* folder);      // -1: not known
std::string program();      // the file this program was started from
bool runs(int pid);
bool put(const char* from, const char* to);      // rename that takes the place of an older file
}
