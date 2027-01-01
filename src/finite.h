#pragma once
#include <cstdint>
#include <cstring>
// -ffast-math promises the compiler that there is no NaN and no infinity: it takes std::isfinite() for always true, and "fabs(x) < 5000" can let a NaN pass. Where one can really come in (from the network, the page,
// the graphics card), the bits are asked. volatile: the compiler may not reason its way round the question.
inline bool isNumber(float f) { uint32_t b; memcpy(&b, &f, 4); const volatile uint32_t v = b; return (v & 0x7f800000u) != 0x7f800000u; }
inline bool isNumber(double f) { uint64_t b; memcpy(&b, &f, 8); const volatile uint64_t v = b; return (v & 0x7ff0000000000000ull) != 0x7ff0000000000000ull; }
