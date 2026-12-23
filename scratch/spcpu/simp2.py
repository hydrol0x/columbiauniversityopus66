def rep(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:90]); return s.replace(a,b)
p='src/simplify.cpp'; s=open(p).read()
s=rep(s,'if (std::abs(int(a.ex[k]) - b.ex[k]) > 12) return false; return true; }','''if (std::abs(int(a.ex[k]) - b.ex[k]) > 4) return false; return true; }
// What a corner of a face would hold if the face ran on to another place: tint, extra bytes and place in the texture, all linear over a face.
bool Simplifier::runOn(const Vtx& W, const Vtx& A, const Vtx& B, vec3 e0, vec3 e1, vec3 d, float o[10]) const {
    const double d00 = dot(e0, e0), d01 = dot(e0, e1), d11 = dot(e1, e1), d20 = dot(d, e0), d21 = dot(d, e1), D = d00 * d11 - d01 * d01; float s = 0, r = 0; const bool sure = D > 1e-12 && D > 1e-4 * d00 * d11; if (sure) { s = float((d11 * d20 - d01 * d21) / D); r = float((d00 * d21 - d01 * d20) / D); }
    for (int k = 0; k < 4; k++) { o[k] = W.c[k] + (float(A.c[k]) - W.c[k]) * s + (float(B.c[k]) - W.c[k]) * r; o[k + 4] = W.ex[k] + (float(A.ex[k]) - W.ex[k]) * s + (float(B.ex[k]) - W.ex[k]) * r; } o[8] = W.u + (A.u - W.u) * s + (B.u - W.u) * r; o[9] = W.v + (A.v - W.v) * s + (B.v - W.v) * r; return sure;
}
static bool close(const float* a, const float* b, float uv) { for (int k = 0; k < 8; k++) if (std::fabs(a[k] - b[k]) > 2.6f) return false; return std::fabs(a[8] - b[8]) < uv && std::fabs(a[9] - b[9]) < uv; }
static void held(const Vtx& v, float o[10]) { for (int k = 0; k < 4; k++) { o[k] = v.c[k]; o[k + 4] = v.ex[k]; } o[8] = v.u; o[9] = v.v; }''')
s=rep(s,'for (int j = 0; j < 3; j++) { pid.push_back(p[j]); vid.push_back(tris[k + j]); } }','for (int j = 0; j < 3; j++) { pid.push_back(p[j]); vid.push_back(tris[k + j]); } src.push_back(uint32_t(k / 3)); }')
s=rep(s,'vid[k * 3 + j] = vid[t * 3 + j]; } k++; }','vid[k * 3 + j] = vid[t * 3 + j]; } src[k] = src[t]; k++; }')
s=rep(s,'dead.assign(k, 0);','src.resize(k); dead.assign(k, 0);')
i=s.index('    std::array<std::pair<uint32_t, uint32_t>, 16> map;'); j=s.index('    if (head[u] >= 0) { if (tail[v] < 0)')
s=s[:i]+'''    struct Way { uint32_t from, to; float x[10]; bool sure; }; std::array<Way, 24> map; size_t nm = 0; const vec3 d = pv - place[u];
    if (mode != DEPTH) {      // first what every corner that moves will hold there. All faces round it must agree, or the picture on them would shift
        std::array<std::pair<uint32_t, uint32_t>, 8> gone; size_t ng = 0; const float uv = std::max(.02f, .05f * length(d));
        for (int c = head[u]; c >= 0 && ng < gone.size(); c = next[size_t(c)]) { const size_t t = size_t(c) / 3; if (dead[t]) continue; for (int j = 0; j < 3; j++) if (pid[t * 3 + j] == v) { gone[ng++] = {vid[size_t(c)], vid[t * 3 + j]}; break; } }
        for (int c = head[u]; c >= 0; c = next[size_t(c)]) { const size_t t = size_t(c) / 3; if (dead[t]) continue; const uint32_t* p = &pid[t * 3]; if (p[0] == v || p[1] == v || p[2] == v) continue; const uint32_t w = vid[size_t(c)]; const int j = c % 3, a = (j + 1) % 3, b = (j + 2) % 3; const Vtx& W = vx(w); float x[10]; const bool sure = mode == KIT ? (held(W, x), true) : runOn(W, vx(vid[t * 3 + a]), vx(vid[t * 3 + b]), place[p[a]] - place[u], place[p[b]] - place[u], d, x);
            size_t k = 0; while (k < nm && map[k].from != w) k++; if (k == nm) { if (nm == map.size()) return false; Way& m = map[nm++]; m.from = w; m.to = ~0u; m.sure = false; for (size_t g = 0; g < ng; g++) if (gone[g].first == w) { m.to = gone[g].second; held(vx(m.to), m.x); m.sure = true; break; } if (m.to == ~0u) memcpy(m.x, x, sizeof x); }
            Way& m = map[k]; if (!sure) continue; if (!m.sure) { memcpy(m.x, x, sizeof x); m.sure = true; } else if (mode != KIT && !close(m.x, x, uv)) return false; }
        if (mode != KIT) for (size_t k = 0; k < nm; k++) if (map[k].to == ~0u) { for (int j = 0; j < 8; j++) if (map[k].x[j] < -1.5f || map[k].x[j] > 256.5f) return false; }
        for (size_t k = 0; k < nm; k++) { Way& m = map[k]; if (m.to != ~0u) continue; const Vtx& W = vx(m.from); const vec3 nw = unpackN(W.n); auto fits = [&](const Vtx& O) { float h[10]; held(O, h); return O.mat == W.mat && close(h, m.x, mode == KIT ? 1e9f : .02f) && dot(unpackN(O.n), nw) > .98f; };
            for (int o = head[v]; o >= 0 && m.to == ~0u; o = next[size_t(o)]) if (!dead[size_t(o) / 3] && fits(vx(vid[size_t(o)]))) m.to = vid[size_t(o)];
            if (m.to == ~0u) { Vtx n = W; n.p = mode == KIT ? pv - vec3{W.u * .6f, 0, W.v * 1.1f + (W.ex[0] - 128) / 127.f * .6f} : pv + org; if (mode != KIT) { for (int j = 0; j < 4; j++) { n.c[j] = uint8_t(clampf(m.x[j] + .5f, 0, 255)); n.ex[j] = uint8_t(clampf(m.x[j + 4] + .5f, 0, 255)); } n.u = m.x[8]; n.v = m.x[9]; } m.to = uint32_t(made.size()) | 0x80000000u; made.push_back(n); } }
    }
    for (int c = head[u]; c >= 0; c = next[size_t(c)]) { const size_t t = size_t(c) / 3; if (dead[t]) continue; uint32_t* p = &pid[t * 3]; if (p[0] == v || p[1] == v || p[2] == v) { dead[t] = 1; live--; continue; }
        if (mode != DEPTH) for (size_t k = 0; k < nm; k++) if (map[k].from == vid[size_t(c)]) { vid[size_t(c)] = map[k].to; break; }
        pid[size_t(c)] = v; }
'''+s[j:]
i=s.index('void Simplifier::write('); j=s.index('// after Sander'); 
s=s[:i]+'''void Simplifier::write(std::vector<uint32_t>& idx, std::vector<Vtx>& extra, uint32_t base, std::vector<uint32_t>* from) {
    const size_t T = pid.size() / 3; if (from) for (size_t t = 0; t < T; t++) if (!dead[t]) from->push_back(src[t]); if (mode == DEPTH) { for (size_t t = 0; t < T; t++) if (!dead[t]) idx.insert(idx.end(), {pid[t * 3], pid[t * 3 + 1], pid[t * 3 + 2]}); return; }
    sent.resize(made.size(), ~0u); for (size_t t = 0; t < T; t++) if (!dead[t]) for (int j = 0; j < 3; j++) { uint32_t i = vid[t * 3 + j]; if (i & 0x80000000u) { uint32_t& n = sent[i & 0x7fffffffu]; if (n == ~0u) { n = base + uint32_t(extra.size()); extra.push_back(made[i & 0x7fffffffu]); } i = n; } idx.push_back(i); }
}
'''+s[j:]
open(p,'w').write(s)
p='src/simplify.h'; s=open(p).read()
s=rep(s,'uint32_t extraBase);      // vertex numbers, made-up corners are appended to extra; in DEPTH mode numbers of places (see place)','uint32_t extraBase, std::vector<uint32_t>* from = nullptr);      // vertex numbers, made-up corners are appended to extra; in DEPTH mode numbers of places (see place). The triangles keep their order; from: which one each of them was')
s=rep(s,'std::vector<uint32_t> pid, vid;','std::vector<uint32_t> pid, vid, src;')
s=rep(s,'bool alike(const Vtx& a, const Vtx& b) const;','bool alike(const Vtx& a, const Vtx& b) const; bool runOn(const Vtx& W, const Vtx& A, const Vtx& B, vec3 e0, vec3 e1, vec3 d, float o[10]) const;')
open(p,'w').write(s)
p='src/statics.cpp'; s=open(p).read()
s=rep(s,'struct Built { std::vector<uint32_t> idx[Renderer::LEVELS]; std::vector<Run> runs[Renderer::LEVELS]; int same[Renderer::LEVELS]; std::vector<Vtx> extra; };','struct Built { std::vector<uint32_t> idx[Renderer::LEVELS], left[Renderer::LEVELS] /* triangles of every run that are left */; int same[Renderer::LEVELS]; std::vector<Vtx> extra; };')
# corners before the order changes
s=rep(s,'std::vector<std::pair<uint64_t, uint32_t>> key(nt);\n','std::vector<std::pair<uint64_t, uint32_t>> key(nt);\n    static const bool off = getenv("NOCORNERS"); std::vector<uint64_t> ed = off ? std::vector<uint64_t>(nv, 0u) : findCorners(w); const double t3 = nowSeconds();\n')
i=s.index('    { const double t3 = nowSeconds(); static const bool off'); j=s.index('\n',i)+1
s=s[:i]+'    std::vector<uint32_t>().swap(m.i); ed.resize(nv + nx, 0); GLuint cb; glGenBuffers(1, &cb); glBindBuffer(GL_ARRAY_BUFFER, cb); stillBuffer(GL_ARRAY_BUFFER, ed.size() * 8, ed.data()); std::vector<uint64_t>().swap(ed); glEnableVertexAttribArray(5); glVertexAttribPointer(5, 4, GL_UNSIGNED_SHORT, 1, 8, (void*)0);\n'+s[j:]
s=rep(s,'sorted in %.2fs, coarser versions in %.2fs:", nt, nv, n0, nb, t1 - t0, t2 - t1);','corners %.2fs, sorted in %.2fs, coarser versions in %.2fs:", nt, nv, chunks.size(), nb, t3 - t0, t1 - t3, t2 - t1);')
s=rep(s,'chunks.push_back({uint32_t(r.first * 3), uint32_t(r.count * 3), r.b.lo, r.b.hi, n}); }','chunks.push_back({{uint32_t(r.first * 3)}, {uint32_t(r.count * 3)}, r.b.lo, r.b.hi, r.b.lo, r.b.hi, n}); }')
s=s.replace('c.first; i < c.first + c.count','c.first[0]; i < c.first[0] + c.count[0]').replace('chunks[q].count; } std::sort','chunks[q].count[0]; } std::sort').replace('m.i.begin() + chunks[k].first, m.i.begin() + chunks[k].first + chunks[k].count)','m.i.begin() + chunks[k].first[0], m.i.begin() + chunks[k].first[0] + chunks[k].count[0])')
i=s.index('            for (int l = 0; l < LEVELS; l++) { const size_t n = S.level'); j=s.index('    glGenVertexArrays(1, &vaoS);')
s=s[:i]+'''            std::vector<uint32_t> from; for (int l = 0; l < LEVELS; l++) { const size_t n = S.level(kErr[l]) * 3; o.same[l] = last; if (n * 10 > held * 8) continue; o.same[l] = last = l; held = n; from.clear(); S.write(o.idx[l], o.extra, 0x80000000u, &from); auto& L = o.left[l]; L.assign(of[b].size(), 0); size_t r = 0, end = chunks[of[b][0]].count[0] / 3; for (uint32_t t : from) { while (t >= end) end += chunks[of[b][++r]].count[0] / 3; L[r]++; } } });
    }
    const double t2 = nowSeconds(); size_t ni = nt * 3; for (auto& o : B) for (auto& v : o.idx) ni += v.size(); std::vector<uint32_t> ex(nb + 1, 0); for (size_t b = 0; b < nb; b++) ex[b + 1] = ex[b] + uint32_t(B[b].extra.size()); const size_t nx = ex[nb]; idx.reserve(ni - nt * 3);
    // version by version, in each the runs of a cell in their old order, so that neighbours go in one call
    std::vector<uint32_t> turn(nb), done(nb); for (int l = 1; l <= LEVELS; l++) { std::fill(turn.begin(), turn.end(), 0u); std::fill(done.begin(), done.end(), 0u); for (auto& c : chunks) { auto& o = B[c.block]; const int s = plain ? -1 : o.same[l - 1]; if (s != l - 1) { c.first[l] = c.first[l - 1]; c.count[l] = c.count[l - 1]; continue; }
        c.first[l] = uint32_t(nt * 3 + idx.size()); const uint32_t n = c.count[l] = o.left[s][turn[c.block]++] * 3; uint32_t& d = done[c.block]; for (uint32_t k = d; k < d + n; k++) { const uint32_t i = o.idx[s][k]; const bool x = i & 0x80000000u; const vec3 p = x ? o.extra[i & 0x7fffffffu].p : m.v[i].p; c.cLo = vmin(c.cLo, p); c.cHi = vmax(c.cHi, p); idx.push_back(x ? uint32_t(nv) + ex[c.block] + (i & 0x7fffffffu) : i); } d += n; } }
'''+s[j:]
s=rep(s,'    size_t a[LEVELS + 1] = {nt}; for (auto& X : blocks) for (int l = 1; l <= LEVELS; l++) for (uint32_t k = 0; k < X.count[l]; k++) a[l] += chunks[X.first[l] + k].count / 3;\n','    size_t a[LEVELS + 1] = {}; for (auto& c : chunks) for (int l = 0; l <= LEVELS; l++) a[l] += c.count[l] / 3;\n')
s=s.replace(', n0 = chunks.size(); std::vector<Built>','; std::vector<Built>').replace('k < n0;','k < chunks.size();')
s=rep(s,'l++; while (l && !b.count[l]) l--; return l;','l++; return l;')
i=s.index('void Renderer::drawStatic(')
s=s[:i]+'''void Renderer::drawStatic(const vec4 pl[6], const Camera& cam, const std::vector<std::pair<float, int>>& vis) {      // vis: the cells in sight, nearest first
    int now = -1; glBindVertexArray(vaoS); for (auto& v : vis) { auto& c = cells[v.second]; for (int b = c.block; b < c.blockEnd; b++) blocks[b].now = levelOf(blocks[b], cam);
        for (int q = c.first; q < c.last; q++) { auto& r = chunks[q]; const int l = blocks[r.block].now; if (!r.count[l]) continue; const vec3 lo = l ? r.cLo : r.lo, hi = l ? r.cHi : r.hi; if (!seen(pl, lo, hi)) continue; const float d = boxDist(cam.p, lo, hi); const int k = d < 45 ? 0 : d < 90 ? 1 : 2; if (k != now) { drawRuns(); now = k; Prog& p = pStat[idPass][k]; glUseProgram(p.id); surface(p, cam); } addRun(r.first[l], r.count[l]); stats[0] += int(r.count[l] / 3); } }
    drawRuns();
}
void Renderer::castStatic(const vec4 pl[6], float) {      // into the shadow map that is bound
    glDisable(GL_CULL_FACE); glBindVertexArray(vaoS); for (auto& c : cells) if (seen(pl, c.lo, c.hi, 4)) for (int q = c.first; q < c.last; q++) if (seen(pl, chunks[q].lo, chunks[q].hi, 4)) addRun(chunks[q].first[0], chunks[q].count[0]); drawRuns();
}
'''
open(p,'w').write(s)
p='src/render.h'; s=open(p).read()
s=rep(s,'struct Chunk { uint32_t first, count; vec3 lo, hi; int block; };','struct Chunk { uint32_t first[LEVELS + 1], count[LEVELS + 1]; /* as built, then coarser and coarser */ vec3 lo, hi, cLo, cHi; /* as built; with all coarser versions */ int block; };')
s=rep(s,'struct Block { vec3 lo, hi; uint32_t first[LEVELS + 1], count[LEVELS + 1] /* runs of the coarser versions */; int now; };','struct Block { vec3 lo, hi; int now; };')
i=s.index('void addRun(const Chunk& c) {'); j=s.index('void drawRuns();',i); print(s[i:j])
s=s[:i]+'void addRun(uint32_t first, uint32_t count) { const size_t o = size_t(first) * 4; if (!runN.empty() && size_t(runO.back()) + size_t(runN.back()) * 4 == o) runN.back() += GLsizei(count); else { runO.push_back((const void*)o); runN.push_back(GLsizei(count)); } } '+s[j:]
open(p,'w').write(s)
