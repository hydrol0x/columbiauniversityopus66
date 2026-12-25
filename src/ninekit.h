// Parts that stretch: every corner is an anchor times the half size of the copy plus an offset, so that frames keep their width (instXf, gbuffer.vert).
#pragma once
#include "world.h"
namespace {
struct Kit : MeshBuilder {                                      // corners are anchor * half size + offset, as in facade.cpp
    int useInst = 0; struct P { float a, o; };
    uint32_t kv(vec3 off, float ax, float az, vec3 n, Mat m) { Vtx t; t.p = off; t.n = packN(normalize(n)); t.u = ax; t.v = az; t.c[0] = tint.r; t.c[1] = tint.g; t.c[2] = tint.b; t.mat = m; t.ex[0] = 128; t.ex[1] = useInst ? 255 : 0; t.ex[2] = 255; t.ex[3] = 0; v.push_back(t); return uint32_t(v.size() - 1); }
    struct C { P x; float y; P z; };
    void q4(C a, C b, C c, C d, vec3 n, Mat m) { uint32_t k[4]; C q[4] = {a, b, c, d}; for (int j = 0; j < 4; j++) k[j] = kv({q[j].x.o, q[j].y, q[j].z.o}, q[j].x.a, q[j].z.a, n, m); i.insert(i.end(), {k[0], k[1], k[2], k[0], k[2], k[3]}); }
    void bx(P x0, P x1, P z0, P z1, float y0, float y1, Mat m, int skip = 0) {       // skip: 1 left, 2 right, 4 top, 8 bottom
        q4({x0, y0, z0}, {x1, y0, z0}, {x1, y0, z1}, {x0, y0, z1}, {0, -1, 0}, m); if (!(skip & 1)) q4({x0, y1, z0}, {x0, y0, z0}, {x0, y0, z1}, {x0, y1, z1}, {-1, 0, 0}, m); if (!(skip & 2)) q4({x1, y0, z0}, {x1, y1, z0}, {x1, y1, z1}, {x1, y0, z1}, {1, 0, 0}, m);
        if (!(skip & 4)) q4({x0, y0, z1}, {x1, y0, z1}, {x1, y1, z1}, {x0, y1, z1}, {0, 0, 1}, m); if (!(skip & 8)) q4({x0, y1, z0}, {x1, y1, z0}, {x1, y0, z0}, {x0, y0, z0}, {0, 0, -1}, m); }
};
void part(World& w, const char* nm, int nlod, float d0, float d1, float d2, const std::function<void(Kit&, int)>& f, bool shadow = false) {
    Proto p; p.name = nm; p.nlod = nlod; p.dist[0] = d0; p.dist[1] = d1; p.dist[2] = d2; p.shadow = shadow; p.collide = false; p.radius = 1.6f;
    for (int l = 0; l < nlod; l++) { Kit k; f(k, l); Inst t{}; t.scale = 1; t.hw = 1; t.hh = 1; for (size_t q = 0; q + 2 < k.i.size(); q += 3) { vec3 a = instXf(t, k.v[k.i[q]]), b = instXf(t, k.v[k.i[q + 1]]), c = instXf(t, k.v[k.i[q + 2]]), n = unpackN(k.v[k.i[q]].n); if (dot(cross(b - a, c - a), n) < 0) std::swap(k.i[q + 1], k.i[q + 2]); } p.lod[l].v = k.v; p.lod[l].i = k.i; } w.addProto(std::move(p));
}
}
