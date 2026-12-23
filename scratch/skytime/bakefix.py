p='src/bake.cpp'; s=open(p).read()
def r(a,b,must=True):
    global s
    if b in s: return
    if a not in s:
        if must: print('NOT FOUND',a[:100])
        return
    s=s.replace(a,b,1)
r('#include "stb_image.h"\n','#include "stb_image.h"\n#include "bounce.h"\n')
r("struct Job { int pre; vec3 sun, L; bool on; SkyMap sky; float lamps; };","struct Job { std::string name; vec3 sun, L; bool on; SkyMap sky; float lamps; };")
r("Job j; const Preset& P = kPresets[k]; j.pre = k;","Job j; const Preset& P = kPresets[k]; j.name = P.id;")
r("kPresets[J[k].pre].id, v); }","J[k].name, v, !bSky); }")
r("static Probe operator*(Probe p, float s)","""// Which cells of a grid can ever be asked: those around anything that is drawn. The others keep the value of the cell before them, which costs nothing in the file.
static std::vector<uint8_t> asked(World& w, const Grid& g) {
    std::vector<uint8_t> a(g.n(), 0); const float step = std::min(g.cell.x, g.cell.z) * .7f; auto mark = [&](vec3 p) { if (p.x < g.org.x - g.cell.x || p.y < g.org.y - g.cell.y || p.z < g.org.z - g.cell.z || p.x > g.org.x + g.cell.x * (g.nx + 1) || p.y > g.org.y + g.cell.y * (g.ny + 1) || p.z > g.org.z + g.cell.z * (g.nz + 1)) return; g.tri(p, [&](size_t j, float) { a[j] = 1; }); };
    auto face = [&](vec3 A, vec3 B, vec3 C) { vec3 n = cross(B - A, C - A); const float l = length(n); if (l > 1e-9f) n = n * (1 / l); const int N = std::min(4000, std::max(1, int(std::ceil(std::max(length(B - A), std::max(length(C - A), length(C - B))) / step)))); for (int i = 0; i <= N; i++) for (int j = 0; j <= N - i; j++) { const vec3 p = A + (B - A) * (float(i) / N) + (C - A) * (float(j) / N); for (float o : {-.95f, 0.f, .95f}) mark(p + n * o); mark(p + vec3{0, 0, .9f}); } };
    auto& m = w.st; for (size_t i = 0; i + 2 < m.i.size(); i += 3) face(m.v[m.i[i]].p, m.v[m.i[i + 1]].p, m.v[m.i[i + 2]].p);
    for (size_t k = 0; k < w.protos.size(); k++) { auto& P = w.protos[k]; for (int l = 0; l < P.nlod; l++) { const Mesh& q = P.lod[l]; if (P.tree || P.foliage) { std::vector<vec3> some; for (size_t i = 0; i < q.v.size(); i += 7) some.push_back({float(i), 0, 0}); for (auto& in : w.inst[k]) for (vec3 i : some) { const vec3 p = instXf(in, q.v[size_t(i.x)]); mark(p); mark(p + vec3{.5f, .5f, .6f}); mark(p - vec3{.5f, .5f, .4f}); } } else if (l == P.nlod - 1) for (auto& in : w.inst[k]) for (size_t i = 0; i + 2 < q.i.size(); i += 3) face(instXf(in, q.v[q.i[i]]), instXf(in, q.v[q.i[i + 1]]), instXf(in, q.v[q.i[i + 2]])); } }
    std::vector<uint8_t> b = a; for (size_t i = 0; i < a.size(); i++) if (a[i]) { const int x = int(i % g.nx), y = int(i / g.nx % g.ny), z = int(i / g.nx / g.ny); if (x) b[i - 1] = 1; if (x < g.nx - 1) b[i + 1] = 1; if (y) b[i - g.nx] = 1; if (y < g.ny - 1) b[i + g.nx] = 1; if (z) b[i - size_t(g.nx) * g.ny] = 1; if (z < g.nz - 1) b[i + size_t(g.nx) * g.ny] = 1; } return b;      // and one more all round, for coarser and finer models of the same thing
}
static void trim(const std::string& path, const std::vector<uint8_t>& a, int st) { std::vector<uint8_t> r; if (!packRead(path, r) || r.size() != 48 + a.size() * st) return; for (size_t i = 1; i < a.size(); i++) if (!a[i]) memcpy(&r[48 + i * st], &r[48 + (i - 1) * st], size_t(st)); packWrite(path, r, st); }
static Probe operator*(Probe p, float s)""")
r("int bake(World& w, const std::string& id) {\n    if (id == \"open\")","""int bake(World& w, const std::string& id) {
    const Grid near{0, 0, 0, {-190, -330, 37.5f}, {2, 2, 1.6667f}, {}, {}, {}, {}}; if (id == "trim") {      // the files that exist already
        for (int gi : {0, 1}) { Volume v; if (!loadVolume(assetPath("assets/light/gi" + std::to_string(gi)), "overcast", v)) continue; Grid g; g.nx = v.nx; g.ny = v.ny; g.nz = v.nz; g.org = v.org; g.cell = v.cell; const auto a = asked(w, g); size_t n = 0; for (auto q : a) n += q; fprintf(stderr, "gi%d: %zu of %zu cells are ever asked\\n", gi, n, a.size()); const std::string t = assetPath("assets/light/gi" + std::to_string(gi) + "_"); trim(t + "open.pak", a, 4); for (const char* q : {"overcast", "golden", "clear", "dusk", "summer", "sky", "lamps"}) trim(t + q + ".pak", a, 6); } return 0; }
    if (id == "basis") { if (int e = bake(w, "basis_sky")) return e; return bake(w, "basis_sun"); }
    if (id == "open")""")
