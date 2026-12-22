P='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a56a5d1cf919fb7a4/'
f=P+'src/b_butler.cpp'; s=open(f).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r(' || n.y > .9f && (p.y > YF - .003f && p.y < YF + .003f || p.y > YW - .003f && p.y < YW + .003f))',')'); r('Only the ground storey shows its courses','Only the ground storey of the sides shows its courses')
r('if (v.mat == M_BRONZE) { v.c[0] = 206; v.c[1] = 170; v.c[2] = 150; }','if (v.mat == M_BRONZE && v.c[0] < v.c[2] + 45) { v.mat = M_PAINT; v.c[0] = 84; v.c[1] = 66; v.c[2] = 60; }')
r('|| P.name == "butler_door") v.ex[2] = uint8_t(255 - (255 - v.ex[2]) * .55f);','|| P.name == "butler_door" || seal) v.ex[2] = uint8_t(255 - (255 - v.ex[2]) * (seal ? .4f : .55f));')
r('PI, {136, 127, 118}); else','PI, {214, 204, 192}); else'); r('{58, 45, 44}, 1, .31f)','{84, 60, 52}, 1, .31f)')
r('    // belt under the windows, then the lower wall','''    // the wall between belt and ledge is built of large smooth blocks that differ a little in tone, five courses to a window (1744 s)
    { Fr q(w, f, TL); const float ch = (45.957f - 43.17f) / 5; for (int c = 0; c < 8; c++) { const float z0 = 43.17f + ch * c, z1 = std::min(z0 + ch, ZL - .01f); float a = .02f - 1.3f * hash1(c * 5.1f); for (int k = 0; a < LN - .02f; k++) { const float b = a + .95f + .55f * hash1(k * 1.37f + c * 9.1f), h = hash1(k * 2.71f + c * 3.3f), t = h > .72f ? .055f : .02f * h; q.m.tint = {uint8_t(TL.r * (1 - t)), uint8_t(TL.g * (1 - t * 1.25f)), uint8_t(TL.b * (1 - t * 1.2f))};
          float u = std::max(a, .02f); const float e = std::min(b, LN - .02f); auto put = [&](float p, float r) { if (r - p > .01f) { q.m.quad({p, -.0025f, z0 + .002f}, {r - .002f, -.0025f, z0 + .002f}, {r - .002f, -.0025f, z1}, {p, -.0025f, z1}, L); } }; if (c < 5) for (int i = -7; i <= 7 && u < e; i++) { const float w0 = std::abs(i) > 1 ? B(i) - .776f : i == 0 ? xd - 1.6f : 1e9f, w1 = std::abs(i) > 1 ? B(i) + .776f : xd + 1.6f; if (w0 > 1e8f || w1 < u) continue; if (w0 >= e) break; put(u, w0); u = w1; } if (u < e && !(c >= 5 && e > xd - 1.6f && u < xd + 1.6f && c < 6)) put(u, e); a = b; } } }
    // belt under the windows, then the lower wall''')
open(f,'w').write(s)
