// Streets of Manhattanville north of the detailed ground: roads, kerbs, pavements and yards from tools/cook_north.py. Parked cars, lamps and markings follow by themselves.
#include "campus.h"
bool northBox(float x, float y) { return y > 640 && y < 980 && x < 180 && x > (y < 700 ? -300 : -340); }      // here horizon.cpp leaves out its coarse land
void northGround(World& w) {      // called by loadWorld before the ground is indexed
    Reader r; if (!readFile(assetPath("assets/world/north_ground.bin"), r.d)) { fprintf(stderr, "missing assets/world/north_ground.bin\n"); return; }
    int n = r.get<int>(); for (int k = 0; k < n; k++) { std::string s = r.str(); int t = r.get<int>(); auto& v = w.ground[s]; size_t v0 = v.size(); v.resize(v0 + size_t(t)); if (t) memcpy(&v[v0], &r.d[r.p], size_t(t) * sizeof(SurfTri)); r.p += size_t(t) * sizeof(SurfTri); }
    n = r.get<int>(); for (int k = 0; k < n; k++) { float q[8]; for (float& f : q) f = r.get<float>(); for (vec3 p : {vec3{q[0], q[1], q[2]}, vec3{q[4], q[5], q[6]}, vec3{q[4], q[5], q[7]}, vec3{q[0], q[1], q[3]}}) w.curbFaces.push_back(p); }
}
