F='/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa5636a3fb3c10fcb/src/masonry.h'; s=open(F).read()
def R(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(c,a[:120]); s=s.replace(a,b)
R("vee = .019f, vd = .011f, arris = 0, dirt = .30f; };","vee = .023f, vd = .011f, arris = 0, dirt = .18f; };")
R("f = .70f, ym","f = .84f, ym")
R("at(4, 50, .84f, .10f, 200); at(3, 50, .84f, .10f, 200); at(2, 14, .97f, .02f, 245); at(1, 14, .97f, .02f, 245);","at(4, 42, .96f, .05f, 235); at(3, 42, .96f, .05f, 235); at(2, 10, 1, 0, 255); at(1, 10, 1, 0, 255);")
R("at(4, 78, q.dirt, .14f, 90); at(3, 78, q.dirt, .14f, 90); at(2, 50, .84f, .10f, 200); at(1, 50, .84f, .10f, 200);","at(4, 70, q.dirt, .10f, 90); at(3, 70, q.dirt, .10f, 90); at(2, 42, .92f, .05f, 235); at(1, 42, .92f, .05f, 235);")
# the slope runs out to the joint line itself; the ends are hollow like the slope and shade with it
i=s.index("        if (g[k].sa) { b.tri({a, y, z0}, {a1, yb, z0}"); j=s.index("        x = xe; }\n",i)
s=s[:i]+'''        auto end = [&](float p, float p1, bool joint, bool left) {      // where the slope runs out: at a joint in the bottom of the V groove, else in the face
            const float o = left ? p - v0 : p + v1, vz = z0 + t * (joint ? std::fabs(p - o) / std::fabs(p1 - o) : 0); const vec3 T{joint ? o : p, joint ? y + q.vd : y, z0}, B{p1, yb, z0}, A{p1, y, z0 + t}, Q{p, y, vz}; if (left) { if (joint) b.quad(T, B, A, Q, m); else b.tri(T, B, A, m); } else if (joint) b.quad(B, T, Q, A, m); else b.tri(B, T, A, m);
            const int c0 = joint ? 4 : 3; auto up = [&](int k, float deg, float side, float tone, int ao) { at(size_t(k), -1, tone, .05f, ao); const float d = deg * PI / 180; b.v[b.v.size() - size_t(k)].n = packN(b.xn(normalize({left ? side : -side, -std::cos(d), -std::sin(d)}))); }; up(left ? c0 : c0 - 1, 40, .5f, .85f, 210); up(left ? c0 - 1 : c0, 62, .3f, q.dirt * 1.6f, 120); up(left ? c0 - 2 : 1, 12, .1f, 1, 250); if (joint) up(left ? 1 : 2, 12, .1f, 1, 250); };
        if (g[k].sa) end(a, a1, !k && !e0, true); if (g[k].sb) end(c, c1, k + 1 == n && !e1, false);
'''+s[j:]
R("if (x < a - .001f) b.quad({x, y, z0}, {a, y, z0}, {a1, y, z0 + t}, {ua, y, zt}, m); else if (a1 > x + .001f) b.tri({x, y, z0}, {a1, y, z0 + t}, {ua, y, zt}, m);","const float qa = !k && !e0 && g[k].sa ? z0 + t * v0 / (v0 + w) : z0, qc = k + 1 == n && !e1 && g[k].sb ? z0 + t * v1 / (v1 + w) : z0; if (x < a - .001f) b.quad({x, y, z0}, {a, y, z0}, {a1, y, z0 + t}, {ua, y, zt}, m); else if (a1 > x + .001f) b.tri({x, y, qa}, {a1, y, z0 + t}, {ua, y, zt}, m);")
R("else if (c1 < xe - .001f) b.tri({c1, y, z0 + t}, {c, y, z0}, {ue, y, zt}, m);","else if (c1 < xe - .001f) b.tri({c1, y, z0 + t}, {c, y, qc}, {ue, y, zt}, m);")
R("if (!e0) { b.quad({l.x, y + q.vd, z0}, {l.x + v0, y, z0}, {l.y + v0, y, z1}, {l.y, y + q.vd, z1}, m); at(4, -1, .70f, .05f, 170); at(1, -1, .70f, .05f, 170); }","const float vz = n ? t * q.vee / (q.vee + std::min(q.stop, (r.x - l.x) * .45f)) : 0; if (!e0) { b.quad({l.x, y + q.vd, z0}, {l.x + v0, y, z0 + vz}, {l.y + v0, y, z1}, {l.y, y + q.vd, z1}, m); at(4, -1, .86f, .02f, 215); at(1, -1, .86f, .02f, 215); }")
R("b.quad({r.x - v1, y, z0}, {r.x, y + q.vd, z0}, {r.y, y + q.vd, z1}, {r.y - v1, y, z1}, m); at(3, -1, .70f, .05f, 170); at(2, -1, .70f, .05f, 170); }","b.quad({r.x - v1, y, z0 + vz}, {r.x, y + q.vd, z0}, {r.y, y + q.vd, z1}, {r.y - v1, y, z1}, m); at(3, -1, .86f, .02f, 215); at(2, -1, .86f, .02f, 215); }")
R("float slope = 0, stop = .06f, vee = .019f,","float slope = 0, stop = .06f, vee = .023f,")
R("r.vee, r.vee * .58f, r.arris}","r.vee, r.vee * .48f, r.arris}")
open(F,'w').write(s)
F='/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa5636a3fb3c10fcb/src/b_pulitzer.cpp'; s=open(F).read()
R("ROUND{.052f, .045f, .065f, .019f, .011f}, ROUNDQ{.046f, .040f, .055f, .016f, .010f};","ROUND{.056f, .046f, .062f, .023f, .011f}, ROUNDQ{.048f, .040f, .055f, .020f, .010f};")
open(F,'w').write(s); print('ok')
