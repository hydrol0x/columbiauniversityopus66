// Pictures packed four by four pixels to a block, which the graphics card reads as they are: in a quarter of the memory. Computers know DXT (S3TC), telephones ETC2; both have blocks of 16 bytes with opacity and of 8 without.
#pragma once
#include <cstdint>
extern bool gEtc;      // this card has ETC2 and not DXT
unsigned packedForm(bool srgb, bool alpha);                                  // what OpenGL calls it
void packBlock(uint8_t* out, const uint8_t* rgba /* 16 pixels, row by row */, bool alpha, int mode /* STB_DXT_NORMAL or STB_DXT_HIGHQUAL */, bool slopes = false /* red and blue are roughness, green and opacity the slopes */);
