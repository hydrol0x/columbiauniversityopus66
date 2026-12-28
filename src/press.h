// From the pixels of a picture to what the graphics card reads: colour and height laid together, all smaller levels, blocks of four by four pixels. A browser does it beside the page (src/press_module.cpp, web/loader-worker.js), every other program in
// render.cpp; both are this one text, compiled with the same flags, so that a layer is the same to the byte wherever it was made.
#pragma once
#include <cstddef>
#include <cstdint>
#include <vector>
struct Press { int size = 0; bool bc = false; int kind = 0 /* 0 colours, 1 slopes, 2 leaves */; bool gloss = false; /* see below */ };
std::vector<size_t> pressLevels(int size, bool bc);                                 // where each level begins, one after the other, and at last where all ends
void pressHeight(std::vector<uint8_t>& im, const uint8_t* high, int step);          // colours: the height is what is opaque of them; high: a number every `step` bytes, or null
void pressLean(std::vector<uint8_t>& im, int kind);                                 // slopes: roughness into red and blue, x into opacity
std::vector<uint8_t> pressHalf(const std::vector<uint8_t>& s, int n);               // half as wide and high
void pressRow(const std::vector<uint8_t>& im, int s, int by, uint8_t* o, int kind); // one row of blocks
// im: w x w pixels, four bytes each, is used up; out: all levels of the layer. gloss: relief comes back as roughness where it is too far away to be seen: what averaging the slopes takes away is added to the lobe (alpha^2 + slope variance), so joints cannot glitter.
void pressLayer(std::vector<uint8_t>& im, int w, const Press& p, std::vector<uint8_t>& out);
// What comes finished from beside the page is a "file" with this before its levels
struct PressHead { char mark[4] = {'L', 'A', 'Y', 'R'}; uint16_t size = 0; uint8_t bc = 0, etc = 0, kind = 0, gloss = 0, none[2] = {0, 0}; }; static_assert(sizeof(PressHead) == 12);
bool pressed(const std::vector<uint8_t>& file, const Press& p, size_t bytes);       // is it that, and what was asked for?
