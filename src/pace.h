// Where the processor's time goes while one walks: PACETEST=FILE plays a list of steps in the real window and prints the longest pictures of each and what was slow in them (pace.cpp, docs/TECHNICAL.md).
#pragma once
namespace pace {
extern bool on;                     // off in every ordinary start: then mark() is never called
void mark(const char* name);        // what this thread has worked since the last mark goes to this name; null: to "before the picture"
void begin(); void end();           // round one picture
void section(const char* name);     // the pictures from here on are counted under this name
void dry();                         // from now on nothing is drawn: without a graphics card the processor would draw, and that hid everything else
void table();
}
