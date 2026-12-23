P='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a56a5d1cf919fb7a4/'
f=P+'src/b_butler.cpp'; s=open(f).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('q.m.tint = T; q.m.box({c - .35f, -.30f, 56.60f}, {c + .35f, .06f, 56.80f}, L, 8); q.m.box({c - .30f, -.24f, 56.42f}, {c + .30f, .06f, 56.60f}, L, 8); q.m.box({c - .24f, -.17f, 56.02f}, {c + .24f, .06f, 56.42f}, L, 8);',
'''q.m.tint = T; {      // the keystone is a bracket: a big roll under the band, a hollow, a small roll at its foot on the soffit of the arch (1742, 1744 s)
        const std::vector<vec2> k{{.04f, 56.80f}, {.30f, 56.80f}, {.38f, 56.77f}, {.43f, 56.70f}, {.445f, 56.61f}, {.42f, 56.51f}, {.35f, 56.44f}, {.26f, 56.38f}, {.19f, 56.28f}, {.15f, 56.14f}, {.14f, 55.98f}, {.15f, 55.84f}, {.19f, 55.76f}, {.215f, 55.69f}, {.19f, 55.61f}, {.13f, 55.56f}, {.04f, 55.55f}}; auto hw = [](float z) { return mixf(.235f, .325f, clampf((z - 55.55f) / 1.25f, 0, 1)); };
        for (size_t i = 0; i + 1 < k.size(); i++) { const vec2 a = k[i], b = k[i + 1]; const float ha = hw(a.y), hb = hw(b.y); q.m.quad({c - hb, -b.x, b.y}, {c + hb, -b.x, b.y}, {c + ha, -a.x, a.y}, {c - ha, -a.x, a.y}, L); if (a.y - b.y > .001f) { q.m.quad({c + hb, -b.x, b.y}, {c + hb, .06f, b.y}, {c + ha, .06f, a.y}, {c + ha, -a.x, a.y}, L); q.m.quad({c - hb, .06f, b.y}, {c - hb, -b.x, b.y}, {c - ha, -a.x, a.y}, {c - ha, .06f, a.y}, L); } }
        q.m.cyl({c - .345f, -.29f, 56.62f}, {c + .345f, -.29f, 56.62f}, .105f, .105f, 14, L); q.m.cyl({c - .355f, -.29f, 56.62f}, {c + .355f, -.29f, 56.62f}, .04f, .04f, 10, L); q.m.cyl({c - .258f, -.13f, 55.69f}, {c + .258f, -.13f, 55.69f}, .055f, .055f, 12, L); q.m.tint = {214, 204, 190}; for (int s = -1; s <= 1; s += 2) q.m.box({c + s * .15f - .035f, -.165f, 55.84f}, {c + s * .15f + .035f, 0, 56.30f}, L, 8); q.m.tint = T; }''')
r('-219.2f, zr, zr, {116, 110, 101}, 2.9f)','-219.2f, zr, zr, {168, 163, 156}, 2.9f)')
open(f,'w').write(s)
