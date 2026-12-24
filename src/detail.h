// fine-grain sheets for close views (detail.cpp, shaders/detail.glsl)
#pragma once
#include "world.h"
enum { DT_STONE, DT_GRANITE, DT_SAND, DT_ASPHALT, DT_CLAY, DT_PAINT, DT_SOIL, N_DETAIL };
extern const char* const kDetailName[N_DETAIL]; extern const float kDetailTile[N_DETAIL];      // millimetres after which a sheet repeats
void detailSheet(int which, int size, std::vector<uint8_t>& col, std::vector<uint8_t>& nrm);      // RGBA: colour factor times .30 (sRGB) and height; normal and roughness
struct Detail { int sheet; float zoom, bump, tone, calm = 0; }; Detail detailOf(int mat);      // which sheet a material shows close up, how much it is enlarged, and the strength of its relief and tones
