#include "campus.h"
#include <cstdio>
int main() { static World w; loadWorld(w); buildKit(w); loadModels(w); buildGround(w); runOwn(w, 0); for (size_t k = 0; k < w.protos.size(); k++) { auto& n = w.protos[k].name; for (auto& i : w.inst[k]) if (i.p.x < -10 && i.p.x > -31 && i.p.y > 5 && i.p.y < 31 && (n == "low_grate" || n.compare(0, 3, "win") == 0)) printf("%s %.2f %.2f %.2f yaw %.2f\n", n.c_str(), i.p.x, i.p.y, i.p.z, i.yaw); } }
