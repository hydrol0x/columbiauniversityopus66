def ed(p,reps):
    s=open(p).read()
    for a,b in reps:
        assert s.count(a)==1,(p,s.count(a),a[:110]); s=s.replace(a,b)
    open(p,'w').write(s)
ed('src/trees.cpp',[("{o, o + 1, o + 9, o, o + 9, o + 8}); }\n        for (int f","{o, o + 9, o + 1, o, o + 8, o + 9}); }\n        for (int f") if False else ("m.i.insert(m.i.end(), {o, o + 1, o + 9, o, o + 9, o + 8}); }","m.i.insert(m.i.end(), {o, o + 9, o + 1, o, o + 8, o + 9}); }"),
 ("if (f) m.i.insert(m.i.end(), {c, c + e, c + e + 1}); else m.i.insert(m.i.end(), {c, c + e + 1, c + e});","if (f) m.i.insert(m.i.end(), {c, c + e + 1, c + e}); else m.i.insert(m.i.end(), {c, c + e, c + e + 1});"),
 # ivy: loose, mottled clumps instead of flat rosettes
 ("float a = k * 2.4f + g.gauss() * .4f, sz = l ? .30f : .23f; vec3 o{std::cos(a), std::sin(a), 0}; vec3 d = normalize(o + vec3{0, 0, g.range(.12f, .55f)}), s = normalize(cross(d, vec3{0, 0, 1})); card(P.lod[l], vec3{g.gauss() * .09f, g.gauss() * .09f, .008f} - o * .04f, d, s, sz, sz, 7, {}, normalize(vec3{g.gauss() * .25f, g.gauss() * .25f, 1}), .86f, .06f); }",
  "float a = g.f() * 6.283f, sz = l ? .27f : g.range(.15f, .21f); vec3 o{std::cos(a), std::sin(a), 0}; vec3 d = normalize(o + vec3{0, 0, g.range(.15f, 1.1f)}), s = normalize(cross(d, vec3{g.gauss() * .4f, g.gauss() * .4f, 1})); uint8_t b = uint8_t(150 + g.i(105)); card(P.lod[l], vec3{g.gauss() * .13f, g.gauss() * .13f, .004f}, d, s, sz, sz, 7, {b, b, b}, normalize(vec3{g.gauss() * .45f, g.gauss() * .45f, 1}), .95f, .06f); auto& V = P.lod[l].v; V[V.size() - 4].ex[2] = V[V.size() - 3].ex[2] = 90; }"),
 ('void scatter_dummy','') if False else ("|| (bed && (bed > 0) != litterBed(c.x, c.y))) continue;","|| (bed && (bed > 0) != litterBed(p.x, p.y)) || (bed < 0 && inMulch(w, p))) continue;"),
 ("static void scatter(World& w,","static bool inMulch(const World& w, vec3 p) {      // the ring of bark round a trunk stays free of ivy\n    static std::vector<vec2> T; static bool once = false; if (!once) { once = true; for (auto& t : w.trees) if (std::fabs(t.p.x) < 190 && std::fabs(t.p.y) < 330) T.push_back({t.p.x, t.p.y}); } for (auto& t : T) if (std::fabs(t.x - p.x) < .9f && std::fabs(t.y - p.y) < .9f && length(t - vec2{p.x, p.y}) < .9f) return true; return false;\n}\nstatic void scatter(World& w,")])
ed('src/world.cpp',[("bool litterBed(float x, float y) { return x > -50","bool litterBed(float x, float y) { if (y > -202.5f && y < -130 && ((x > -12.2f && x < -9.1f) || (x > 8.1f && x < 11.2f))) return true; return x > -50"),
 ("// the plane-tree beds around Low hold fallen leaves, not ivy","// the plane-tree beds around Low hold fallen leaves, not ivy; so do the strips by South Field's walks, under the wrapped shrubs"),
 ("{M_IVY, 1.5f, 1, 0, 1.2f, 2.0f, 2.0f, 2.2f, 7}","{M_IVY, 1.5f, 1, 0, 1.f, 3.2f, 2.5f, 2.6f, 7}")])
