import os
exec(open(os.path.dirname(os.path.abspath(__file__))+'/ed.py').read())
ed('src/trees.cpp',[
("const bool whole = top < 7.f; Seg st = s0;","const bool whole = top < 7.f; Seg st = s0; if (K.B.cord > .1f) { const float f = std::min(1.f, h.dbh * .56f / st.r.back()); for (auto& r : st.r) r *= f; }"),
("st.p.clear(); st.r.clear(); st.rr.clear(); size_t k = 0;","const std::vector<float> r0 = st.r; st.p.clear(); st.r.clear(); st.rr.clear(); size_t k = 0;"),
("st.r.push_back(mixf(s0.r[k], s0.r[k + 1], t) * (1 - K.B.waist","st.r.push_back(mixf(r0[k], r0[k + 1], t) * (1 - K.B.waist"),
("K.B.cord > .1f ? .62f : .78f, smoothstep(.05f, .85f, u)) : 1)); }","K.B.cord > .1f ? .50f : .72f, smoothstep(-.2f, .80f, u)) : 1)); } K.R0 = r0.back();"),
("K.R0 = K.B.cord > 0 && top < 1.6f ? s0.r.back() :","K.R0 = K.B.cord > 0 && top < 1.6f ? K.R0 :"),
("auto cord = [&K](Seg& f, vec3 foot, vec3 up, Rng& q) {","auto cord = [&K](Seg& f, vec3 foot, vec3 up, Rng& q, float slim) {"),
("strong = K.B.cord > .1f ? q.f() < .35f ? q.range(1.25f, 1.60f) : q.range(.66f, 1.1f) : 1.f;","strong = slim * (K.B.cord > .1f ? q.f() < .35f ? q.range(1.25f, 1.50f) : q.range(.66f, 1.05f) : 1.f);"),
("for (float t : {0.f, .24f, .5f, .78f}) { const float z = mixf(-.16f, foot.z - R * .10f, t),","for (float t : {0.f, .24f, .5f, .78f}) { const float z = t == 0 ? -.10f : t < .3f ? std::min(.13f, foot.z * .4f) : mixf(-.16f, foot.z - R * .10f, t),"),
("+ (t > 0 ? 0.f : root)))","+ (t == 0 ? root * 1.25f : t < .3f ? root * .30f : 0.f)))"),
("    { Rng q(uint64_t(var) + 55); for (size_t me = 1;","""    const vec3 crown0 = G.s[0].p.back(); const bool low = K.B.cord > 0 && crown0.z < 1.6f; auto isCord = [&](size_t me) { const Seg& s = G.s[me]; if (!low || s.stub || s.level != 1 || root[me].first < 0 || s.r[0] < .022f) return false; const Seg& u = G.s[size_t(root[me].first)]; return length(u.p[size_t(root[me].second)] - crown0) < K.R0 * 1.2f; }; float sum = 0; for (size_t me = 1; me < G.s.size(); me++) if (isCord(me)) sum += drawn[me].rr.empty() ? sq(drawn[me].r[0]) : sq(drawn[me].rr[0]);      // together the limbs of a short stem are not thicker than the stem
    { Rng q(uint64_t(var) + 55); for (size_t me = 1;"""),
("const Bole::Tube* up = K.find(root[me].first); if (!up) continue;","const bool cords = isCord(me); const Bole::Tube* up = cords ? &K.t[0] : K.find(root[me].first); if (!up) continue;"),
("const float a0 = root[me].first ? length(foot - ps.p[0]) : 0; if (root[me].first ?","const float a0 = root[me].first && !cords ? length(foot - ps.p[0]) : 0; if (cords ? false : root[me].first ?"),
("r0 < .034f) continue;","r0 < (cords ? .022f : .034f)) continue;"),
("const bool cords = up->trunk && K.B.cord > 0 && K.t[0].p.back().z < 1.6f; const float R =","const float R ="),
("const bool rim = last && up->trunk && r0 < R * .72f; if (!s.stub && rim && cords) { more = cord(f, foot, Bole::along(*up, up->s.back()), q); drawn[me] = f; }","const bool rim = cords || (last && up->trunk && r0 < R * .72f); if (cords) { more = cord(f, foot, Bole::along(*up, up->s.back()), q, std::min(1.f, K.R0 * 1.08f / std::sqrt(std::max(1e-6f, sum)))); drawn[me] = f; }"),
("clampf(r0 * .55f, .020f, .06f) : clampf(r0 * .5f, .03f, .12f)","clampf(r0 * .36f, .014f, .04f) : clampf(r0 * .36f, .03f, .09f)"),
])