s=s.replace("    const Grid near{0, 0, 0, {-190, -330, 37.5f}, {2, 2, 1.6667f}, {}, {}, {}, {}}; if (id","    if (id")
r("std::vector<int> pre; for (int k = 0;","const bool bSky = id == \"basis_sky\", bSun = id == \"basis_sun\"; std::vector<int> pre; for (int k = 0;")
r("if (pre.empty()) {","if (pre.empty() && !bSky && !bSun) {")
r("    Grid G[2]; G[1] =","""    if (bSky) { Job j; j.name = "sky"; j.on = false; j.lamps = 0; j.sky.sh[0] = j.sky.sh[2] = {.5f, .5f, .5f}; J.push_back(j); j.name = "lamps"; j.sky.sh[0] = j.sky.sh[2] = {}; j.lamps = BASE_LAMPS; J.push_back(j); }      // each part of the light alone, at strength one (bounce.h)
    if (bSun) for (int k = 0; k < SUNS; k++) { Job j; j.name = "sun" + std::to_string(k); j.sun = sunPlace(k); j.L = vec3{1, 1, 1} * BASE_SUN; j.on = true; j.lamps = 0; J.push_back(j); }
    Grid G[2]; G[1] =""")
r("float gc = getenv(\"BAKECELL\") ? float(atof(getenv(\"BAKECELL\"))) : 2.f;","float gc = getenv(\"BAKECELL\") ? float(atof(getenv(\"BAKECELL\"))) : bSun ? 4.f : 2.f; if (bSun) G[1] = {59, 75, 11, {-708, -900, 4}, {24, 24, 12}, {}, {}, {}, {}};")
r("            for (size_t k = 0; k < J.size(); k++) { Volume v;","            if (bSun) { saveSuns(w, g, gi); continue; }\n            for (size_t k = 0; k < J.size(); k++) { Volume v;",False)
r("        for (size_t k = 0; k < J.size(); k++) { Volume v;","        if (bSun) { saveSuns(w, g, gi); continue; }\n        for (size_t k = 0; k < J.size(); k++) { Volume v;")
r("int bake(World& w, const std::string& id) {\n","""static void saveSuns(World& w, const Grid& g, int gi) {      // sun<gi>.pak: head, which cells are there, then for every place of the sun six bytes a cell as in saveVolume
    const auto a = asked(w, g); const size_t n = g.n(); size_t c = 0; for (auto q : a) c += q; std::vector<uint8_t> r(48 + (n / 8 / 6 + 1) * 6, 0); const size_t h0 = r.size(); int h[3] = {g.nx, g.ny, g.nz}; memcpy(&r[0], h, 12); memcpy(&r[12], &g.org, 12); memcpy(&r[24], &g.cell, 12); for (size_t i = 0; i < n; i++) if (a[i]) r[48 + i / 8] |= uint8_t(1 << (i & 7));
    r.resize(h0 + c * 6 * SUNS); uint8_t* q = &r[h0]; auto u8 = [](float f) { return clampf(f * 255 + .5f, 0, 255); }; for (int k = 0; k < SUNS; k++) for (size_t i = 0; i < n; i++) if (a[i]) { const vec3 d = g.D[k][i], b = g.B[k][i]; for (int j = 0; j < 3; j++) q[j] = coarse(int(u8(((&d.x)[j] + 2) / 4)), 6); packLight(b, q + 3); q += 6; }
    packWrite(assetPath("assets/light/sun" + std::to_string(gi) + ".pak"), r, 6); fprintf(stderr, "sun%d: %zu of %zu cells kept\\n", gi, c, n);
}
int bake(World& w, const std::string& id) {
""")
open(p,'w').write(s)
