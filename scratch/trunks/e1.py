import os
exec(open(os.path.dirname(os.path.abspath(__file__))+'/ed.py').read())
ed('src/trunk.h',[
("stubs, relief, fork; };      //","stubs, relief, fork; float side = 0, waist = 0, cord = 0; };      // side: how much the roots favour one side; waist: how much slimmer a short stem is than its fork; cord: its limbs run down it to the ground as ridges, and how far they stand out;"),
("q.rep = std::max(1, int(2 * PI * at(q, std::min(a * .5f, 1.4f)) / 1.2f + .5f));","q.rep = std::max(1, int(2 * PI * at(q, std::min(a * .5f, 1.4f)) * fineBark(h) / 1.2f + .5f));"),
("h.bark == M_BARK_PLANE ? .55f : .62f)); } o += R0 * (B.flare * f1 * (.45f + .55f * best) + B.toe * f2 * best); }","h.bark == M_BARK_PLANE ? .55f : .62f)); } o += R0 * (B.flare * f1 * (.45f + .55f * best) + B.toe * f2 * best) * (1 + B.side * std::cos(a - ph)); }"),
("const float vs = hb.bark == M_BARK_ROUGH || hb.bark == M_BARK_SHAG ? .5f : 1.f;","const float vs = (hb.bark == M_BARK_ROUGH || hb.bark == M_BARK_SHAG ? .5f : 1.f) * fineBark(hb), v1 = vs / fineBark(hb);"),
("vv = q.v0 * 2.4f * (vs * 2) / 2 + s1","vv = q.v0 * 2.4f * (v1 * 2) / 2 + s1"),
("struct Build {","static float fineBark(const Habit& h) { return h.leaf == 7 && h.bark == M_BARK_ROUGH ? 2.4f : 1.f; }      // the slender maples carry the rough sheet at a smaller scale: threads a centimetre wide\nstruct Build {"),
])
ed('src/trees.cpp',[
("int(2 * PI * s.r[0] / 1.2f + .5f)); const float vs = h.bark == M_BARK_ROUGH || h.bark == M_BARK_SHAG ? .5f : 1.f;","int(2 * PI * s.r[0] * fineBark(h) / 1.2f + .5f)); const float vs = (h.bark == M_BARK_ROUGH || h.bark == M_BARK_SHAG ? .5f : 1.f) * fineBark(h);"),
("    return {.26f * k + .10f, 5, .12f, .06f, .07f, 3, 4, 0, 1, 0, .55f};      // smooth barks","""    if (is("jmaple") || is("dmaple")) return {.03f, 5, .10f, .05f, .10f, 2, 2, 0, 0, 0, .55f, .5f, .20f, .13f};      // a slim stem out of which the limbs part, grown together like the fingers of a glove
    if (is("cherry")) return {.05f, 5, .26f, .07f, .07f, 2, 3, 0, 1, 0, .55f, .85f, .24f, .05f};      // slimmer than its fork (tour 412), the roots strong on one side
    return {.12f * k + .08f, 5, .16f, .06f, .07f, 3, 4, 0, 1, 0, .55f, .5f};      // smooth barks"""),
("K.sheet = h.bark == M_BARK_ROUGH ? 0 :","K.sheet = fineBark(h) > 1 ? -1 : h.bark == M_BARK_ROUGH ? 0 :"),
("const bool whole = top < 7.f; K.add(s0, true, whole ? L : 5.4f, .08f, 0, q); K.zc = whole ? top + 3.f : Bole::axis(K.t[0], 5.4f).z; K.R0 = Bole::at(K.t[0], std::min(L * .6f, 1.5f));","""const bool whole = top < 7.f; Seg st = s0;
        if (K.B.waist > 0 && top < 2.6f) {      // a short stem: it leans and bows on its way up, and is slimmest between the ground and the fork
            const float a = q.range(-PI, PI), b = a + q.range(1.f, 2.4f), lean = std::min(.24f * top, .55f * s0.r[0]), bow = std::min(.09f * top, .20f * s0.r[0]); st.p.clear(); st.r.clear(); st.rr.clear(); size_t k = 0; float at = 0; const int N = 9;
            for (int i = 0; i <= N; i++) { const float s = L * i / N; while (k + 2 < s0.p.size() && at + length(s0.p[k + 1] - s0.p[k]) < s) { at += length(s0.p[k + 1] - s0.p[k]); k++; } const float t = clampf((s - at) / std::max(1e-4f, length(s0.p[k + 1] - s0.p[k])), 0, 1), u = clampf((mix(s0.p[k], s0.p[k + 1], t).z) / top, 0, 1), o = -lean * (1 - u) * (1 - u), e = bow * std::sin(PI * u); st.p.push_back(mix(s0.p[k], s0.p[k + 1], t) + vec3{std::cos(a) * o + std::cos(b) * e, std::sin(a) * o + std::sin(b) * e, 0}); st.r.push_back(mixf(s0.r[k], s0.r[k + 1], t) * (1 - K.B.waist * smoothstep(1.f, .35f, u))); }
        }
        K.add(st, true, whole ? L + .2f : 5.4f, .08f, 0, q); K.zc = whole ? top + 3.f : Bole::axis(K.t[0], 5.4f).z; K.R0 = Bole::at(K.t[0], std::min(L * .6f, 1.5f));"""),
("K.marks.push_back({q.range(.35f, zt), q.range(-PI, PI), w0, w0 * q.range(.42f, .85f) * (K.B.burls > 20 ? .85f : .55f), w0 * q.range(.85f, 1.7f), 0, q.f()}); }","K.marks.push_back({q.range(.35f, zt), q.range(-PI, PI), w0, w0 * q.range(.42f, .85f) * (K.B.burls > 20 ? .85f : K.B.waist > 0 ? .32f : .55f), w0 * q.range(.85f, 1.7f), 0, q.f()}); }"),
("    std::vector<Seg> drawn(G.s.size());","""    // short stems: every limb goes on downwards as a ridge on the outside of the stem, turning a little round it, and ends in a root that dives into the ground; between them the bark lies in folds
    auto cord = [&K](Seg& f, vec3 foot, vec3 up, Rng& q) {
        const Bole::Tube& T = K.t[0]; const float R = T.r.back(), S = T.s.back(), strong = K.B.cord > .1f ? q.range(.72f, 1.30f) : 1.f; const size_t n = f.p.size(); float a = 0; const float r0 = f.r[0], rr0 = f.rr.empty() ? r0 : f.rr[0], take = R * 1.5f; std::vector<float> at{0}; for (size_t k = 1; k < n; k++) at.push_back(at[k - 1] + length(f.p[k] - f.p[k - 1])); size_t k = 1; while (k < n && at[k] <= take) k++; if (k + 1 >= n) return 0.f;
        auto thick = [&](float s) { return mixf(strong, 1.f, smoothstep(.25f, 1.4f, s)); }; vec3 d = normalize(f.p[k] - foot), h = d - up * dot(d, up); const float l = length(h); h = h * (1 / std::max(.05f, l)) * std::min(1.f, l * 2.4f); const float rr = rr0 * strong, r = r0 * strong, tw = q.range(.25f, .75f) * (hash11(K.seed) < .5f ? -1.f : 1.f), root = R * std::max(0.f, q.range(-.25f, .85f)); Seg o = f; o.p.clear(); o.r.clear(); o.rr.clear();
        for (float t : {0.f, .24f, .5f, .78f}) { const float z = mixf(-.16f, foot.z - R * .10f, t), s = S * clampf((z - T.p[0].z) / std::max(.05f, foot.z - T.p[0].z), 0, 1), q0 = mixf(.55f, .95f, t), e = tw * (1 - t), ce = std::cos(e), se = std::sin(e); vec3 c = Bole::axis(T, s); c.z = z; const vec3 g{h.x * ce - h.y * se, h.x * se + h.y * ce, 0}; o.p.push_back(c + g * (std::max(0.f, Bole::at(T, s) + R * K.B.cord * mixf(.7f, 1.2f, t) - rr * q0) + (t > 0 ? 0.f : root))); o.r.push_back(r * q0); o.rr.push_back(rr * q0); }
        o.p.push_back(foot + h * std::max(0.f, R * (1 + K.B.cord) - rr * .97f) + up * (R * .30f)); o.r.push_back(r); o.rr.push_back(rr); for (; k < n; k++) { const float g = thick(at[k]); o.p.push_back(f.p[k]); o.r.push_back(f.r[k] * g); o.rr.push_back((f.rr.empty() ? f.r[k] : f.rr[k]) * g); } for (size_t i = 1; i < 5; i++) a += length(o.p[i] - o.p[i - 1]); f = o; return a;
    };
    std::vector<Seg> drawn(G.s.size());"""),
("const float R = up->trunk ? K.R0 : Bole::at(*up, a0 + up->back);","const bool cords = up->trunk && K.B.cord > 0 && K.t[0].p.back().z < 1.6f; const float R = cords ? K.t[0].r.back() : up->trunk ? K.R0 : Bole::at(*up, a0 + up->back); float more = 0;"),
("if (!s.stub && rim) { fork(","if (!s.stub && rim && cords) { more = cord(f, foot, Bole::along(*up, up->s.back()), q); drawn[me] = f; } else if (!s.stub && rim) { fork("),
("K.add(f, false, len, rim ?","K.add(f, false, len + more, more > 0 ? (K.B.cord > .1f ? clampf(r0 * .55f, .020f, .06f) : clampf(r0 * .5f, .03f, .12f)) : rim ?"),
])
ed('src/treegrow.h',[('{"jmaple", M_BARK_SMOOTH,','{"jmaple", M_BARK_ROUGH,'),('.46f, .15f, {120, 106, 106}, {128, 112, 114}}','.46f, .15f, {122, 108, 98}, {128, 112, 114}}'),('{"dmaple", M_BARK_SMOOTH,','{"dmaple", M_BARK_ROUGH,')])
