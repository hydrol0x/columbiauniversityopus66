// Corners that are the same in everything a pass reads need not be worked out twice (weld.cpp). alike: for each of n things the first one that is equal to it.
#pragma once
#include "core.h"
#include <functional>
std::vector<uint32_t> alike(size_t n, const std::function<uint64_t(size_t)>& hash, const std::function<bool(size_t, size_t)>& same); uint64_t hashOf(const void* p, size_t n, uint64_t h = 14695981039346656037ull);
std::vector<uint32_t> neighbours(const std::vector<uint32_t>& index, size_t corners, int K = 20); float corners(const std::vector<uint32_t>& index, size_t n, int K);
