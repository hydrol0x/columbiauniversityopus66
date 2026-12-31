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
void held(long& now, long& most);      // megabytes this program has asked for, in memory or put out to the disk: what Windows ends it for
void memory(long& all, long& free, long& may);      // megabytes of the machine: built in, free, and how much more all programs together may still ask for
void quietConsole();      // a click into the black window no longer holds the program up at its next line
void watched();      // the thread that calls is the one where() looks at
std::string where();      // which files and places of the program that thread is in, innermost first; from another thread, when it gives no answer
void fallen(void (*tell)(const char* how, const char* at));      // called once when the program crashes, before it goes
bool put(const char* from, const char* to);      // rename that takes the place of an older file
}
