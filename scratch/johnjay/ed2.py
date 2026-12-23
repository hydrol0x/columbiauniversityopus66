f='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a7f067ec539eee886/src/b_johnjay.cpp'; s=open(f).read()
def r(a,b):
    global s
    assert s.count(a)>=1,(a[:80],s.count(a)); s=s.replace(a,b)
r("47.03f, .92f","47.03f, 1.05f"); r("aw = 1.90f","aw = 1.95f"); r("bool tall = false; };","bool street = false; };")
r("lv.push_back({40.12f, R(L, T)});","lv.push_back({40.12f, R(L, q.street ? TD : T)});")
r("S.rows = levels(q.z0, lv); facade(w, f, S);\n}","S.rows = levels(q.z0, lv); facade(w, f, S); if (q.street) plinth(w, f, 0, f.len);\n}")
r("// limestone base with round-headed windows;","void plinth(World& w, const Face& f, float x0, float x1) { bar(w, f, x0, x1, -.08f, ZB, 40.28f, L, TD, 8 | 16); bar(w, f, x0, x1, -.16f, 40.28f, 40.40f, L, TD); bar(w, f, x0, x1, -.11f, 40.40f, 40.54f, L, T, 8 | 32); }      // street sides: smooth plinth with a moulded cap under the sills\n// limestone base with round-headed windows;")
a=s.index("    { Face f = mk(A5, B0, ZB); q.arches.clear();"); b=s.index("    std::vector<vec2> p{B4, B5, A7, A0, A5, A6, B0};")
s=s[:a]+"""    { Face f = mk(A5, B0, ZB); q.arches = {2.87f, 6.1f, 11.3f, 14.5f, 18.95f, 22.05f}; q.sill = 40.56f; q.street = true; base(w, f, q); for (float t : q.arches) w.put("jj_guard", fp(f, t, 0, 40.60f), f.yaw); parapet(w, mk(A6, B0, 0), .02f, 6.94f, 47.03f, 1.05f, {{2.08f, 1.9f}, {5.18f, 1.9f}}); }
    { Face f = mk(A0, A5, ZB); q.arches.clear(); const float m = 31.08f, t[3] = {2.83f, 6.05f, 9.25f}; std::vector<vec2> o; for (int k = 0; k < 3; k++) q.arches.push_back(t[k]); for (int k = -5; k <= 5; k++) { q.arches.push_back(m + k * 3.4f); o.push_back({m + k * 3.4f, 2.1f}); } for (int k = 2; k >= 0; k--) q.arches.push_back(f.len - t[k]);
      FacadeSpec S; S.sash = FRM; S.seedBase = 78; S.centers = q.arches; S.mod = [](const Face&, int r, int k, int, Row& c) { if (k == 8 && r == 2) { c.win = ""; c.ww = 2.65f; c.sill = .02f; c.wh = 45.25f - 38.46f; } }; S.rows = levels(ZB, {{38.42f, R(L, TD)}, {38.44f, R(L, TD)}, {45.45f, R(L, T, "jj_dining", 1.95f, 45.25f - 40.56f, 40.56f, nullptr, true, .36f)}, {ZL, R(L, T)}}); facade(w, f, S); streetDoor(w, f, m); parapet(w, f, 10.32f, 50.40f, 47.03f, 1.05f, o); plinth(w, f, 0, m - 1.36f); plinth(w, f, m + 1.36f, f.len); }
"""+s[b:]
# street door without a canopy
a=s.index("    // canopy\n"); b=s.index("    for (int s = -1; s <= 1; s += 2) lamp(w, f, x + s * 1.74f",a); s=s[:a]+"    b.tint = {}; b.frame({0, 0, 0});\n"+s[b:]
r("light(w, fp(f, x, -1.5f, cz - .1f), WARM, 1500, 9); ",""); r("three arches under a glass and iron canopy, two steps up from the pavement","one of the arches carried down to the pavement (its form is a guess)")
open(f,'w').write(s)
p='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a7f067ec539eee886/tools/blender/b_johnjay.py'; t=open(p).read()
t=t.replace("def letters(","""def drop(lod):
    \"\"\"carved pendant under the sill of the middle window on the 114th Street wings: a scrolled bracket ending in a tassel; origin at the wall under the sill\"\"\"
    b = Build(); b.mat(mat("LIMESTONE", STONE)); S = (10, 6)[lod]; b.box((-.20, -.13, -.05), (.20, .02, 0), "b"); b.lathe([(.0, -.52), (.022, -.49), (.034, -.45), (.020, -.41), (.055, -.36), (.075, -.29), (.13, -.18), (.165, -.10), (.17, -.05)], S, (0, .02, 0), PI, 2 * PI)
    if lod == 0:
        for s in (-1, 1): b.tube([(s * (.14 + r * math.cos(a)), -.08, -.12 + r * math.sin(a)) for a, r in zip(np.linspace(1.2, 7.4, 10), np.linspace(.06, .012, 10))], .013, 4)
        for x in (-.05, 0, .05): b.tube([(x * 1.8, -.12 + abs(x), -.12), (x, -.07, -.30), (x * .3, -.03, -.42)], .012, 4, caps=False)
    return b.obj("drop", 40)
def letters(""",1)
t=t.replace("""     "jj_cap": lambda""","""     "jj_drop": lambda: ship("jj_drop", [drop(l) for l in range(2)], (40, 500), ao=.15, ground=False),
     "jj_cap": lambda""")
open(p,'w').write(t)
