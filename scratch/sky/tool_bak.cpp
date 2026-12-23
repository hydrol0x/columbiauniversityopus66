#include "render.h"
#include <cstdlib>
// tool PRESET WIDTH OUT.pak  |  tool late DIR T OUT.f32 (DIR/assets/bake/sky_overcast.pak)
int main(int c, char** v) { if (!strcmp(v[1], "late")) { setAssetRoot(v[2]); SkyMap s; if (!loadSky("overcast", s)) return 1; float t = float(atof(v[3])); vec3 q{.20f, .345f, .56f}; if (t > 0) lateSky(s, t, {std::pow(q.x, t), std::pow(q.y, t), std::pow(q.z, t)}); FILE* f = fopen(v[4], "wb"); int h[2] = {s.w, s.h}; fwrite(h, 4, 2, f); for (uint32_t u : s.px) { vec3 a = unrgb9e5(u); fwrite(&a, 4, 3, f); } fclose(f); printf("light %.2f %.2f %.2f  E %.2f %.2f %.2f\n", s.light.x, s.light.y, s.light.z, s.avgE.x, s.avgE.y, s.avgE.z); return 0; }
  int W = atoi(v[2]), H = W / 4; for (int k = 0; k < kPresetCount; k++) if (!strcmp(kPresets[k].id, v[1])) bakeSky(k, W, H, v[3]); }
