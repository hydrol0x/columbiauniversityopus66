R0='/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa5636a3fb3c10fcb/src/'
F=R0+'masonry.h'; s=open(F).read()
def R(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(c,a[:140]); s=s.replace(a,b)
R("struct Rustic { float ch","""// The same stone with any outline (voussoirs, blocks that bend into an arch, stones of a flat arch). P: corners counter-clockwise as seen from the front, e: one letter for each edge P[i]..P[i+1]:
// 's' bed joint with the slope, 'v' V groove, 't' crisp upper edge with the dark shelf behind it, 'n' edge of an opening (the joints run out before it), 'c' cut flat (it meets another plane).
// Returns the corners of the face, which the caller fills (it need not be convex); neighbours must share their corners, nothing is needed behind
inline std::vector<vec2> cushion(MeshBuilder& b, const std::vector<vec2>& P, const std::string& e, float y, const Dressed& q, Mat m) {
    const size_t n = P.size(); const Tint t0 = b.tint; auto wd = [&](char c) { return c == 's' ? q.slope : c == 'v' ? q.vee : 0.f; }; auto dir = [&](size_t i) { return normalize(P[(i + 1) % n] - P[i]); };
    auto dp = [&](size_t i) { const char a = e[(i + n - 1) % n], c = e[i]; if (a == 'n' || c == 'n') return 0.f; if (a == 'v' || c == 'v') return q.vd; if (a == 's' || c == 's') return q.d; return 0.f; };
    std::vector<vec2> Q(n); for (size_t i = 0; i < n; i++) { const size_t h = (i + n - 1) % n; const vec2 u = dir(h), v = dir(i), nu{-u.y, u.x}, nv{-v.y, v.x}; const float a = wd(e[h]), c = wd(e[i]), cr = u.x * v.y - u.y * v.x; if (std::fabs(cr) < .08f) { Q[i] = P[i] + nv * std::max(a, c); continue; } const vec2 w = nv * c - nu * a; Q[i] = P[i] + nu * a + u * ((w.x * v.y - w.y * v.x) / cr); }
    auto at = [&](size_t back, vec3 N, float k, float warm, int ao) { Vtx& v = b.v[b.v.size() - back]; v.n = packN(b.xn(normalize(N))); v.c[0] = uint8_t(t0.r * k); v.c[1] = uint8_t(t0.g * k * (1 - warm * .5f)); v.c[2] = uint8_t(t0.b * k * (1 - warm)); v.ex[2] = uint8_t(ao); };
    for (size_t i = 0; i < n; i++) { const size_t j = (i + 1) % n; const char c = e[i]; if (c == 'n' || c == 'c') continue; const vec2 u = dir(i), in{-u.y, u.x}; const float L = length(P[j] - P[i]), D0 = dp(i), D1 = dp(j);
        auto V = [&](vec2 p, float d) { return vec3{p.x, y + d, p.y}; }; auto dn = [&](float g) { return vec3{-in.x * std::sin(g), -std::cos(g), -in.y * std::sin(g)}; };      // normal tipped by g towards the joint
        if (c == 't') { b.quad(V(P[j], 0), V(P[i], 0), V(P[i], q.d), V(P[j], q.d), m); const vec3 up{0, 0, 1}; at(4, up, 1, 0, 230); at(3, up, 1, 0, 230); at(2, up, .45f, .1f, 130); at(1, up, .45f, .1f, 130); continue; }
        if (c == 'v') { b.quad(V(P[i], D0), V(P[j], D1), V(Q[j], 0), V(Q[i], 0), m); at(4, dn(.42f), .84f, .03f, 205); at(3, dn(.42f), .84f, .03f, 205); at(2, dn(.1f), 1, 0, 250); at(1, dn(.1f), 1, 0, 250); continue; }
        const bool ea = e[(i + n - 1) % n] != 'c', ec = e[j] != 'c'; const float w0 = ea ? std::min(q.stopL, L * .35f) : 0, w1 = ec ? std::min(q.stop, L * .45f) : 0, f = .70f; const vec2 A = P[i] + u * w0, C = P[j] - u * w1; auto S = [&](vec2 p, float k) { return p + in * (q.slope * k); };
        b.quad(V(S(A, 1 - f), q.d * f), V(S(C, 1 - f), q.d * f), V(S(C, 1), 0), V(S(A, 1), 0), m); at(4, dn(.73f), q.mid, .09f, 225); at(3, dn(.73f), q.mid, .09f, 225); at(2, dn(.0f), 1, 0, 255); at(1, dn(.0f), 1, 0, 255);
        b.quad(V(A, q.d), V(C, q.d), V(S(C, 1 - f), q.d * f), V(S(A, 1 - f), q.d * f), m); at(4, dn(1.22f), q.dirt, .10f, 90); at(3, dn(1.22f), q.dirt, .10f, 90); at(2, dn(.73f), q.mid, .09f, 225); at(1, dn(.73f), q.mid, .09f, 225);
        if (ea) { b.quad(V(P[i], D0), V(A, q.d), V(S(A, 1), 0), V(Q[i], 0), m); at(4, dn(.2f), .9f, .03f, 230); at(3, dn(.73f), q.mid * .6f, .09f, 190); at(2, dn(.1f), 1, 0, 250); at(1, dn(.1f), 1, 0, 250); }
        if (ec) { b.quad(V(C, q.d), V(P[j], D1), V(Q[j], 0), V(S(C, 1), 0), m); at(4, dn(.73f), q.mid * .6f, .09f, 190); at(3, dn(.2f), .9f, .03f, 230); at(2, dn(.1f), 1, 0, 250); at(1, dn(.1f), 1, 0, 250); } }
    return Q;
}
struct Rustic { float ch""")
if '#include <string>' not in s: s=s.replace('#pragma once','#pragma once\n#include <string>',1)
open(F,'w').write(s)

F=R0+'b_pulitzer.cpp'; s=open(F).read()
# --- wall behind the columns
R("const float G = .016f, DEP = .042f, y = D,","const float G = 0, DEP = .042f, y = D,")
R("const Tint back{136, 126, 112}; int seed = 0;","const mas::Dressed RP{.052f, DEP, .055f, .050f, .024f, .015f, 0, .84f, .08f}; int seed = 0;      // every bed joint is a rounded slope under the block, the joints between voussoirs are V grooves (1924, 1926 s)")
R("""    // block with its front at y0 and sides back to y1; poly counter-clockwise from the front
    auto block = [&](const std::vector<vec2>& p, float y0, float y1) { size_t n = p.size(); for (size_t k = 0; k < n; k++) { vec2 q = p[k], r = p[(k + 1) % n]; if (length(vec2{q.x - r.x, q.y - r.y}) > .004f) b.quad({q.x, y0, q.y}, {q.x, y1, q.y}, {r.x, y1, r.y}, {r.x, y0, r.y}, LIM); } };
    auto rect = [&](float x0, float x1, float z0, float z1, float y0, float y1) { if (x1 - x0 < .02f || z1 - z0 < .02f) return; tone(); b.quad({x0, y0, z0}, {x1, y0, z0}, {x1, y0, z1}, {x0, y0, z1}, LIM); block({{x0, z0}, {x1, z0}, {x1, z1}, {x0, z1}}, y0, y1); };
    auto ground = [&](float x0, float x1, float z0, float z1, float yy) { b.tint = back; b.quad({x0, yy, z0}, {x1, yy, z0}, {x1, yy, z1}, {x0, yy, z1}, LIM); };
""","""    auto course = [&](float x0, float x1, float z0, float z1) {      // one course of a pilaster: the profile goes round its three sides
        tone(); const Tint t = b.tint; const float s = std::min(RP.slope, (z1 - z0) * .4f), d = RP.d; const std::vector<vec2> p{{x0, y + .02f}, {x0, y - PY}, {x1, y - PY}, {x1, y + .02f}}; mas::Mould M; M.o = -d; M.p[0].o = -d; M.to(-d * .70f, s * .30f).to(0, s).to(0, z1 - z0); M.p[0].n1 = {.34f, -.94f}; M.p[1].n0 = M.p[1].n1 = {.74f, -.67f}; M.p[2].n0 = M.p[2].n1 = {1, 0};
        const size_t v = b.v.size(); mas::run(b, p, false, M, z0, LIM); for (size_t k = v; k < b.v.size(); k++) { Vtx& q = b.v[k]; const float u = q.p.z - z0, f = u < .001f ? RP.dirt : u < s * .5f ? RP.mid : 1; if (f < 1) { q.c[0] = uint8_t(t.r * f); q.c[1] = uint8_t(t.g * f * .96f); q.c[2] = uint8_t(t.b * f * .91f); q.ex[2] = f < .5f ? 90 : 225; } }
        b.tint = {uint8_t(t.r * .5f), uint8_t(t.g * .47f), uint8_t(t.b * .44f)}; b.quad({x0, y - PY, z1}, {x1, y - PY, z1}, {x1, y - PY + d, z1}, {x0, y - PY + d, z1}, LIM); b.quad({x0, y, z1}, {x0, y - PY, z1}, {x0 + d, y - PY, z1}, {x0 + d, y, z1}, LIM); b.quad({x1 - d, y, z1}, {x1 - d, y - PY, z1}, {x1, y - PY, z1}, {x1, y, z1}, LIM); };
""")
i=s.index("float x0 = k ? cx[k] - PH : a, x1 = k < 3 ? cx[k] + PH : c; ground("); j=s.index("for (size_t j = 0; j + 1 < z.size(); j++) rect(x0, x1",i); k=s.index("\n",j)
s=s[:i]+"const float x0 = k ? cx[k] - PH : a, x1 = k < 3 ? cx[k] + PH : c; for (size_t j = 0; j + 1 < z.size(); j++) course(x0, x1, z[j], z[j + 1]);"+s[k:]
# bent blocks
i=s.index("{ std::vector<vec2> f{B1}; for (auto& q : in) f.push_back(q);"); j=s.index("block(P(all), y, y + DEP);",i); 
s=s[:i]+"""{ std::string ty(all.size(), 'n'); const size_t ni = in.size(); if (!lo) ty[ni - 1] = 'v'; ty[lo ? ni - 1 : ni] = 's'; ty[all.size() - (hi ? 2 : 3) + 0] = 'c'; if (hi) ty.back() = 't'; else { ty[all.size() - 2] = 't'; ty.back() = last ? 'c' : 'v'; } const std::vector<vec2> Q = cut(all, ty);
              std::vector<vec2> f, g; size_t o0 = lo ? ni : ni + 1; for (size_t q = 0; q < o0; q++) f.push_back(Q[q]); const vec2 q0 = Q[o0 - 1], q1 = Q[o0], q2 = Q[o0 + 1], q3 = hi ? Q[0] : Q[o0 + 2]; if (!hi) f.insert(f.begin(), Q[o0 + 2]); if (f.size() > 2) fan(P(f), y); fan(P({q0, q1, q2, q3}), y); }"""+s[j+len("block(P(all), y, y + DEP);"):]
R("auto fan = [&](const std::vector<vec2>& p, float yy)","auto cut = [&](std::vector<vec2> p, std::string t) { const size_t n = p.size(); if (e < 0) { std::reverse(p.begin(), p.end()); std::string r = t; for (size_t q = 0; q < n; q++) r[q] = t[(2 * n - 2 - q) % n]; t = r; } std::vector<vec2> Q = mas::cushion(b, p, t, y, RP, LIM); if (e < 0) std::reverse(Q.begin(), Q.end()); return Q; }; auto fan = [&](const std::vector<vec2>& p, float yy)")
i=s.index("            // ground of the joints\n"); j=s.index("\n",s.index("b.tint = back; auto W3q",i)); s=s[:i]+s[j+1:]
i=s.index("auto span = [&](float u0, float u1, float z0, float z1) { rect("); j=s.index("\n",i)
s=s[:i]+"""auto quad4 = [&](vec2 p, vec2 q, vec2 r, vec2 t, const char* ty) { if (q.x - p.x < .02f && r.x - t.x < .02f) return; tone(); fan(P(cut({V(p.x, p.y), V(q.x, q.y), V(r.x, r.y), V(t.x, t.y)}, ty)), y); }; auto span = [&](float u0, float u1, float z0, float z1) { quad4({u0, z0}, {u1, z0}, {u1, z1}, {u0, z1}, u0 < .01f ? u1 < wo - .01f ? "sntc" : "sctc" : "sctn"); };"""+s[j:]
i=s.index("        ground(std::min(ax, X(i0))"); j=s.index("\n",i); s=s[:i]+s[j+1:]
R("span(0, wo, std::max(z0, zt + .01f), z1); }","span(0, wo, std::max(z0, zt), z1); }")
i=s.index("{ const float g = .007f, sp0 = i0,"); j=s.index("\n",i)
s=s[:i]+"""{ const float sp0 = i0, sp1 = std::min(.36f, wo - i1 - .02f); auto lo = [&](float k) { return mixf(i0, i1, k / 5); }; auto hi = [&](float k) { return mixf(i0 - sp0, i1 + sp1, k / 5); }; for (int k = 0; k < 5; k++) quad4({lo(float(k)), zh}, {lo(float(k + 1)), zh}, {hi(float(k + 1)), zt}, {hi(float(k)), zt}, "nvtv"); quad4({0, zh}, {i0, zh}, {.004f, zt}, {0, zt}, "svtc"); quad4({i1, zh}, {wo, zh}, {wo, zt}, {i1 + sp1, zt}, "sctv"); }"""+s[j:]
R("b.quad({X0 - .006f, y - .0015f, z0 + g0}, {X0 + .006f, y - .0015f, z0 + g0}, {X0 + .006f, y - .0015f, z1 - G}, {X0 - .006f, y - .0015f, z1 - G}, LIM);","b.quad({X0 - .009f, y - .0015f, z0 + RP.slope}, {X0 + .009f, y - .0015f, z0 + RP.slope}, {X0 + .009f, y - .0015f, z1}, {X0 - .009f, y - .0015f, z1}, LIM);")
open(F,'w').write(s); print('ok')
