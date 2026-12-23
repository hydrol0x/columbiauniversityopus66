def rep(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:110]); return s.replace(a,b)
p='src/render.cpp'; s=open(p).read()
i=s.index('void Renderer::uploadWorld(World& w) {\n'); j=s.index('    auto& m = w.st; size_t nt = m.i.size() / 3; std::vector<std::pair<uint64_t, uint32_t>> key(nt);',i)
new='''// The meshes of all models go up one by one before anything else is loaded, and each is freed at once: textures and maps then fill the room that they leave. Only the coarsest version of a thing stays until the mirror map is made.
void Renderer::sendModels(World& w) {
    pg.assign(w.protos.size(), {}); kindP.clear(); for (auto& P : w.protos) kindP.push_back(P.foliage ? 2 : P.tree ? 1 : P.vehicle ? 3 : 0); size_t npv = 0, npi = 0; std::vector<uint8_t> need(w.protos.size()); for (size_t k = 0; k < need.size(); k++) need[k] = !w.inst[k].empty() || !w.protos[k].name.compare(0, 11, "fall_leaves") /* placed anew with every day: seasons.cpp */; for (size_t k = 0; k < need.size(); k++) if (need[k]) for (int l = 0; l < w.protos[k].nlod; l++) npv += w.protos[k].lod[l].v.size(), npi += w.protos[k].lod[l].i.size();
    glGenVertexArrays(1, &vaoP); glBindVertexArray(vaoP); glGenBuffers(1, &vboP); glBindBuffer(GL_ARRAY_BUFFER, vboP); stillBuffer(GL_ARRAY_BUFFER, npv * 32, nullptr); glGenBuffers(1, &iboP); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, iboP); stillBuffer(GL_ELEMENT_ARRAY_BUFFER, npi * 4, nullptr); npv = npi = 0; std::vector<uint32_t> pi;
    for (size_t k = 0; k < w.protos.size(); k++) {
        auto& P = w.protos[k]; for (int l = 0; l < 3; l++) { auto& M = P.lod[l]; const bool on = need[k] && l < P.nlod; pg[k].first[l] = uint32_t(npi); pg[k].count[l] = on ? uint32_t(M.i.size()) : 0; if (on && !M.i.empty()) { pi.clear(); for (uint32_t i : M.i) pi.push_back(uint32_t(npv) + i); stillPart(GL_ARRAY_BUFFER, npv * 32, M.v.size() * 32, M.v.data()); stillPart(GL_ELEMENT_ARRAY_BUFFER, npi * 4, pi.size() * 4, pi.data()); npv += M.v.size(); npi += pi.size(); } if (l != P.nlod - 1) drop(M); }
    }
    vtxLayout(); glGenBuffers(1, &dyn); for (int k = 5; k < 9; k++) { glEnableVertexAttribArray(k); glVertexAttribDivisor(k, 1); } giveBack(); fprintf(stderr, "models: %zu tris, %zu verts, %.0f MB\\n", npi / 3, npv, npv * 32e-6 + npi * 4e-6);
}
void Renderer::uploadWorld(World& w) {
    size_t ni = 0; for (size_t k = 0; k < w.protos.size(); k++) { for (auto& l : w.protos[k].lod) drop(l); w.inst[k].shrink_to_fit(); group(k); ni += w.inst[k].size(); }
'''
s=s[:i]+new+s[j:]
s=rep(s,'    loadMaterials(); loadGroundMap(w);','    rss("shaders"); sendModels(w); rss("models sent"); loadMaterials(); loadGroundMap(w);')
open(p,'w').write(s)
p='src/render.h'; s=open(p).read(); s=rep(s,'void uploadWorld(World& w);','void sendModels(World& w); void uploadWorld(World& w);'); open(p,'w').write(s)
# honest share of the bench: choosing on many threads
p='src/meter.h'; s=open(p).read()
s=rep(s,'double cull = 0;                                 // since the last tick; cull: seconds of choosing what to draw','double cull = 0, cullCpu = 0;                 // since the last tick; cull: seconds of choosing what to draw, cullCpu: what this thread itself worked on that')
s=rep(s,'extern Meter gMeter;','extern Meter gMeter; double cpuSeconds();      // what this thread itself has worked, without the time it waited'); open(p,'w').write(s)
p='src/bench.cpp'; s=open(p).read()
s=rep(s,'static double cpuSeconds() {','double cpuSeconds() {'); s=rep(s,'gMeter.cull = 0;','gMeter.cull = gMeter.cullCpu = 0;'); s=rep(s,'const double cull = gMeter.cull;','const double cull = gMeter.cull, choice = gMeter.cullCpu;'); s=rep(s,'c1 - c0 - cull)','c1 - c0 - choice)'); open(p,'w').write(s)
p='src/lists.cpp'; s=open(p).read()
s=rep(s,'const double t0 = gMeter.on ? nowSeconds() : 0; if (occOn)','const double t0 = gMeter.on ? nowSeconds() : 0, c0 = gMeter.on ? cpuSeconds() : 0; if (occOn)'); s=rep(s,'gMeter.cull += nowSeconds() - t0;','gMeter.cull += nowSeconds() - t0, gMeter.cullCpu += cpuSeconds() - c0;'); open(p,'w').write(s)
p='src/render.cpp'; s=open(p).read()
s=rep(s,'const double tc = gMeter.on ? nowSeconds() : 0;','const double tc = gMeter.on ? nowSeconds() : 0, cc = gMeter.on ? cpuSeconds() : 0;'); s=rep(s,'gMeter.cull += nowSeconds() - tc;','gMeter.cull += nowSeconds() - tc, gMeter.cullCpu += cpuSeconds() - cc;'); open(p,'w').write(s)
