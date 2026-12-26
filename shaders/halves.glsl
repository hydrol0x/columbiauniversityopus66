// Two half floats in a whole number: OpenGL ES 3 can do it by itself, OpenGL 3.3, as Macs have it, cannot.
#ifndef GL_ES
uint halfOf(float v) { uint f = floatBitsToUint(v); int e = int(f >> 23 & 255u) - 112; uint s = f >> 16 & 0x8000u; return e <= 0 ? s : e >= 31 ? s | 0x7bffu : s | uint(e) << 10 | (f >> 13 & 0x3ffu); }
float ofHalf(uint h) { uint e = h >> 10 & 31u; float v = e == 0u ? 0. : uintBitsToFloat((e + 112u) << 23 | (h & 0x3ffu) << 13); return (h & 0x8000u) != 0u ? -v : v; }
uint packHalf2x16(vec2 v) { return halfOf(v.x) | halfOf(v.y) << 16; }
vec2 unpackHalf2x16(uint v) { return vec2(ofHalf(v & 0xffffu), ofHalf(v >> 16)); }
#endif
