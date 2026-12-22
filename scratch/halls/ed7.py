p='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a3176902dc485ee45/src/b_lerner.cpp'; s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
rep('SLAB{186, 181, 176}','SLAB{142, 140, 138}')
rep('const Tint BK{228, 208, 200}, PIER{236, 220, 214}, PALE{206, 200, 196}, CONC{176, 172, 166}, FRW{226, 228, 230};','Tint BK{236, 214, 200}, PIER{246, 226, 212}; const Tint PALE{140, 128, 122}, SILLC{168, 164, 160}, CONC{150, 146, 140}, FRW{226, 228, 230};')
rep('for (int side = 0; side < 2; side++) { const vec3 o = side ?','for (int side = 0; side < 2; side++) { if (side) { BK = {255, 234, 196}; PIER = {255, 240, 206}; } const vec3 o = side ?')
rep('for (float x : cx) { float q = side ? x - o.x : o.x - x; if (q > 1.4f && q < L - 1.4f) c.push_back(q); } std::sort(c.begin(), c.end());','if (side) for (int k = 0; k < 11; k++) c.push_back(L - 5.9f - 3.76f * k); else for (float x : cx) c.push_back(o.x - x); std::sort(c.begin(), c.end());')
rep('const float t = .12f, y = -.20f, zb = z0 - .2f;','const float t = .075f, y = -.18f, zb = z0 - .2f;')
rep('m.box({x - hw, -.05f, zc - hh - .07f}, {x + hw, .14f, zc - hh + .012f}, M_PAINT, 8 | 1 | 2); m.box({x - hw, -.02f','m.tint = SILLC; m.box({x - hw, -.05f, zc - hh - .07f}, {x + hw, .14f, zc - hh + .012f}, M_PAINT, 8 | 1 | 2); m.box({x - hw, -.02f')
rep('const float hw = 1.2f, hh = .71f, z0 = 78.6f','const float hw = 1.22f, hh = .73f, z0 = 78.6f')
rep('        // plain ends: the set-back corner','        BK = {240, 216, 200};\n        // plain ends: the set-back corner')
# glass and strips
s=s.replace('{150, 200, 194}','{168, 202, 192}')
rep('Tint{250, 184, 84}','Tint{252, 168, 70}')
rep('const Tint YW{244, 196, 112}','const Tint YW{246, 180, 96}')
rep('auto glow = [&](float u, float q)','const bool on = yw < .5f && m.org.x > -80; auto glow = [&](float u, float q)')
rep('Tint t = mix3(Tint{126, 148, 160}, Tint{236, 222, 186}, clampf(e * .95f, 0, 1));','Tint t = mix3(Tint{136, 150, 156}, Tint{226, 222, 210}, clampf(e * .95f, 0, 1) * (on ? 1 : .3f));')
rep('(.012f + .085f * e) * kl','(on ? .006f + .034f * e : .004f) * kl')
open(p,'w').write(s)
p='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a3176902dc485ee45/src/halls_roof.h'; s=open(p).read()
rep('WHITEROOF{222, 223, 226}, EDGE{178, 176, 182}','WHITEROOF{208, 209, 213}, EDGE{160, 158, 164}')
i=s.index('inline void duct('); j=s.index('inline void condenser('); s=s[:i]+s[i:j].replace('M_ALU','M_SASH')+s[j:]
open(p,'w').write(s)
