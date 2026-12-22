// The ordinary houses of the blocks (area_blocks.cpp). street.cpp hands every house without a model of its own over to
// blockHouse first; what that turns down (colleges, churches, post-war buildings) keeps the plain front of street.cpp.
#pragma once
#include "roads.h"
using ShopRow = std::function<void(const Face& f, float g0, float g1, float top, const std::vector<std::pair<float, float>>& spans)>;      // sign boards, awnings and lamps over the shop windows
bool blockHouse(World& w, Building& b, const std::vector<Rd>& rd, const std::vector<vec2>& shops, const ShopRow& shopRow);
