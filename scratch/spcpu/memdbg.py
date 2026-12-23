# temporary: more steps of memory
p='src/statics.cpp'; s=open(p).read()
s=s.replace('    chunks.clear(); shade.clear(); cells.clear();','    rss("T blocks built"); chunks.clear(); shade.clear(); cells.clear();')
s=s.replace('    { const double t3 = nowSeconds();','    rss("T static sent"); { const double t3 = nowSeconds();')
s=s.replace('    std::vector<uint32_t> di; std::vector<vec3> dp;','    rss("T corners sent"); std::vector<uint32_t> di; std::vector<vec3> dp;')
s=s.replace('    size_t a[LEVELS + 1] = {}','    rss("T depth sent"); size_t a[LEVELS + 1] = {}')
open(p,'w').write(s)
p='src/render.cpp'; s=open(p).read()
s=s.replace('    uploadStatic(w, vtxLayout);\n','    uploadStatic(w, vtxLayout); rss("T static done");\n')
s=s.replace('    fprintf(stderr, "models: %zu tris','    rss("T models sent"); { size_t u = 0, uv = 0, ui = 0; for (size_t k = 0; k < w.protos.size(); k++) if (w.inst[k].empty()) { u++; for (auto& l : w.protos[k].lod) uv += l.v.size(), ui += l.i.size(); } fprintf(stderr, "unused models %zu: %zu verts %zu tris\\n", u, uv, ui / 3); std::vector<std::pair<size_t, std::string>> q; for (size_t k = 0; k < w.protos.size(); k++) { size_t b = 0; for (auto& l : w.protos[k].lod) b += l.v.size() * 32 + l.i.size() * 4; q.push_back({b, w.protos[k].name + " x " + std::to_string(w.inst[k].size())}); } std::sort(q.rbegin(), q.rend()); for (int k = 0; k < 60; k++) fprintf(stderr, "PROTO %.1f MB %s\\n", q[k].first * 1e-6, q[k].second.c_str()); }\n    fprintf(stderr, "models: %zu tris')
open(p,'w').write(s)
p='src/main.cpp'; s=open(p).read()
s=s.replace('static void dropMeshes(World& w) {','''static size_t jsz(const Json& j) { size_t n = sizeof(Json) + j.s.capacity(); for (auto& a : j.a) n += jsz(a); for (auto& a : j.o) n += jsz(a.second) + 32 + a.first.capacity(); return n; }
static void dropMeshes(World& w) {
    { size_t gr = 0, bs = 0, gi = 0, in = 0; for (auto& g : w.ground) gr += g.second.capacity() * sizeof(SurfTri); for (auto& b : w.bld) for (auto& f : b.surf) bs += f.p.capacity() * 12 + sizeof f; for (auto& g : w.gIdx) gi += g.capacity() * 4 + 24; for (auto& v : w.inst) in += v.capacity() * 40; fprintf(stderr, "WORLD ground %zu MB, curbs %zu, edges %zu, colTri %zu, gAll %zu, gIdx %zu, surfaces of buildings %zu, inst %zu, feat %zu, terrain %zu\\n", gr >> 20, w.curbFaces.capacity() * 12 >> 20, w.edges.capacity() * sizeof(GroundEdge) >> 20, w.colTri.capacity() * 12 >> 20, w.gAll.capacity() * 36 >> 20, gi >> 20, bs >> 20, in >> 20, jsz(w.feat) >> 20, (w.terrain.nearG.z.size() + w.terrain.farG.z.size() + w.terrain.parkG.z.size()) * 4 >> 20); }''',1)
s=s.replace('buildCollision(a); dropMeshes(a.w); int fw','rss("renderer ready"); buildCollision(a); rss("collision"); dropMeshes(a.w); rss("dropped"); int fw')
s=s.replace('static void tick() {','static void tick() {\n    { static int n = 0; if (++n == 30) rss("running"); if (n == 200 && getenv("PASSTIME")) exit(0); }',1)
open(p,'w').write(s)