ed('shaders/gbuffer.frag',[("vec3 dorm = vec3(1.27, 1.05, .40);","float gr = vnoise(vP.xy * .8 + 5.) * .5 + vnoise(vP.xy * 2.9) * .3 + vnoise(vP.xy * .21 + 9.) * .2; vec3 dorm = mix(vec3(1.22, 1.20, .60), vec3(1.84, 1.38, .88), smoothstep(.34, .66, gr));")])
s=open('src/b_planting.cpp').read()
i=s.index("    // between the stone benches"); j=s.index("    // mulch rings")
s=s[:i]+'''    // bench to bench along the two strips, hedge behind and walk in front; a short one at the gate
    const float by[6] = {-130.6f, -136.6f, -152.f, -167.6f, -182.6f, -201.6f}; uint64_t sd = 11;
    for (float x : {-10.1f, 9.1f}) for (int k = 0; k < 5; k++) {
        float y = by[k] - (k ? 1.35f : .1f), e = by[k + 1] + (k < 4 ? 1.35f : .2f); while (y - e > 1.f) { Rng g(sd * 7); float l = std::min(y - e, g.range(2.6f, 5.2f)); if (y - e - l < 1.2f) l = y - e; float y1 = y - l; bool gate = false; for (float gy : {-132.5f, -160.1f}) { if (y > gy - 1.25f && y1 < gy + 1.25f) { if (y > gy + 2.f) { y1 = gy + 1.25f; } else { y = gy - 1.25f; gate = true; } } } if (gate) continue; if (y - y1 > .8f) wrapped(w, {x + g.gauss() * .04f, y1 + .04f}, {x + g.gauss() * .04f, y - .04f}, g.range(.80f, .95f), g.range(.40f, .52f), sd++); else sd++; y = y1; }
    }
'''+s[j:]
s=s.replace("hp.push_back({t, g.gauss() * wd * .06f, g.range(.36f, .52f), g.range(.72f, 1.08f)});","hp.push_back({t, g.gauss() * wd * .06f, g.range(.40f, .60f), g.range(.74f, 1.06f)});")
s=s.replace("t += g.range(.52f, .80f)","t += g.range(.60f, .95f)")
s=s.replace("m.tint = {uint8_t(168 + g.i(14)), uint8_t(148 + g.i(10)), uint8_t(118 + g.i(10))};","m.tint = {uint8_t(158 + g.i(14)), uint8_t(149 + g.i(12)), uint8_t(122 + g.i(10))};")
a='''    auto it = w.ground.find("lawn"); if (it == w.ground.end()) return; MeshBuilder& m = w.st; int cnt = 0;'''; assert a in s
s=s.replace(a,'''    MeshBuilder& m = w.st; int cnt = 0;''')
a='''bool in = false; for (auto& s : it->second) {'''; assert a in s
s=s.replace(a,'''bool in = false; for (const char* sf : {"lawn", "ivy"}) if (auto it = w.ground.find(sf); it != w.ground.end() && !in && (sf[0] == 'l' || !litterBed(c.x, c.y))) for (auto& s : it->second) {''')
s=s.replace("m.tint = {uint8_t(196 + g.i(24)), uint8_t(168 + g.i(16)), uint8_t(160 + g.i(16))};","m.tint = {uint8_t(128 + g.i(18)), uint8_t(96 + g.i(12)), uint8_t(92 + g.i(12))};").replace("M_LITTER);","M_GRAVEL);").replace("g.range(.75f, 1.25f), z0","g.range(.85f, 1.25f), z0")
open('src/b_planting.cpp','w').write(s)
p='tools/cook_ground.py'; s=open(p).read()
a="def ivyset(rg, mm, S0): return [lobed(rg, S0, mm, rg.uniform(34, 50), IVYL, np.array([.215, .315, .125])"; assert a in s
s=s.replace(a,"def ivyset(rg, mm, S0): return [lobed(rg, S0, mm, rg.uniform(34, 50), IVYL, np.array([.250, .315, .145])").replace("OVAL, np.array([.275, .375, .135])","OVAL, np.array([.315, .375, .155])")
s=s.replace('x, y in rg.random((190, 2)) * N: K.put','x, y in rg.random((150, 2)) * N: K.put')
open(p,'w').write(s)
