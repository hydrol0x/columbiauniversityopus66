import re
def ed(p,subs):
    s=open(p).read()
    for a,b in subs:
        if isinstance(a,tuple):      # from a (kept out) to c (kept)
            i=s.index(a[0]); j=s.index(a[1],i); s=s[:i]+b+s[j:]
        else: assert s.count(a)==1,(p,s.count(a),a); s=s.replace(a,b)
    open(p,'w').write(s)
ed('src/props.cpp',[(' else if (s == "bench") put(w, "campus_bench", x, y, h); else if (s == "bench_stone") put(w, "stone_bench", x, y, h);',''),
  (' else if (s == "exedra") put(w, "exedra_bench", x, y, h); /* tempietto: area_southeast.cpp */','      // benches: area_benches.cpp; tempietto: area_southeast.cpp'),
  ('else if (s == "bench") put(w, "campus_bench", q.x, q.y, yaw);','else if (s == "bench") put(w, "wf_bench", q.x, q.y, yaw);')])
ed('src/area_broadway.cpp',[('put("campus_bench", c + s * 2.15f','put("wf_bench", c + s * 2.15f'),('put("campus_bench", c + s * 1.1f, y','put("wf_bench", c + s * 1.3f, y')])
ed('src/area_chapelcourt_grounds.cpp',[(('    { MeshBuilder m; m.tint = BLACK;       // steel strap bench','    { MeshBuilder m; m.tint = BLACK;       // round pedestal table'),''),
  ('w.put("stone_bench", {x, Y(58.35f), ZL}, 0, 0, 0, STONE); ',''),('low beds at the foot of the steps, stone benches beyond','low beds at the foot of the steps; every bench stands in area_benches.cpp'),
  ('w.put("strap_bench", {84.4f, Y(49.0f), ZC}, s > 0 ? 0 : PI); w.put("strap_bench", {88.5f, s > 0 ? 49.0f : 32.2f, ZC}, s > 0 ? 0 : PI); ',''),('// benches backing on to the planters and tables in the bays','// tables in the bays'),
  (' w.put("strap_bench", {74.0f, 50.0f, ZL}, PI / 2);',''),(' for (float y : {-20.4f, -26.6f, -32.9f}) w.put("stone_bench", {96.52f, y, G(96.4f, y)}, PI / 2, 0, 0, STONE);',''),(' w.put("strap_bench", {99.2f, -53.5f, G(98.4f, -53.5f)}, -PI / 2);','')])
ed('src/area_revson.cpp',[(('    own(w, "rv_bench"','    own(w, "rv_ring"'),''),(' for (float y : {-59.2f, -53.0f, -47.9f, -42.6f, -36.6f, -31.0f, -25.6f}) put("rv_bench", 143.75f, y, 90);','')])
ed('src/area_southeast.cpp',[(('    { MeshBuilder m; m.tint = PS;                                             // slab on two','}\n\n// ---- edgings'),''),
  ('// slab benches on the edge of the paving, tables with four seats','// tables with four seats; the benches on the edge of the paving are in area_benches.cpp, here only the places the planting has to leave free'),
  ('{ w.put("se_bench", {b.x, b.y, w.groundZ(b.x, b.y)}, PI / 2); for (float d : {-.8f, 0.f, .8f}) keep.push_back({b.x, b.y + d, .85f}); }','for (float d : {-.8f, 0.f, .8f}) keep.push_back({b.x, b.y + d, .85f});'),
  ('B{81.35f, -163.4f}, B{81.35f, -173.6f}, B{90.6f, -166.0f}, B{90.6f, -173.8f}, B{81.45f, -219.0f}, B{81.45f, -210.8f}, B{90.4f, -217.0f}, B{90.5f, -209.6f}','B{80.75f, -163.3f}, B{81.55f, -173.0f}, B{90.3f, -163.9f}, B{90.2f, -173.65f}, B{82.5f, -220.4f}, B{80.95f, -208.5f}, B{90.35f, -218.9f}, B{90.35f, -208.4f}'),
  (('    { float z = w.groundZ(MEM.x, -182.9f); w.put("se_seat"','    // spreading juniper'),''),
  ('    for (float x : {59.6f, 63.0f, 66.4f, 69.8f}) w.put("se_bench", {x, -229.0f, w.groundZ(x, -228.6f)}, 0);\n',''),('    w.put("se_bench", {67.7f, -137.16f, w.groundZ(67.7f, -138.1f)}, 0, 0, 0, {}, 1.06f);\n',''),
  (' w.put("se_bench", {105.6f, -143.6f, w.groundZ(105.6f, -142.6f)}, 0);',''),('// before it: bins, and a slab bench against Hartley','// before it: bins')])
ed('src/area_southwest.cpp',[('for (float d : {east ? 4.6f : 5.1f, east ? 15.3f : 15.6f}) { float x = e + s * d; w.put("stone_bench", {x, -119.98f, w.groundZ(x, -119.9f)}, PI); } ',''),
  ('    for (float x : {-59.6f, -64.4f, -69.2f}) w.put("fu_bench", {x, -145.62f, g(x, -145.5f)}, 0);\n',''),(' w.put("stone_bench", {-43.32f, -139.3f, g(-43.3f, -139.3f)}, PI / 2);','')])
ed('src/area_statues.cpp',[(('    for (float x : {-46.70f, -51.45f}) put(w, "st_slabbench"','    tub(w, -53.75f'),''),('    stretched(w, "stone_bench", "st_slabbench", {1.227f, 1.03f, 1.03f});\n','')])
ed('src/area_uppercampus.cpp',[('place(w, "campus_bench", -43.0f, 90.6f, -90); place(w, "campus_bench", -43.0f, 94.0f, -90); place(w, "stone_bench", -41.7f, 70.9f, -90); place(w, "campus_bench", 42.5f, 159.86f, 180); place(w, "campus_bench", 44.8f, 145.7f, 0);','')])
ed('src/b_butler.cpp',[(' w.put("butler_bench", fp(f, xd + s * 3.75f, -.10f, ZT), PI, 0, 0, W0);','')])
ed('src/b_furnald.cpp',[(('    { MeshBuilder m; m.tint = {232, 228, 218}; for (float s : {-.80f, .80f})','    // leaves still hanging: the maroon'),''),
  (('      for (float y : {-153.0f, -157.65f, -162.35f','      // panelled piers'),'')])
ed('src/b_havemeyer.cpp',[(' w.put("stone_bench", {X1 + .86f, 93.45f, 46.26f}, PI / 2, 0, 0, sp.stone);      // pale paving strip and the bench at its north end','      // pale paving strip; the bench at its north end is in area_benches.cpp')])
ed('src/area_riverside.cpp',[(('    for (int big = 0; big < 2; big++) { // World','    for (int v = 0; v < 9; v++) { // quarried'),''),('"rp_bench5" : "rp_bench2"','"rp_settee_long" : "rp_settee"')])
ed('tools/campus_layout.py',[('; pt("exedra", 36.2, 0, 90); pt("exedra", -37.4, 0, -90)',''),(('# benches: long granite/wood benches','for x, y in ((89, 164)'),'# benches: src/area_benches.cpp\n')])
