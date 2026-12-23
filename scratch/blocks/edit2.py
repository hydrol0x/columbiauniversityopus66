def edit(p,reps):
    s=open(p).read()
    for a,b in reps:
        assert s.count(a)==1,(p,s.count(a),a[:120]); s=s.replace(a,b)
    open(p,'w').write(s)
A='src/area_blocks.cpp'; B='src/blocks_plans.inl'
edit(A,[
# cartouche under the hood also at middle distance
("if (!l) { k.bx({0, -.24f}, {0, .24f}, {-1, -.86f}, {-1, -.34f}, -.30f, .02f, ST_);","if (l < 2) { k.tint = {255, 250, 240}; k.useInst = 0; k.bx({0, -.24f}, {0, .24f}, {-1, -.86f}, {-1, -.34f}, -.30f, .02f, ST_); k.useInst = 1; k.tint = {}; }\n        if (!l) {"),
('part(w, "bk_aprn", 3, 34, 110, 520,','part(w, "bk_aprn", 3, 80, 180, 520,'),('part(w, "bk_seg", 3, 34, 110, 520,','part(w, "bk_seg", 3, 80, 180, 520,'),
("Tint jt{118, 110, 100} /* the joints */;","Tint jt{118, 110, 100} /* the joints */, hood{0, 0, 0} /* sooty shelves and balcony slabs, 0 as the trim */;"),
('w.put("bk_shelf", fp(F, c.ux, 0, zc), F.yaw, c.k == \'d\' ? 1.25f : ww / 2, hh, P.tr);','w.put("bk_shelf", fp(F, c.ux, 0, zc), F.yaw, c.k == \'d\' ? 1.25f : ww / 2, hh, P.hood.r ? P.hood : P.tr);'),
('else w.put(ww > 1.4f ? "bk_balcw" : "bk_balcn", fp(F, c.x, 0, zc), F.yaw, ww / 2 + .04f, hh, P.tr); }','else w.put(ww > 1.4f ? "bk_balcw" : "bk_balcn", fp(F, c.x, 0, zc), F.yaw, ww / 2 + .04f, hh, P.hood.r ? P.hood : P.tr); }'),
("P.blind * .4f : P.blind)) continue;","P.blind * .4f : (s.f & STONE) && P.blind > .5f && P.blind < .88f ? P.blind * .6f : P.blind)) continue;"),
("(P.blind > .8f ? .94f : .76f)","(P.blind > .8f ? .94f : .84f)"),
("q.hid || q.f.f.len < 1.6f ||","q.hid || P.pat[sideOf(q.f.f)] == \".\" || q.f.f.len < 1.6f ||"),
("const Tint PG{176, 194, 188}, GR{214, 198, 192};","const Tint PG{116, 138, 132}, GR{214, 198, 192};"),
("m.tint = {52, 58, 60}; for (int k = 0; k < 7; k++)","m.tint = {26, 29, 32}; for (int k = 0; k < 7; k++)"),
("const int N = 12; for (int k = 0; k < N; k++) { float a = x0 - .3f + (x1 - x0 + .6f) * k / N, b = x0 - .3f + (x1 - x0 + .6f) * (k + 1) / N, za = top(a), zb = top(b); m.quad({a, y0 - .2f, za}, {b, y0 - .2f, zb}, {b, y1 + .12f, zb}, {a, y1 + .12f, za}, M_PAINT); m.quad(","const float xs[] = {x0 - .3f, 155.6f, 157, 158.4f, 161, 163.7f, 166.4f, 169.05f, 171.5f, 174, 176.4f, x1 + .3f}; for (int k = 0; k + 1 < 12; k++) { float a = xs[k], b = xs[k + 1], za = top(a), zb = top(b); const bool in = a > 158 && b < 169.1f; const float ye = in ? -160.5f : y1 + .12f; m.quad({a, y0 - .2f, za}, {b, y0 - .2f, zb}, {b, ye, zb}, {a, ye, za}, M_PAINT); if (!in) m.quad("),
("w.put(\"bk_rib\", {150.79f, -201.5f - k * 1.74f, 73.2f - r * 3.5f}, -PI / 2, .87f, .88f, {188, 182, 170});","w.put(\"bk_rib\", {150.79f, -201.5f - k * 1.74f, 73.25f - r * 3.5f}, -PI / 2, .87f, .82f, {128, 124, 116});"),
("        const Face A{{148.38f, -155.1f, 0}, -PI / 2, 26.5f};","        m.tint = GR; m.box({150.36f, -154.3f, 40}, {150.6f, -151.25f, 64.7f}, M_LIMESTONE, 8); m.tint = {};\n        const Face A{{148.38f, -155.1f, 0}, -PI / 2, 26.5f};"),
("const Tint ST2{226, 212, 196}, TR2{204, 192, 184};","const Tint ST2{250, 238, 224}, TR2{228, 218, 210};"),
])
edit(B,[
("P.bt = {226, 210, 178}; P.st = {250, 236, 220}; P.tr = {232, 218, 194};","P.bt = {218, 208, 186}; P.st = {250, 240, 230}; P.tr = {224, 214, 196}; P.hood = {150, 138, 126};"),
("P.body = M_BRICK_PALE; P.bt = {244, 240, 232}; P.st = P.tr = {240, 236, 228}; P.sash = DK; P.cor = C_THIN; P.par = 1.0f; P.ac = .20f;","P.body = M_LIMESTONE; P.bt = {244, 230, 200}; P.st = P.tr = {240, 230, 212}; P.jt = {150, 138, 122}; P.sash = DK; P.cor = C_THIN; P.par = 1.0f; P.ac = .20f;"),
("{198, 182, 154}, M_BRICK_PALE});","{186, 166, 136}, M_LIMESTONE});"),
("P.bt = {158, 146, 146}; P.st = {226, 212, 196}; P.tr = {204, 192, 184};","P.bt = {146, 136, 137}; P.st = {250, 238, 224}; P.tr = {228, 218, 210};"),
("Q.cor = C_COPPER; Q.corH = .7f; Q.corP = .45f; return true; }","Q.cor = C_PLAIN; Q.ct = {58, 92, 84}; Q.bt = {255, 236, 236}; return true; }"),
("P.bt = {222, 196, 160}; P.st = P.tr = {226, 206, 176};","P.bt = {208, 194, 176}; P.st = P.tr = {214, 202, 186};"),
])
