P='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a56a5d1cf919fb7a4/'
f=P+'src/b_butler.cpp'; s=open(f).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('(seal ? .58f : .46f)','(seal ? .28f : .46f)')
r('if (seal || wr) { const float q','if (P.name == "butler_swag" || P.name == "butler_swagend" || P.name == "butler_door") v.ex[2] = uint8_t(255 - (255 - v.ex[2]) * .55f); if (seal || wr) { const float q')
r('    leafKit(w); bossKit(w); const Face f{{X1, YF, ZG}, PI, X1 - X0};','    if (const int c = w.proto("butler_door"); c >= 0) for (auto& l : w.protos[size_t(c)].lod) for (auto& v : l.v) if (v.mat == M_BRONZE) { v.c[0] = 206; v.c[1] = 170; v.c[2] = 150; }      // brown bronze, not black\n    leafKit(w); bossKit(w); const Face f{{X1, YF, ZG}, PI, X1 - X0};')
r('fp(g, X(k), -.008f, 50.525f), PI); else','fp(g, X(k), -.008f, 50.525f), PI, {136, 127, 118}); else')
r('return vec3{1 - .36f * q, 1 - .39f * q, 1 - .38f * q}; }); } }','return vec3{1 - .23f * q, 1 - .25f * q, 1 - .26f * q}; }); } }')
r('PI, 1.27f, .635f, {88, 72, 74}, 1, .31f)','PI, 1.27f, .635f, {58, 45, 44}, 1, .31f)')
# plinth only along the terrace
r('ringAt(w, s ? std::vector<vec2>{{XC - 1.92f, YF}, {X0, YF}, {X0, YW}, {XW, YW}, {XW, YW - .4f}} : std::vector<vec2>{{XE, YW - .4f}, {XE, YW}, {X1, YW}, {X1, YF}, {XC + 1.92f, YF}}, false, {{.048f, -.08f}','const float p0 = std::max(x0, X1 - 22.96f), p1 = std::min(x1, X1 + 23.76f); ringAt(w, {{X1 - p0, YF}, {X1 - p1, YF}}, false, {{.048f, -.08f}')
r('grime(w, f, x0, x1, ZT - .02f, ZT + .192f, -.0495f, int((x1 - x0) / .06f)','grime(w, f, p0, p1, ZT - .02f, ZT + .192f, -.0495f, int((x1 - x0) / .06f)')
r('const bool side = std::fabs(n.x) > .9f && (p.x > XE - .004f && p.x < XE + .004f || p.x < XW + .004f && p.x > XW - .004f) && p.z < ZL + .11f;','const bool side = (std::fabs(n.x) > .9f && (p.x > XE - .004f && p.x < XE + .004f || p.x < XW + .004f && p.x > XW - .004f) || n.y > .9f && (p.y > YF - .003f && p.y < YF + .003f || p.y > YW - .003f && p.y < YW + .003f)) && p.z < ZL + .11f;')
r('Only the ground storey of the sides shows its courses','Only the ground storey shows its courses')
open(f,'w').write(s)
