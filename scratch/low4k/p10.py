S='/tmp/claude-0/s/948675706019/scratchpad/low4k/'
def edit(p,rs):
    s=open(p).read()
    for a,b in rs:
        assert s.count(a)==1,(a[:90],s.count(a)); s=s.replace(a,b)
    open(p,'w').write(s)
edit('tools/blender/columns.py',[
 ('def ionic_capital(b, r, z0, lod):','def ionic_capital(b, r, z0, lod, seg=(20, 10, 6), bol=(24, 12, 7), eh=.42):'),
 ('"""r: upper shaft radius; z0: volute bottom.','"""r: upper shaft radius; z0: volute bottom; seg, bol: points on one turn of a volute and round a bolster; eh: height of the echinus in r.'),
 ('n = (20, 10, 6)[lod]; rr','n = seg[lod]; rr'),('m = (24, 12, 7)[lod]; tt','m = bol[lod]; tt'),('ne = 16; hw = .42 * r','ne = 16; hw = eh * r')])
edit('tools/blender/b_low_carving.py',[('col.ionic_capital(b, r1, zc, l)','col.ionic_capital(b, r1, zc, l, (40, 14, 8), (40, 16, 8), .485)'),
 ('pt = mat("PAINT", (112, 110, 116)); lt = mat("PAINT", (102, 100, 106))','pt = mat("PAINT", (88, 86, 90)); lt = mat("PAINT", (82, 80, 84))')])
for f in ('tools/blender/b_low.py',S+'b_low.clean.py'): edit(f,[('three(cv.door), (30, 90, 1e9), dict(ao=.04)','three(cv.door), (30, 90, 1e9), dict(ao=0)')])
edit('src/b_low.cpp',[
 ('{.09f, .74f}, {.14f, .75f}, {.17f, .92f}, {.17f, .95f}, {.02f, .98f}, {.02f, 1.80f}, {.05f, 1.82f}, {.13f, 1.98f}, {.16f, 2.0f}, {.33f, 2.02f}','{.09f, .74f}}, 61.0f, L, T); ring(w, D, {{.09f, .74f}, {.14f, .75f}, {.17f, .92f}, {.17f, .95f}}, 61.0f, L, CARVE); ring(w, D, {{.17f, .95f}, {.02f, .98f}, {.02f, 1.80f}}, 61.0f, L, T); ring(w, D, {{.02f, 1.80f}, {.05f, 1.82f}, {.13f, 1.98f}, {.16f, 2.0f}}, 61.0f, L, CARVE); ring(w, D, {{.16f, 2.0f}, {.33f, 2.02f}'),
 ('{.06f, .28f}, {.10f, .30f}, {.20f, .46f}, {.26f, .55f}, {.50f, .57f}','{.06f, .28f}, {.10f, .30f}}, 66.40f, L, T); ring(w, C, {{.10f, .30f}, {.20f, .46f}, {.26f, .55f}}, 66.40f, L, CARVE); ring(w, C, {{.26f, .55f}, {.50f, .57f}'),
 ('{.06f, .64f}, {.11f, .65f}, {.14f, .84f}, {.14f, .87f}, {.0f, .90f}, {.0f, 1.78f}, {.04f, 1.80f}, {.14f, 1.98f}, {.20f, 2.06f}}, ZA, L, T);','{.06f, .64f}}, ZA, L, T); ring(w, P, {{.06f, .64f}, {.11f, .65f}, {.14f, .84f}, {.14f, .87f}}, ZA, L, CARVE); ring(w, P, {{.14f, .87f}, {.0f, .90f}, {.0f, 1.78f}}, ZA, L, T); ring(w, P, {{.0f, 1.78f}, {.04f, 1.80f}, {.14f, 1.98f}, {.20f, 2.06f}}, ZA, L, CARVE);'),
 ('rowFit(w, A, 67.0f, 1.f, .052f, "low_egg", CARVE);','rowFit(w, A, 67.0f, 1.f, .035f, "low_egg", CARVE, .64f, .5f);'),
 ('{.02f, .12f}, {.12f, .30f}, {.20f, .31f}, {.20f, .48f}','{.02f, .12f}}, 66.87f, L, inkOf(T, .62f)); ring(w, A, {{.02f, .12f}, {.12f, .30f}}, 66.87f, L, CARVE); ring(w, A, {{.12f, .30f}, {.20f, .31f}, {.20f, .48f}')])
