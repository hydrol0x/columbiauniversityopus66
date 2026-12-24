// The still world by the size of its pieces (pieces.cpp): what is smaller than two or three pixels at its distance is left out.
#pragma once
#include "world.h"
// key: the triangles by cell (first) and in the order they were built (second). Gives each a tier by the size of the piece it belongs to, puts the tiers of a cell one behind the other and leaves cell << 2 | tier in first.
const float kPieceFar[4] = {1e9f, 340, 180, 100};      // metres at which each tier ends: pieces over .9 m stay, then those to .9, .45 and .24 m
void byPiece(const Mesh& m, std::vector<std::pair<uint64_t, uint32_t>>& key);
