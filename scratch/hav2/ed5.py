def F(p):
    s=open(p).read()
    def R(a,b,n=1):
        nonlocal s
        c=s.count(a); assert c==n or (n==0 and c>0),(p,c,a[:90]); s=s.replace(a,b)
    def W(): open(p,'w').write(s)
    return R,W
R,W=F('src/b_chandler.cpp')
R("BK{236, 218, 206}, ST{242, 238, 230}, CU{240, 250, 238}, CUD{74, 86, 82}, SASH{52, 62, 58}, BLIND{166, 178, 170}, WHT{214, 218, 224}","BK{228, 210, 212}, ST{228, 224, 216}, CU{236, 250, 232}, CUD{46, 66, 66}, SASH{26, 32, 36}, BLIND{138, 158, 158}, WHT{176, 182, 188}")
R("b.tint = mas::vary({92, 78, 80},","b.tint = mas::vary({142, 118, 120},")
# cornice of the upper building: soot under and over the drip
R("b.tint = ST; mas::run(b, U, true, mas::Mould().to(.13f, 0).out(.02f)","b.tint = mas::shade(ST, .55f); mas::run(b, U, true, mas::Mould().to(.13f, 0).out(.02f)")
# gutter thinner: the slope reaches almost to the edge
R("mas::Mould().to(.30f, 0).to(.385f, 0).up(.03f).cyma(.055f, .13f).up(.09f).out(.01f).up(.03f).to(.36f, .30f).back(), 75.41f, CP)","mas::Mould().to(.30f, 0).to(.385f, 0).up(.03f).cyma(.055f, .09f).up(.04f).to(.36f, .20f).back(), 75.41f, CP)")
R("mas::Mould().to(.36f, 0).to(.30f, -.02f).to(.05f, .10f).to(.05f, .135f).to(-.02f, .15f).to(-.42f, .20f).to(-.50f, .24f), 75.70f, C)","mas::Mould().to(.45f, -.11f).to(.44f, -.08f).to(.40f, -.075f).to(.05f, .10f).to(.05f, .135f).to(-.02f, .15f).to(-.42f, .20f).to(-.50f, .24f), 75.70f, C)")
R("q.seam = {226, 240, 230}; q.welt = {196, 222, 206}; q.wm = CP; q.sw = .022f; q.sh = .035f;","q.seam = {200, 226, 208}; q.welt = {160, 190, 174}; q.wm = CP; q.sw = .03f; q.sh = .055f;")
# main cornice
R("float g = .55f + .5f * hashf(int(h), 3) * hashf(int(h) + i / 7, 5);","float g = .42f + .30f * hashf(int(h), 3) * hashf(int(h) + i / 7, 5);")
R("mas::Mould().out(.02f).up(.05f).ovolo(.05f, .08f).back(), 66.33f, L);","mas::Mould().out(.02f).up(.05f).ovolo(.05f, .08f).back(), 66.33f, L);",1)
R("    b.tint = ST; mas::run(b, P, closed, mas::Mould().to(.165f, 0).ovolo(.03f, .03f).out(.27f).drip(.03f, .02f).out(.05f).up(.24f).out(.012f).up(.05f).ovolo(.045f, .06f).up(.05f).in(.12f), 66.70f, L);",
"""    b.tint = mas::shade(ST, .50f); mas::run(b, P, closed, mas::Mould().to(.165f, 0).ovolo(.03f, .03f).out(.27f).drip(.03f, .02f).out(.05f), 66.70f, L); b.tint = mas::shade(ST, .86f); { mas::Mould m; m.o = .545f; m.z = .05f; m.p.front() = {.545f, .05f, {}, {}}; m.up(.22f); mas::run(b, P, closed, m, 66.70f, L); b.tint = mas::shade(ST, .62f); mas::Mould q; q.o = .545f; q.z = .27f; q.p.front() = {.545f, .27f, {}, {}}; q.out(.012f).up(.05f).ovolo(.045f, .06f).up(.05f).in(.12f); mas::run(b, P, closed, q, 66.70f, L); }      // soffit in shade, a pale face, soot again under the copper""")
W()
R,W=F('src/copper.h')
R("return k.high - .09f + .35f * std::max(0.f, e - .16f); return k.high - .03f","return k.high - .05f + .15f * std::max(0.f, e - .16f); return k.high - .03f"); R('CR_HAVEMEYER{"cu_crestH", 1.33f, .50f, .75f, .42f}','CR_HAVEMEYER{"cu_crestH", 1.33f, .50f, .70f, .34f}')
W()
R,W=F('src/b_havemeyer.cpp')
R("96 + v.ex[2] * 159 / 255 : 150 + v.ex[2] * 105 / 255","160 + v.ex[2] * 95 / 255 : 185 + v.ex[2] * 70 / 255"); R("part(10, 14, {124, 122, 114})","part(10, 14, {176, 174, 166})"); R("sp.blind = {86, 102, 99}","sp.blind = {112, 130, 128}"); R("sp.brick = {193, 192, 187}","sp.brick = {184, 186, 182}"); R("GR{206, 186, 172}","GR{166, 164, 156}")
W()
R,W=F('src/b_havemeyer_wing.cpp')
R("mixf(74, 178, t)","mixf(58, 104, t)"); R("mixf(82, 194, t)","mixf(66, 126, t)"); R("mixf(74, 176, t)","mixf(62, 120, t)"); R("olive soot below, pale green from the shoulder up","olive soot below, grey green from the shoulder up; 528: nearly black against the sky")
i="{ const float z = w.groundZ(-53.6f, 98.6f); b.frame({-54.10f, 98.85f, z}, PI / 2);"; import re
s=open('src/b_havemeyer_wing.cpp').read(); a=s.index(i); z=s.index("      // black bin for salt",a); old=s[a:z]
R(old,"""{ const float z = w.groundZ(-53.6f, 98.6f); b.frame({-54.22f, 98.80f, z}, PI / 2); b.tint = {17, 18, 21}; b.box({-.27f, -.25f, 0}, {.27f, .25f, .44f}, M_PAINT, 16); b.box({-.29f, -.27f, .44f}, {.29f, .27f, .49f}, M_PAINT); b.tint = {30, 32, 38}; b.box({-.27f, -.20f, .49f}, {.27f, .15f, .497f}, M_PAINT, 16); std::vector<vec3> e, g; for (int k = 0; k <= 8; k++) { float u = PI * k / 8; vec2 q{.15f + .06f * (1 - std::cos(u)), .49f + .065f * std::sin(u)}; e.push_back({-.29f, q.x, q.y}); g.push_back({.29f, q.x, q.y}); } b.tint = {17, 18, 21}; for (int k = 0; k < 8; k++) b.quad(e[k], g[k], g[k + 1], e[k + 1], M_PAINT); b.poly(g, M_PAINT); std::reverse(e.begin(), e.end()); b.poly(e, M_PAINT); b.tint = {}; b.frame({0, 0, 0}); }""")
W()
