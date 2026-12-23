#include "world.h"
static void noRiver(World&) {}
#define riversidePlant(w) noRiver(w)
#include "trees.cpp"
int main() { World w; loadWorld(w); buildGround(w); buildTrees(w); for (size_t k = 0; k < w.protos.size(); k++) if (w.protos[k].name.rfind("tree_", 0) == 0 || w.protos[k].name.rfind("trefar", 0) == 0) { float zz[3] = {0,0,0}; for (int l = 0; l < 3; l++) for (auto& v : w.protos[k].lod[l].v) zz[l] = std::max(zz[l], v.p.z); for (auto& i : w.inst[k]) if (i.p.x > -90 && i.p.x < -30 && i.p.y > -60 && i.p.y < -20) printf("%s %.1f %.1f %.1f scale %.2f  tops %.1f %.1f %.1f\n", w.protos[k].name.c_str(), i.p.x, i.p.y, i.p.z, i.scale, zz[0], zz[1], zz[2]); } }
