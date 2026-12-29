#pragma once
// Benches of College Walk: each long tree bed is notched on the side of the walk, a floor of brick 3.9 m long and 1.5 m deep with the bench in it. Measured on the owner's photographs of April, November and December 2026.
// The notches begin 3.55 m from the corner of the bed at the plaza and follow every 11.7 m, five to a bed, alike on both sides of the drive.
#include <cmath>
namespace walkbay {
const float HALF = 1.95f, DEEP = 1.5f, YN = -94.5f, YS = -115.f, X[10] = {-101.3f, -89.6f, -77.9f, -66.2f, -54.5f, 52.9f, 64.6f, 76.3f, 88.f, 99.7f};      // YN, YS: outer face of the northern and of the southern beds
inline bool in(float x, float y, float more = 0) { if (!((y < YN + .01f && y > YN - DEEP - more) || (y > YS - .01f && y < YS + DEEP + more))) return false; for (float c : X) if (std::fabs(x - c) < HALF + more) return true; return false; }
}
