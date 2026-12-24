// The surfaces of the parks are cut apart by material and meet at borders whose points do not always coincide: hairlines through which the sky shone. Every border without a twin gets a lip,
// two centimetres out and five down, which lies under the neighbour and is seen only where there would be a hole.
#pragma once
#include "world.h"
#include <unordered_map>

inline void groundLips(MeshBuilder& m, size_t from) {      // from: first index of the ground laid since
    struct E { uint32_t a, b; int n; }; std::unordered_map<uint64_t, E> S; const size_t to = m.i.size(); S.reserve((to - from) / 2);
    auto at = [&](uint32_t k) { const vec3 p = m.v[k].p; return uint64_t(hash2(int(std::lround(p.x * 400)), int(std::lround(p.y * 400)) * 31 + int(std::lround(p.z * 200)) * 7919)); };
    for (size_t k = from; k + 2 < to; k += 3) { if (m.v[m.i[k]].mat == M_ROADPAINT) continue; for (int e = 0; e < 3; e++) { const uint32_t a = m.i[k + size_t(e)], b = m.i[k + size_t((e + 1) % 3)]; const uint64_t A = at(a), B = at(b); if (A == B) continue; auto& s = S[std::min(A, B) << 32 | std::max(A, B)]; s = {a, b, s.n + 1}; } }
    size_t n = 0; std::vector<E> L; for (auto& kv : S) if (kv.second.n == 1) L.push_back(kv.second); std::sort(L.begin(), L.end(), [](const E& x, const E& y) { return x.a != y.a ? x.a < y.a : x.b < y.b; });
    for (auto& s : L) { Vtx a = m.v[s.a], b = m.v[s.b]; const vec2 d{b.p.x - a.p.x, b.p.y - a.p.y}; if (length(d) < .01f) continue; const vec2 u = normalize(d); const vec3 o{u.y * .02f, -u.x * .02f, -.05f}; const uint32_t q = uint32_t(m.v.size()); a.p += o; b.p += o; m.v.push_back(a); m.v.push_back(b); for (uint32_t t : {s.b, s.a, q, s.b, q, q + 1}) m.i.push_back(t); n++; }
    fprintf(stderr, "ground of the park: %zu lips\n", n);
}
