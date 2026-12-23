exec(open('/tmp/claude-0/s/948675706019/scratchpad/speed/edits/e1.py').read().split("edit('src")[0])
edit('src/gl.h',[("X(DRAWELEMENTSINSTANCED,DrawElementsInstanced) ","X(DRAWELEMENTSINSTANCED,DrawElementsInstanced) X(MULTIDRAWELEMENTS,MultiDrawElements) ")])
s=open('src/core.cpp').read(); a=s.index('void parallelFor(int n'); b=s.index('\n}\n',a)+3
s=s[:a]+'''// The helpers are started once and sleep between calls: starting a thread for every core in every frame took longer than the work it was for.
#ifndef __EMSCRIPTEN__
namespace {
struct Pool {
    std::mutex call, m; std::condition_variable go, done; const std::function<void()>* job = nullptr; int open = 0, busy = 0;      // open: how many helpers may still join the present job
    explicit Pool(int helpers) { for (int t = 0; t < helpers; t++) std::thread([this] { inside() = true; std::unique_lock<std::mutex> l(m); for (;;) { go.wait(l, [this] { return open > 0; }); open--; busy++; const std::function<void()>* j = job; l.unlock(); (*j)(); l.lock(); if (!--busy) done.notify_one(); } }).detach(); }
    static bool& inside() { static thread_local bool in = false; return in; }
    void run(const std::function<void()>& j, int helpers) {
        { std::lock_guard<std::mutex> l(m); job = &j; open = helpers; } if (helpers > 4) go.notify_all(); else for (int k = 0; k < helpers; k++) go.notify_one();
        inside() = true; j(); inside() = false; std::unique_lock<std::mutex> l(m); open = 0; done.wait(l, [this] { return !busy; });
    }
};
}
#endif
void parallelFor(int n, const std::function<void(int)>& fn, int grain) {
#ifdef __EMSCRIPTEN__
    for (int i = 0; i < n; i++) fn(i);
#else
    static const int T = int(std::max(1u, std::thread::hardware_concurrency())); if (n <= grain || T == 1 || Pool::inside()) { for (int i = 0; i < n; i++) fn(i); return; }
    static Pool& pool = *new Pool(T - 1); std::unique_lock<std::mutex> one(pool.call, std::try_to_lock); if (!one) { for (int i = 0; i < n; i++) fn(i); return; }      // never deleted: the helpers sleep in it until the program ends
    std::atomic<int> next{0}; pool.run([&] { for (;;) { int a = next.fetch_add(grain); if (a >= n) return; for (int i = a; i < std::min(n, a + grain); i++) fn(i); } }, std::min(T - 1, (n + grain - 1) / grain - 1));
#endif
}
'''+s[b:]
open('src/core.cpp','w').write(s)
edit('src/render.h',[
("struct PG { uint32_t first[3], count[3]; std::vector<Range> r; };","struct PG { uint32_t first[3], count[3]; vec3 lo, hi; uint8_t use = 0; /* 1 drawn, 2 throws a shadow in the present light and season */ std::vector<Range> r; }; int useKey = -1; std::vector<GLsizei> runN; std::vector<const void*> runO; void addRun(const Chunk& c) { const size_t o = size_t(c.first) * 4; if (!runN.empty() && size_t(runO.back()) + size_t(runN.back()) * 4 == o) runN.back() += GLsizei(c.count); else { runO.push_back((const void*)o); runN.push_back(GLsizei(c.count)); } } void drawRuns();"),
])
edit('src/render.cpp',[
("    std::sort(key.begin(), key.end()); std::vector<uint32_t> idx(nt * 3); chunks.clear();\n","""    std::sort(key.begin(), key.end()); std::vector<uint32_t> idx(nt * 3); chunks.clear(); std::vector<size_t> cell;
    // every cell is halved until its pieces are small, so that little is drawn that no pixel shows; pieces lie side by side in the buffer, and those drawn together go in one call
    for (size_t t = 0; t < nt; t++) if (!t || key[t].first != key[t - 1].first) cell.push_back(t); cell.push_back(nt); std::vector<uint8_t> cut(nt, 0);
    parallelFor(int(cell.size()) - 1, [&](int q) {
        std::vector<std::pair<size_t, size_t>> todo{{cell[q], cell[q + 1]}}; std::vector<std::pair<vec3, uint32_t>> C; auto mid = [&](uint32_t t) { return (m.v[m.i[size_t(t) * 3]].p + m.v[m.i[size_t(t) * 3 + 1]].p + m.v[m.i[size_t(t) * 3 + 2]].p) * (1 / 3.f); };
        while (!todo.empty()) { auto [a, b] = todo.back(); todo.pop_back(); cut[a] = 1; if (b - a <= 2048) continue; C.clear(); vec3 lo{1e9f, 1e9f, 1e9f}, hi = lo * -1; for (size_t t = a; t < b; t++) { vec3 c = mid(key[t].second); lo = vmin(lo, c); hi = vmax(hi, c); C.push_back({c, key[t].second}); }
            const vec3 e = hi - lo; const int ax = e.x >= e.y && e.x >= e.z ? 0 : e.y >= e.z ? 1 : 2; if ((&e.x)[ax] < 4) continue; const size_t h = (b - a) / 2; std::nth_element(C.begin(), C.begin() + h, C.end(), [ax](auto& x, auto& y) { const float u = (&x.first.x)[ax], v = (&y.first.x)[ax]; return u != v ? u < v : x.second < y.second; });
            for (size_t t = a; t < b; t++) key[t].second = C[t - a].second; auto less = [](auto& x, auto& y) { return x.second < y.second; }; std::sort(key.begin() + a, key.begin() + a + h, less); std::sort(key.begin() + a + h, key.begin() + b, less); todo.push_back({a, a + h}); todo.push_back({a + h, b}); }
    });
"""),
("    for (size_t t = 0; t < nt; t++) { if (!t || key[t].first != key[t - 1].first) chunks.push_back(","    for (size_t t = 0; t < nt; t++) { if (cut[t]) chunks.push_back("),
("r.lo = vmin(r.lo, I[j].p - vec3{R, R, R}); r.hi = vmax(r.hi, I[j].p + vec3{R, R, R}); }\n","r.lo = vmin(r.lo, I[j].p - vec3{R, R, R}); r.hi = vmax(r.hi, I[j].p + vec3{R, R, R}); }\n        pg[k].lo = {1e9f, 1e9f, 1e9f}; pg[k].hi = {-1e9f, -1e9f, -1e9f}; for (auto& r : pg[k].r) { pg[k].lo = vmin(pg[k].lo, r.lo); pg[k].hi = vmax(pg[k].hi, r.hi); }\n"),
])
s=open('src/render.cpp').read(); a=s.index('void Renderer::select(const vec4 pl[6]'); b=s.index('\n}\n',a)+3
s=s[:a]+'''void Renderer::drawRuns() {      // the pieces of static geometry collected with addRun
    long n = 0; for (GLsizei c : runN) n += c / 3; gMeter.draws += long(runN.size()); gMeter.tris += n;
#ifdef __EMSCRIPTEN__
    for (size_t k = 0; k < runN.size(); k++) glDrawElements(GL_TRIANGLES, runN[k], GL_UNSIGNED_INT, runO[k]);
#else
    if (!runN.empty()) glMultiDrawElements(GL_TRIANGLES, runN.data(), GL_UNSIGNED_INT, runO.data(), GLsizei(runN.size()));
#endif
    runN.clear(); runO.clear();
}
void Renderer::select(const vec4 pl[6], vec3 eye, float bias, bool sh, float maxD) {
    const double t0 = gMeter.on ? nowSeconds() : 0; stream.clear(); draws.clear(); const int season = kPresets[preset].season, key = preset * 4 + showDay() * 2 + (season != 0);
    if (key != useKey) { useKey = key; static const bool noTrees = getenv("NOTREES") != nullptr;      // for measuring what stands behind the crowns
        for (size_t k = 0; k < pg.size(); k++) { auto& P = world->protos[k]; auto is = [&](const char* s) { return P.name.rfind(s, 0) == 0; }; const bool no = (noTrees && (P.foliage || P.tree)) || (season && (is("turf_leaf") || is("wind_plane") || is("wind_oak") || is("wind_oval") || is("wire_") || is("dry_"))) || (P.day && !showDay()) || (P.fair && showDay()) || (P.eve && preset != 3) || (P.leafy && !season) || (P.foliage && is(season ? "twig" : "leaf")); pg[k].use = no ? 0 : P.shadow ? 3 : 1; } }
    std::vector<const Range*> by[3];
    for (size_t k = 0; k < pg.size(); k++) {
        auto& G = pg[k]; if (!(G.use & (sh ? 2 : 1))) continue; auto& P = world->protos[k]; const float far = std::min(maxD, P.dist[P.nlod - 1] * instRange); if (boxDist(eye, G.lo, G.hi) * bias > far || !seen(pl, G.lo, G.hi, sh ? 4 : -1)) continue; for (auto& b : by) b.clear();
        for (auto& r : G.r) { float d = boxDist(eye, r.lo, r.hi) * bias; if (d > maxD) continue; int l = 0; while (l < P.nlod && d > P.dist[l] * instRange) l++; if (l >= P.nlod) continue; while (l < P.nlod - 1 && d * lodPx > P.dist[l] * instRange) l++; if (!seen(pl, r.lo, r.hi, sh ? 4 : -1) || (!sh && occOn && occ.hidden(r.lo, r.hi))) continue; by[l].push_back(&r); }
        for (int l = 0; l < P.nlod; l++) if (!by[l].empty() && G.count[l]) { Draw d{int(k), l, uint32_t(stream.size()), 0}; for (auto* r : by[l]) stream.insert(stream.end(), world->inst[k].begin() + r->first, world->inst[k].begin() + r->first + r->count); d.count = uint32_t(stream.size()) - d.first; draws.push_back(d); }
    }
    if (gMeter.on) gMeter.cull += nowSeconds() - t0;
}
'''+s[b:]
open('src/render.cpp','w').write(s)
edit('src/render.cpp',[
("for (auto& ch : chunks) if (seen(pl, ch.lo, ch.hi, 4)) { glDrawElements(GL_TRIANGLES, int(ch.count), GL_UNSIGNED_INT, (void*)(size_t(ch.first) * 4)); gMeter.draws++; gMeter.tris += ch.count / 3; }","for (auto& ch : chunks) if (seen(pl, ch.lo, ch.hi, 4)) addRun(ch); drawRuns();"),
("if (k != now) { now = k; Prog& p = pStat[idPass][k]; glUseProgram(p.id); surface(p, cam); } glDrawElements(GL_TRIANGLES, int(v.second->count), GL_UNSIGNED_INT, (void*)(size_t(v.second->first) * 4)); stats[0] += int(v.second->count / 3); gMeter.draws++; gMeter.tris += v.second->count / 3; } tick(\"static\");","if (k != now) { drawRuns(); now = k; Prog& p = pStat[idPass][k]; glUseProgram(p.id); surface(p, cam); } addRun(*v.second); stats[0] += int(v.second->count / 3); } drawRuns(); tick(\"static\");"),
("std::sort(vis.begin(), vis.end(), [](auto& a, auto& b) { return a.first < b.first; });","std::sort(vis.begin(), vis.end(), [](auto& a, auto& b) { auto ring = [](float d) { return d < 45 ? int(d * (1 / 9.f)) : d < 90 ? 5 + int((d - 45) * (1 / 15.f)) : 8 + int(4 * std::log2(d * (1 / 90.f))); }; const int i = ring(a.first), j = ring(b.first); return i != j ? i < j : a.second < b.second; });      // near ones first, ring by ring, and within a ring as they lie in the buffer"),
])
