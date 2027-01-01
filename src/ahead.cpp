// See ahead.h
#include "ahead.h"
#include "cook.h"
#include "matclass.h"
#include "meshoptimizer/meshoptimizer.h"
#include <algorithm>
#include <cmath>
#include <unordered_map>
void pieceArk(Ark& a, int shelf, std::vector<Vtx>& v, std::vector<uint64_t>& e, std::vector<uint32_t>& i);      // cook.cpp
bool Ahead::on = false; int Ahead::helpers = 1;
// The triangles of a square, piece by piece in the order of their classes (matclass.cpp), so that near by each kind of surface has its own short program. Within a class they keep their order, for what is drawn later lies on top. The parts
// begin where they lie among the triangles of the square.
void makeSquare(const Job& j, Made& m) {
    Ark a; a.out = false; a.tier = j.tier; if (readFile(j.file, a.d)) pieceArk(a, 0, m.v, m.e, m.i); else a.good = false; size_t all = 0; for (uint32_t c : j.counts) all += c; m.good = a.good && m.v.size() == j.nv && m.i.size() == j.ni && all <= m.i.size(); if (!m.good) return;
    const std::vector<uint8_t> c = classLater(m.v, m.e, m.i, 0); std::vector<uint32_t> o; o.reserve(m.i.size()); size_t t = 0; m.kinds.resize(j.counts.size());
    for (size_t k = 0; k < j.counts.size(); k++) {
        const size_t n = j.counts[k] / 3; size_t many[64] = {}; for (size_t q = t; q < t + n; q++) many[c[q] & 63]++;
        for (int s = 0; s < 64; s++) if (many[s]) { m.kinds[k].push_back({uint32_t(o.size()), uint32_t(many[s] * 3), uint8_t(s)}); for (size_t q = t; q < t + n; q++) if ((c[q] & 63) == s) o.insert(o.end(), &m.i[q * 3], &m.i[q * 3] + 3); } t += n; }
    m.i.swap(o);
}
// Packed for the card; of a square with very many corners a stretch of its runs at a time
void cutSquare(const Job& j, Made& m) {
    size_t from = 0; for (size_t c0 = 0, c1 = 0; c0 < j.counts.size(); c0 = c1) {
        std::vector<uint32_t> to; uint32_t n = 0; size_t end = from; const bool whole = m.v.size() < 65536; if (whole) c1 = j.counts.size(), end = m.i.size(); else for (to.assign(m.v.size(), ~0u); c1 < j.counts.size(); c1++) { const size_t next = end + j.counts[c1]; const uint32_t was = n; for (size_t q = end; q < next; q++) if (to[m.i[q]] == ~0u) to[m.i[q]] = n++; if (n > 65535 && c1 > c0) { for (uint32_t& x : to) if (x != ~0u && x >= was) x = ~0u; n = was; break; } end = next; }
        std::vector<Vtx> v1; std::vector<uint64_t> e1; Made::Stretch p; p.c0 = c0; p.c1 = c1; p.from = from; p.end = end; if (!whole) { v1.resize(n); e1.resize(m.e.empty() ? 0 : n); for (size_t q = 0; q < to.size(); q++) if (to[q] != ~0u) { v1[to[q]] = m.v[q]; if (!m.e.empty()) e1[to[q]] = m.e[q]; } for (size_t q = from; q < end; q++) p.i.push_back(to[m.i[q]]); } const auto& V = whole ? m.v : v1; const auto& E = whole ? m.e : e1;
        Slabs::squares(V.data(), j.sides && E.size() == V.size() ? E.data() : nullptr, V.size(), p.mesh); if (whole) p.i.swap(m.i); m.part.push_back(std::move(p)); from = end; }
}
#ifdef __EMSCRIPTEN__
Thin thinned(const std::vector<Vtx>&, std::vector<uint32_t>&) { return {}; }      // no headset there, and no simplifier among its files (tools/web_build.sh)
#else
Thin thinned(const std::vector<Vtx>& v, std::vector<uint32_t>& i) {
    Thin to; const size_t had = i.size(); if (had < 150 || v.empty()) return to; for (auto& q : v) if (std::fabs(q.u) > 1e6f || std::fabs(q.v) > 1e6f) return to; /* a code, no place in a picture */ const float wide = std::max(1e-3f, meshopt_simplifyScale(&v[0].p.x, v.size(), sizeof(Vtx))); std::vector<float> a(v.size() * 10); std::vector<uint32_t> now = i, next;
    for (size_t k = 0; k < v.size(); k++) { const vec3 n = unpackN(v[k].n); float* o = &a[k * 10]; o[0] = n.x; o[1] = n.y; o[2] = n.z; for (int c = 0; c < 3; c++) o[3 + c] = v[k].c[c] / 255.f; for (int c = 0; c < 4; c++) o[6 + c] = v[k].ex[c] / 255.f; }
    // Pieces that hang together (corners at one place are one). The library counts how far a surface moves: a bar thinner than that it folds into a line, and then it is gone. A piece that loses an eighth of its surface stays as it was
    std::vector<uint32_t> up(v.size()); auto root = [&](uint32_t x) { while (up[x] != x) x = up[x] = up[up[x]]; return x; }; { std::unordered_map<uint64_t, uint32_t> at; for (uint32_t k = 0; k < v.size(); k++) { up[k] = k; uint64_t h = 1469598103934665603ull; for (float f : {v[k].p.x, v[k].p.y, v[k].p.z}) h = (h ^ uint64_t(int64_t(std::lround(f * 4096)))) * 1099511628211ull, h ^= h >> 29; auto q = at.emplace(h, k); if (!q.second) up[root(k)] = root(q.first->second); } }
    for (size_t t = 0; t < had; t += 3) up[root(i[t])] = root(i[t + 1]), up[root(i[t + 1])] = root(i[t + 2]); for (uint32_t k = 0; k < v.size(); k++) up[k] = root(k);
    auto size = [&](const std::vector<uint32_t>& t, std::vector<float>& A) { A.assign(v.size(), 0); for (size_t q = 0; q < t.size(); q += 3) A[up[t[q]]] += length(cross(v[t[q + 1]].p - v[t[q]].p, v[t[q + 2]].p - v[t[q]].p)); }; std::vector<float> full, left; size(i, full);
    float was = 0; for (int s = 0; s < THINS; s++) {      // what is two pixels wide where the step begins stays, if its slope is off by a third or its colour, and what else a corner tells, by an eighth (the measure of the library goes by the width of a face too)
        const float e = THIN[s] - was; was = THIN[s]; float w[10]; for (int k = 0; k < 10; k++) w[k] = (k < 3 ? 1.67f : 4.2f) * std::sqrt(THIN[s] / wide); next.resize(now.size());
        next.resize(meshopt_simplifyWithAttributes(next.data(), now.data(), now.size(), &v[0].p.x, v.size(), sizeof(Vtx), a.data(), 40, w, 10, nullptr, 0, e, meshopt_SimplifyErrorAbsolute | meshopt_SimplifySparse, nullptr)); size(next, left); auto poor = [&](uint32_t c) { return left[up[c]] < .88f * full[up[c]]; }; size_t n = 0; for (size_t q = 0; q < next.size(); q += 3) if (!poor(next[q])) { for (size_t e = 0; e < 3; e++) next[n + e] = next[q + e]; n += 3; } next.resize(n); for (size_t q = 0; q < now.size(); q += 3) if (poor(now[q])) next.insert(next.end(), &now[q], &now[q] + 3);
        const size_t last = s && to.n[s - 1] ? to.n[s - 1] : s > 1 && to.n[0] ? to.n[0] : had; now.swap(next); if (now.size() * 5 > last * 4) continue; to.n[s] = uint32_t(now.size()); i.insert(i.end(), now.begin(), now.end()); }
    return to;
}
#endif
void makeThings(const Job& j, Made& m) {
    std::vector<uint8_t> file; m.good = readFile(j.file, file); for (auto& w : j.want) {
        m.thing.emplace_back(); auto& o = m.thing.back(); o.t = w.t; Ark a; a.out = false; a.tier = j.tier; if (size_t(w.at) + w.size > file.size()) continue; a.d.assign(file.begin() + std::ptrdiff_t(w.at), file.begin() + std::ptrdiff_t(size_t(w.at) + w.size)); m.v.clear(); m.e.clear(); pieceArk(a, 1, m.v, m.e, o.i); if (!a.good || m.v.size() != w.nv || o.i.size() != w.ni) continue; o.good = true; if (w.thin) o.thin = thinned(m.v, o.i); Slabs::things(m.v.data(), m.v.size(), o.mesh); }
}
// ---- the helper
void Ahead::work(int nth) {
    for (;;) { Job j; { std::unique_lock<std::mutex> l(m); cv.wait(l, [&] { return quit || nth >= helpers || !todo.empty(); }); if (quit) return; if (nth >= helpers) { cv.notify_one(); /* the call may have been for another */ return; } j = std::move(todo.front()); todo.pop_front(); }
        std::unique_ptr<Made> d(new Made); if (j.kind == Job::SQUARE) { makeSquare(j, *d); if (d->good) cutSquare(j, *d); } else makeThings(j, *d); d->v = {}; d->e = {}; d->at = nowSeconds(); std::lock_guard<std::mutex> l(m); ready[{j.kind, j.k}] = std::move(d); }
}
void Ahead::ask(Job&& j) { std::lock_guard<std::mutex> l(m); if (!out.insert({j.kind, j.k}).second) return; todo.push_back(std::move(j)); while (int(helper.size()) < helpers) { const int n = int(helper.size()); helper.emplace_back([this, n] { work(n); }); } cv.notify_one(); }
void Ahead::several(int n) { { std::lock_guard<std::mutex> l(m); helpers = n; } cv.notify_all(); for (; int(helper.size()) > std::max(1, n); helper.pop_back()) helper.back().join(); }
bool Ahead::asked(int kind, size_t k) { std::lock_guard<std::mutex> l(m); return out.count({kind, k}) != 0; }
size_t Ahead::busy(int kind) { std::lock_guard<std::mutex> l(m); size_t n = 0; for (auto& q : out) n += q.first == kind; return n; }
std::unique_ptr<Made> Ahead::take(int kind, size_t k) { std::lock_guard<std::mutex> l(m); auto q = ready.find({kind, k}); if (q == ready.end()) return nullptr; auto d = std::move(q->second); ready.erase(q); out.erase({kind, k}); return d; }
std::unique_ptr<Made> Ahead::next(int kind, size_t& k) { std::lock_guard<std::mutex> l(m); for (auto q = ready.begin(); q != ready.end(); ++q) if (q->first.first == kind) { k = q->first.second; auto d = std::move(q->second); out.erase(q->first); ready.erase(q); return d; } return nullptr; }
void Ahead::tidy(double now) { std::lock_guard<std::mutex> l(m); for (auto q = ready.begin(); q != ready.end();) if (++q->second->turns > 300 && now - q->second->at > 5 /* not by the clock alone: with seconds between two pictures each piece was thrown away and asked for again, for ever */) out.erase(q->first), q = ready.erase(q); else ++q; }      // nobody has come for it: one has walked another way
Ahead::~Ahead() { { std::lock_guard<std::mutex> l(m); quit = true; } cv.notify_all(); for (auto& t : helper) t.join(); }
