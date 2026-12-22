#include "world.h"
#include <cstdio>
int main() { static World w; loadWorld(w); buildKit(w); loadModels(w); buildGround(w); for (auto p : {vec2{0,-32.6f},{0,-29},{0,-20},{0,0},{29.65f,0},{33,0},{40,0},{-29.65f,0},{0,29.8f},{0,34},{25,-17},{17,-25},{25,-20}}) printf("%.1f %.1f terrain %.2f ground %.2f street %.2f\n", p.x, p.y, w.terrain.at(p.x,p.y), w.groundZ(p.x,p.y), w.streetZ(p.x,p.y)); for (auto& s : w.stairR) if (std::fabs(s.r[0]) < 30 && s.r[1] < -30 && s.r[1] > -70) printf("stair %.2f %.2f %.2f %.2f\n", s.r[0], s.r[1], s.r[2], s.r[3]); }
