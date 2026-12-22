// dump OUT.bin LODDIST: triangles of the buildings that have their own file: pos(3) mat col tag  -- light, single thread
#include "campus.h"
void runOwn(World& w, int order);
int main(int c, char** a) {
    setAssetRoot("."); World w; w.cityRadius = 0; double t = nowSeconds(); if (!loadWorld(w)) return 1; buildKit(w); loadModels(w); buildGround(w); footprints(w); size_t i0 = w.st.i.size(), v0 = w.st.v.size(); size_t ct = w.colTri.size(); std::vector<size_t> n0; n0.resize(5000, 0); for (size_t k = 0; k < w.inst.size(); k++) n0[k] = w.inst[k].size();
    runOwn(w, 0); fprintf(stderr, "static triangles %zu, %.1fs\n", (w.st.i.size() - i0) / 3, nowSeconds() - t);
    FILE* f = fopen(a[1], "wb"); auto put = [&](vec3 p, const Vtx& v, Tint q, float tag) { float o[8] = {p.x, p.y, p.z, float(v.mat), v.c[0] * q.r / 255.f, v.c[1] * q.g / 255.f, v.c[2] * q.b / 255.f, tag}; fwrite(o, 4, 8, f); };
    for (size_t i = i0; i < w.st.i.size(); i++) { auto& v = w.st.v[w.st.i[i]]; put(v.p, v, {}, 0); }
    size_t tot = 0; for (size_t k = 0; k < w.inst.size(); k++) if (w.inst[k].size() > n0[k]) { auto& P = w.protos[k]; int l = std::min(P.nlod - 1, atoi(a[2])); const Mesh& g = P.lod[l]; size_t n = w.inst[k].size() - n0[k]; tot += n * g.i.size() / 3; fprintf(stderr, "  %-14s x%-4zu lod tris %zu %zu %zu  r %.2f\n", P.name.c_str(), n, P.lod[0].i.size() / 3, P.lod[1].i.size() / 3, P.lod[2].i.size() / 3, P.radius); for (size_t j = n0[k]; j < w.inst[k].size(); j++) { auto& in = w.inst[k][j]; for (uint32_t i : g.i) { auto& v = g.v[i]; bool useI = v.ex[1] > 128; put(instXf(in, v), v, useI ? Tint{in.c[0], in.c[1], in.c[2]} : Tint{}, float(k + 1)); } } }
    fprintf(stderr, "instanced triangles %zu; floors to stand on %zu\n", tot, (w.colTri.size() - ct) / 3); fclose(f);
    if (getenv("NEAR")) { float x, y; sscanf(getenv("NEAR"), "%f,%f", &x, &y); for (auto& b : w.bld) if (b.lo.x < x + 25 && b.hi.x > x - 25 && b.lo.y < y + 25 && b.hi.y > y - 25) { printf("bin %d %s z %.1f..%.1f lo %.2f %.2f hi %.2f %.2f\n", b.bin, b.name.c_str(), b.z0, b.z1, b.lo.x, b.lo.y, b.hi.x, b.hi.y); for (auto& q : b.surf) if (q.t != 'W' && q.t != 'w') { printf("  %c", q.t); for (auto& v : q.p) printf(" (%.1f,%.1f,%.1f)", v.x, v.y, v.z); printf("\n"); } } }
    if (c > 3) for (int i = 3; i + 1 < c; i += 2) printf("ground %s %s: %.2f\n", a[i], a[i + 1], w.groundZ(atof(a[i]), atof(a[i + 1])));
}
