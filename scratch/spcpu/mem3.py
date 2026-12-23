import re
for p in ('src/statics.cpp','src/render.cpp'):
    s=open(p).read(); s=re.sub(r' ?rss\("T [^"]*"\);','',s)
    i=s.find('{ size_t u = 0, uv = 0')
    if i>=0: j=s.index('\n',i); s=s[:i].rstrip(' ')+s[j+1:].lstrip('\n')
    open(p,'w').write(s)
p='src/main.cpp'; s=open(p).read()
s=s.replace('''static void buildCollision(App& a) {
''','''static void buildCollision(App& a) {
    // small pieces high up on the walls stop nobody: the highest ground within some metres, and what is tiny and well above it is left out
    const int HX = 336, HY = 396; std::vector<float> top(size_t(HX) * HY, -1e9f), high(top.size()); parallelFor(HY, [&](int j) { for (int i = 0; i < HX; i++) for (float u : {.5f, 2.f, 3.5f}) for (float v : {.5f, 2.f, 3.5f}) top[size_t(j) * HX + i] = std::max(top[size_t(j) * HX + i], a.w.groundZ(-672 + i * 4 + u, -792 + j * 4 + v)); });
    for (int j = 0; j < HY; j++) for (int i = 0; i < HX; i++) { float z = -1e9f; for (int y = std::max(0, j - 1); y <= std::min(HY - 1, j + 1); y++) for (int x = std::max(0, i - 1); x <= std::min(HX - 1, i + 1); x++) z = std::max(z, top[size_t(y) * HX + x]); high[size_t(j) * HX + i] = z + 10; }
    auto far = [&](vec3 p, vec3 q, vec3 r) { const float z = std::min({p.z, q.z, r.z}); const int i = int((p.x + 672) / 4), j = int((p.y + 792) / 4); return i >= 0 && j >= 0 && i < HX && j < HY && z > high[size_t(j) * HX + i] && dot(q - p, q - p) < 1 && dot(r - p, r - p) < 1; };
''',1)
s=s.replace('|| !keep(p.p) || p.p.z > 120) continue; v.push_back(p.p);','|| !keep(p.p) || p.p.z > 120 || far(p.p, q.p, r.p)) continue; v.push_back(p.p);',1)
s=s.replace('a.w.colTri.end()); a.col.build(v, {});','a.w.colTri.end()); a.col.build(std::move(v), {}); std::vector<vec3>().swap(a.w.colTri);',1)
s=s.replace('for (auto& p : w.protos) for (auto& l : p.lod) drop(l);\n','for (auto& p : w.protos) for (auto& l : p.lod) drop(l);\n    std::vector<GroundEdge>().swap(w.edges); std::vector<vec3>().swap(w.curbFaces); w.feat = {}; for (auto& b : w.bld) std::vector<Building::Surf>().swap(b.surf); for (auto& i : w.inst) i.shrink_to_fit(); w.gAll.shrink_to_fit();\n',1)
open(p,'w').write(s)
p='src/bvh.h'; s=open(p).read(); s=s.replace('void build(const std::vector<vec3>& v,','void build(std::vector<vec3> v,'); open(p,'w').write(s)
p='src/bvh.cpp'; s=open(p).read(); s=s.replace('void Bvh::build(const std::vector<vec3>& v,','void Bvh::build(std::vector<vec3> v,')
s=s.replace('    tris.resize(n); for (size_t i = 0; i < n; i++) {','    std::vector<P>().swap(pr); nodes.shrink_to_fit(); tris.resize(n); for (size_t i = 0; i < n; i++) {'); open(p,'w').write(s)
p='src/render.cpp'; s=open(p).read()
old='for (auto& P : w.protos) for (int l = 0; l < P.nlod; l++) npv += P.lod[l].v.size(), npi += P.lod[l].i.size();'
assert old in s
s=s.replace(old,'std::vector<uint8_t> need(w.protos.size()); for (size_t k = 0; k < need.size(); k++) need[k] = !w.inst[k].empty() || !w.protos[k].name.compare(0, 11, "fall_leaves") /* placed anew with every day: seasons.cpp */; for (size_t k = 0; k < need.size(); k++) if (need[k]) for (int l = 0; l < w.protos[k].nlod; l++) npv += w.protos[k].lod[l].v.size(), npi += w.protos[k].lod[l].i.size();',1)
s=s.replace('auto& P = w.protos[k]; for (int l = 0; l < 3; l++) { pg[k].first[l] = uint32_t(pi.size()); pg[k].count[l] = l < P.nlod ? uint32_t(P.lod[l].i.size()) : 0; if (l < P.nlod)','auto& P = w.protos[k]; for (int l = 0; l < 3; l++) { const bool on = need[k] && l < P.nlod; pg[k].first[l] = uint32_t(pi.size()); pg[k].count[l] = on ? uint32_t(P.lod[l].i.size()) : 0; if (on)',1)
open(p,'w').write(s)
