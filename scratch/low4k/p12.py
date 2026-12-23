import re
p='src/b_low.cpp'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:90],s.count(a)); s=s.replace(a,b)
R('CARVE{112, 109, 107}, SOF{104, 116, 140}','CARVE{138, 133, 128}, SOFT_{92, 88, 86}, SOF{112, 114, 124}'.replace('SOFT_','GROUND'))
R('m.tint = {168, 182, 212}; m.quad({-XP','m.tint = {172, 174, 186}; m.quad({-XP')
R('    if (p.y > YC + .7f && std::fabs(p.x) < XI + .05f && p.y < YB + 1 && p.z < 62.2f) return','    if (p.y > YC + .7f && std::fabs(p.x) < XI + .05f && p.y < YB + 1 && p.z < 62.2f && !(n.y < -.5f && p.y < YB - .6f)) return')
R('c.v[0].p.y < YB + 1 && c.v[0].p.z < 62.2f;','c.v[0].p.y < YB + 1 && c.v[0].p.z < 62.2f && !(n.y < -.5f && c.v[0].p.y < YB - .6f);')
# carved bands with their ground
i=s.index('void rowOf(World& w'); s=s[:i]+'''// a carved band: the leaves stand on a dark ground of their own that runs round the corners in mitres and is closed above, so nobody sees behind them
void band(World& w, const Path& p, float z, float out, bool egg, Tint t, float sc = 1, float minLen = .6f) {
    static const std::vector<Prof> LF{{0, 0}, {.035f, .004f}, {.05f, .03f}, {.05f, .055f}, {.03f, .068f}, {.045f, .09f}, {.055f, .13f}, {.085f, .18f}, {.12f, .205f}, {.125f, .22f}}, BD{{0, 0}, {.02f, 0}, {.05f, .03f}, {.085f, .09f}, {.105f, .16f}, {.13f, .22f}, {.175f, .265f}, {.185f, .29f}};
    const auto& src = egg ? BD : LF; const float in = out - (egg ? .030f : .024f) * sc; std::vector<Prof> g{{0, 0}}; for (auto& q : src) g.push_back({in + q.o * sc, q.z * sc}); const Prof e = g.back(); ring(w, p, g, z, L, GROUND); ring(w, p, {e, {0, e.z + .012f}}, z, L, inkOf(t, 1.6f)); rowFit(w, p, z, 1.f, out, egg ? "low_egg" : "low_leaf", t, sc, minLen);
}
'''+s[i:]
R('ring(w, D, {{.09f, .74f}, {.14f, .75f}, {.17f, .92f}, {.17f, .95f}}, 61.0f, L, CARVE);','ring(w, D, {{.09f, .74f}, {.14f, .75f}, {.17f, .92f}, {.17f, .95f}}, 61.0f, L, T);')
R('ring(w, D, {{.02f, 1.80f}, {.05f, 1.82f}, {.13f, 1.98f}, {.16f, 2.0f}}, 61.0f, L, CARVE);','ring(w, D, {{.02f, 1.80f}, {.05f, 1.82f}, {.13f, 1.98f}, {.16f, 2.0f}}, 61.0f, L, GROUND);')
R('rowFit(w, D, 61.74f, 1.f, .147f, "low_leaf", inkOf(CARVE, 1.35f)); rowFit(w, D, 62.72f, 1.f, .077f, "low_egg", CARVE, .92f);','band(w, D, 61.74f, .118f, false, inkOf(CARVE, 1.15f)); band(w, D, 62.72f, .055f, true, CARVE, .92f);')
R('ring(w, C, {{.10f, .30f}, {.20f, .46f}, {.26f, .55f}}, 66.40f, L, CARVE);','ring(w, C, {{.10f, .30f}, {.20f, .46f}, {.26f, .55f}}, 66.40f, L, GROUND);')
R('rowFit(w, C, 66.74f, 1.f, .132f, "low_egg", CARVE, 1.1f);','band(w, C, 66.74f, .138f, true, CARVE, 1.1f);')
R('ring(w, P, {{.06f, .64f}, {.11f, .65f}, {.14f, .84f}, {.14f, .87f}}, ZA, L, CARVE);','ring(w, P, {{.06f, .64f}, {.11f, .65f}, {.14f, .84f}, {.14f, .87f}}, ZA, L, T);')
R('{.14f, 1.98f}, {.20f, 2.06f}}, ZA, L, CARVE);','{.14f, 1.98f}, {.20f, 2.06f}}, ZA, L, GROUND);')
R('rowFit(w, P, ZA + .64f, 1.f, .127f, "low_leaf", CARVE, 1.12f); rowFit(w, P, ZA + 1.76f, 1.f, .042f, "low_egg", CARVE, 1.12f);','band(w, P, ZA + .64f, .090f, false, CARVE, 1.12f); band(w, P, ZA + 1.76f, .040f, true, CARVE, 1.12f);')
R('ring(w, A, {{.02f, .12f}, {.12f, .30f}}, 66.87f, L, CARVE);','ring(w, A, {{.02f, .12f}, {.12f, .30f}}, 66.87f, L, GROUND);')
R('rowFit(w, A, 67.0f, 1.f, .035f, "low_egg", CARVE, .64f, .5f);','band(w, A, 67.0f, .042f, true, CARVE, .64f, .5f);')
R('{.12f, 1.02f}}, zw, L, CARVE);','{.12f, 1.02f}}, zw, L, GROUND);')
R('rowFit(w, O, zw + .72f, 1.f, .082f, "low_egg", CARVE);','band(w, O, zw + .72f, .112f, true, CARVE);')
R('ZF + 8.29f}, 0, 0, 0, {150, 145, 140});','ZF + 8.29f}, 0, 0, 0, {198, 192, 184});')
R('const Tint col[4] = {porch || south ? Tint{126, 104, 88} : Tint{134, 136, 132}','const Tint col[4] = {porch ? Tint{136, 133, 126} : south ? Tint{126, 104, 88} : Tint{134, 136, 132}')
s=s.replace('inkOf(CARVE, 1.35f)','inkOf(CARVE, 1.1f)')
open(p,'w').write(s)
