// The still world by the size of its pieces (pieces.cpp): what is smaller than a pixel and a half at its distance is left out.
#pragma once
#include "world.h"
const float kPieceMax[4] = {0, .9f, .45f, .24f};      // tiers: pieces over .9 m (they stay always), then those up to .9, .45 and .24 m
const float kPieceLeast = 1.5f;                       // pixels of the picture shown
const int kPieceShade[4] = {4, 4, 3, 3};              // the first shadow map that does without a tier: a texel of the fourth map (3) is .7 m wide
// tri: the n triangles of one cell in the order they were built (second). Puts the tiers of the cell one behind the other and leaves cell << 2 | tier in first. ties: pairs (later, earlier) that lie in one plane, as places in tri: what is drawn
// later is seen there, so the earlier one never goes to a tier behind that of the later one. Returns how many stay in a nearer tier for that.
size_t byPiece(const Mesh& m, std::pair<uint64_t, uint32_t>* tri, size_t n, std::vector<std::pair<uint32_t, uint32_t>>& ties);
