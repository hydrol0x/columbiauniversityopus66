// The Cathedral of St John the Divine is spread over several files: b_cathedral.cpp the west front, b_cathedral_nave.cpp the rest of the church, b_close.cpp the houses and grounds.
#pragma once
#include "gothic.h"
namespace cath {
void west(World& w);
float closeZ(float x, float y);      // bare ground of the close, b_close.cpp
// a part built at real size round its own origin, in three levels; unlike wk::proto it keeps what the stone's shader is told in uv and ex
inline void part(World& w, const std::string& name, float d0, float d1, float rad, const std::function<void(MeshBuilder&, int)>& f, bool shadow = true, bool collide = false) {
    if (w.proto(name) >= 0) return; Proto q; q.name = name; q.nlod = 3; q.dist[0] = d0; q.dist[1] = d1; q.dist[2] = 1e9f; q.radius = rad; q.shadow = shadow; q.collide = collide; size_t n[3]; for (int l = 0; l < 3; l++) { MeshBuilder b; f(b, l); n[l] = b.i.size() / 3; q.lod[l].v = std::move(b.v); q.lod[l].i = std::move(b.i); } if (getenv("CATHTRIS")) fprintf(stderr, "%-16s %7zu %7zu %7zu triangles\n", name.c_str(), n[0], n[1], n[2]); w.addProto(std::move(q));
}
}
