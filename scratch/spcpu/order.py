def rep(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:80]); return s.replace(a,b)
p='src/render.cpp'; s=open(p).read()
s=rep(s,'''// resident memory at each step of the start, with PASSTIME set
void rss(const char* what) {      // memory held now, and the most ever held''','''// with PASSTIME set: memory held now and the most ever held, at each step of the start
void rss(const char* what) {''')
s=rep(s,'double t1 = nowSeconds(); uploadWorld(w); rss("world uploaded"); loadGrass(w);','double t1 = nowSeconds(); loadGrass(w);')
s=rep(s,'''    rss("occluder, mirror"); fprintf(stderr, "gpu setup''','''    rss("occluder, mirror"); uploadWorld(w); rss("world uploaded"); fprintf(stderr, "gpu setup''')
s=rep(s,'''void Renderer::uploadWorld(World& w) {
    auto& m = w.st;''','''// The meshes go to the graphics card last, and each is let go of as soon as it is there: from then on they would only cost memory.
static void drop(Mesh& m) { std::vector<Vtx>().swap(m.v); std::vector<uint32_t>().swap(m.i); }
void giveBack() {
#ifdef __GLIBC__
    malloc_trim(0);
#endif
}
void Renderer::uploadWorld(World& w) {
    auto& m = w.st;''')
i=s.index('    glGenVertexArrays(1, &vaoS); glBindVertexArray(vaoS);'); j=s.index('\n',s.index('if (nGlass) { glGenVertexArrays(1, &vaoG)'))+1
s=s[:i]+'''    std::vector<std::pair<uint64_t, uint32_t>>().swap(key); glGenVertexArrays(1, &vaoS); glBindVertexArray(vaoS); glGenBuffers(1, &iboS); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, iboS); stillBuffer(GL_ELEMENT_ARRAY_BUFFER, idx.size() * 4, idx.data()); std::vector<uint32_t>().swap(idx);
    { double t0 = nowSeconds(); static const bool off = getenv("NOCORNERS"); std::vector<uint64_t> ed = off ? std::vector<uint64_t>(m.v.size(), 0u) : findCorners(w); std::vector<uint32_t>().swap(m.i); GLuint b; glGenBuffers(1, &b); glBindBuffer(GL_ARRAY_BUFFER, b); stillBuffer(GL_ARRAY_BUFFER, ed.size() * 8, ed.data()); glEnableVertexAttribArray(5); glVertexAttribPointer(5, 4, GL_UNSIGNED_SHORT, 1, 8, (void*)0); fprintf(stderr, "corners %.2fs\\n", nowSeconds() - t0); }
    const size_t nv = m.v.size(); glGenBuffers(1, &vboS); glBindBuffer(GL_ARRAY_BUFFER, vboS); stillBuffer(GL_ARRAY_BUFFER, nv * 32, m.v.data()); vtxLayout(); drop(m);
    nGlass = int(w.gl.i.size()); if (nGlass) { glGenVertexArrays(1, &vaoG); glBindVertexArray(vaoG); GLuint b[2]; glGenBuffers(2, b); glBindBuffer(GL_ARRAY_BUFFER, b[0]); stillBuffer(GL_ARRAY_BUFFER, w.gl.v.size() * 32, w.gl.v.data()); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b[1]); stillBuffer(GL_ELEMENT_ARRAY_BUFFER, w.gl.i.size() * 4, w.gl.i.data()); vtxLayout(); } drop(w.gl); giveBack(); rss("still world sent");
'''+s[j:]
s=rep(s,'        group(k); ni += w.inst[k].size();\n','        for (auto& l : P.lod) drop(l); w.inst[k].shrink_to_fit(); group(k); ni += w.inst[k].size();\n')
s=rep(s,'stillBuffer(GL_ELEMENT_ARRAY_BUFFER, pi.size() * 4, pi.data()); vtxLayout();','stillBuffer(GL_ELEMENT_ARRAY_BUFFER, pi.size() * 4, pi.data()); npi = pi.size(); std::vector<uint32_t>().swap(pi); giveBack(); vtxLayout();')
s=rep(s,'pi.size() / 3, npv, npv * 32e-6 + pi.size() * 4e-6','npi / 3, npv, npv * 32e-6 + npi * 4e-6')
s=rep(s,'nt, m.v.size(), chunks.size(), w.protos','nt, nv, chunks.size(), w.protos')
s=rep(s,'#include "render.h"\n','#ifdef __linux__\n#include <malloc.h>\n#endif\n#include "render.h"\n')
open(p,'w').write(s)
p='src/render.h'; s=open(p).read(); s=rep(s,'void rss(const char* what);','void rss(const char* what); void giveBack();      // freed memory back to the system, where that has to be asked for'); open(p,'w').write(s)
p='src/main.cpp'; s=open(p).read()
i=s.index('// once the GPU and the collision tree have their copies'); j=s.index('static void enter(App& a')
s=s[:i]+'''// what only the building of the world needs, and nothing afterwards
static void dropPlans(World& w) { std::vector<GroundEdge>().swap(w.edges); std::vector<vec3>().swap(w.curbFaces); std::vector<vec3>().swap(w.colTri); w.feat = {}; for (auto& b : w.bld) std::vector<Building::Surf>().swap(b.surf); w.gAll.shrink_to_fit(); giveBack(); }
'''+s[j:]
s=rep(s,'a.r.dayForced = gDay; buildCollision(a); dropMeshes(a.w); int fw','a.r.dayForced = gDay; dropPlans(a.w); int fw')
s=rep(s,'buildAll(a.w, city); a.r.init(a.w); enter(a, 0, scale)','buildAll(a.w, city); buildCollision(a); a.r.init(a.w); enter(a, 0, scale)')
s=rep(s,'    a.r.init(a.w);\n','    if (shotList.empty() && !speed) { buildCollision(a); rss("collision"); }      // needs the meshes, which init() gives away\n    a.r.init(a.w);\n')
s=rep(s,'{ dropMeshes(a.w); rss("meshes dropped");','{ dropPlans(a.w); rss("ready");')
s=rep(s,'if (speed) { dropMeshes(a.w);','if (speed) { dropPlans(a.w);')
s=rep(s,' std::vector<vec3>().swap(a.w.colTri);\n}','\n}')
open(p,'w').write(s)
p='src/bvh.h'; s=open(p).read(); s=rep(s,'const std::vector<uint32_t>& ids);  // three vertices per triangle','const std::vector<uint32_t>& ids, uint32_t leaf = 3);  // three vertices per triangle; so many of them share a box'); open(p,'w').write(s)
p='src/bvh.cpp'; s=open(p).read(); s=rep(s,'const std::vector<uint32_t>& ids) {','const std::vector<uint32_t>& ids, uint32_t leaf) {'); s=rep(s,'if (m <= 3)','if (m <= leaf)'); s=rep(s,'nodes.reserve(n + 64);','nodes.reserve(n * 3 / leaf + 64);'); open(p,'w').write(s)
p='src/main.cpp'; s=open(p).read(); s=rep(s,'a.col.build(std::move(v), {});','a.col.build(std::move(v), {}, 6);'); open(p,'w').write(s)
