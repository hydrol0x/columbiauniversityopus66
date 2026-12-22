p='tools/campus_layout.py'; s=open(p).read()
a='SEAL = R(31.4, 150.3, 40, 156.2).intersection(Point(35.2, 153).buffer(4.4, 32).union(R(31, 150.3, 35.2, 156.2)))'; assert a in s
s=s.replace(a,'SEAL = R(34.6, 150.3, 40, 156.2).intersection(Point(35.2, 153).buffer(4.4, 32))'); open(p,'w').write(s)
p='src/area_uppercampus.cpp'; s=open(p).read(); s=s.replace('if (hash01(uint32_t(k * 31 + q * 100)) < .9f) ','if (q > 48.5f || k % 4) '); open(p,'w').write(s)
p='src/area_northplaza.cpp'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)>=1,(a[:90],s.count(a)); s=s.replace(a,b,n)
def between(a,b,new):
    global s
    i=s.index(a); j=s.index(b,i); s=s[:i]+new+s[j:]
# ---- rim with an overhanging coping, joints in the coping only
between('void rim(World& w,','// joints between the kerb stones','''void rim(World& w, const std::vector<Rim>& p, bool closed, float zb, float zi, Mat body, Tint side, Mat top, Tint tt, float bevel = .015f, float cap = 0, float over = 0) {
    const size_t n = p.size(), s = closed ? n : n - 1; const float r = bevel; auto V = [](vec2 p, float z) { return vec3{p.x, p.y, z}; };
    auto nor = [&](size_t k) { vec2 d = p[(k + 1) % n].o - p[k].o; d = normalize(d); return vec2{d.y, -d.x}; };
    auto out = [&](size_t k) { if (over <= 0) return p[k].o; vec2 a = closed || k ? nor((k + n - 1) % n) : nor(k), b = closed || k + 1 < n ? nor(k) : a, m = normalize(a + b); return p[k].o + m * (over / std::max(.4f, dot(m, a))); };
    for (size_t k = 0; k < s; k++) {
        const Rim &a = p[k], &b = p[(k + 1) % n]; if (length(b.o - a.o) < 1e-3f) continue; const vec2 q = nor(k), A = out(k), B = out((k + 1) % n);
        quadW(w, V(a.o, zb), V(b.o, zb), V(b.o, b.z - r - cap), V(a.o, a.z - r - cap), body, side);
        if (over > 0) quadW(w, V(A, a.z - r - cap), V(a.o, a.z - r - cap), V(b.o, b.z - r - cap), V(B, b.z - r - cap), top, tt);
        if (cap > 0) quadW(w, V(A, a.z - r - cap), V(B, b.z - r - cap), V(B, b.z - r), V(A, a.z - r), top, tt);
        quadW(w, V(A, a.z - r), V(B, b.z - r), V(B - q * r, b.z), V(A - q * r, a.z), top, tt);
        quadW(w, V(A - q * r, a.z), V(B - q * r, b.z), V(b.i, b.z), V(a.i, a.z), top, tt); quadW(w, V(b.i, zi), V(a.i, zi), V(a.i, a.z), V(b.i, b.z), top, tt);
    }
    if (!closed) for (int k = 0; k < 2; k++) { const Rim& a = k ? p[n - 1] : p[0]; vec2 l = k ? a.o : a.i, r2 = k ? a.i : a.o, e = normalize(r2 - l), f{e.y, -e.x}; const float zc = a.z - r - cap; quadW(w, V(l, zb), V(r2, zb), V(r2, zc), V(l, zc), body, side); const vec2 L = k ? out(n - 1) : l, S = k ? r2 : out(0); f = f * .004f; if (cap > 0) quadW(w, V(L + f, zc), V(S + f, zc), V(S + f, a.z), V(L + f, a.z), top, tt); }
}
''')
R('void rimJoints(World& w, const std::vector<Rim>& p, float zb, float pitch) {','void rimJoints(World& w, const std::vector<Rim>& p, float zb, float pitch, float over = 0, size_t skip = 99) {')
R('for (size_t k = 0; k < p.size(); k++) { const Rim &a = p[k], &b = p[(k + 1) % p.size()]; vec2 d = b.o - a.o;','for (size_t k = 0; k < p.size(); k++) { if (k == skip) continue; const Rim &a = p[k], &b = p[(k + 1) % p.size()]; vec2 d = b.o - a.o;')
R('vec2 o = a.o + d * u, in = a.i','vec2 o = a.o + d * u + q * over, in = a.i')
# beds: dark brick under a stone coping
R('rim(w, p, true, 46.7f, 47.2f, M_GRANITE, KSIDE, M_GRANITE, KTOP); rimJoints(w, p, 46.8f, 1.85f);','rim(w, p, true, 46.7f, 47.2f, M_BRICK_RED, DARKB, M_GRANITE, KTOP, .012f, .055f, .025f); rimJoints(w, p, z - .066f, 1.22f, .025f);')
R('KSIDE{140, 116, 120}','DARKB{116, 84, 92}')
R('rim(w, p, false, 46.7f, 47.2f, M_GRANITE, {116, 92, 90}, M_GRANITE, KTOP); rim(w, q, false, 46.7f, 47.2f, M_GRANITE, {116, 92, 90}, M_GRANITE, KTOP); rimJoints(w, {q[1], q[2]}, 46.8f, 1.7f); }','for (auto* e : {&p, &q}) { rim(w, *e, false, 46.7f, 47.2f, M_BRICK_RED, DARKB, M_GRANITE, KTOP, .012f, .055f, .025f); rimJoints(w, *e, z - .066f, 1.22f, .025f, e->size() - 1); } }')
R('rim(w, p, true, 46.6f, 47.2f, B, BT, C, CAP, .012f, .07f); }','rim(w, p, true, 46.6f, 47.2f, B, BT, C, CAP, .012f, .08f, .03f); rimJoints(w, p, z - .09f, 1.5f, .03f); }')
R('rim(w, p, false, 46.6f, 47.0f, B, BT, C, CAP, .012f, .10f); const std::vector<Rim> e','rim(w, p, false, 46.6f, 47.0f, B, BT, C, CAP, .012f, .19f, .04f); rimJoints(w, p, z - .20f, 1.55f, .04f, p.size() - 1); const std::vector<Rim> e')
R('rim(w, e, false, 46.6f, 47.0f, B, BT, C, CAP, .012f, .10f); }','rim(w, e, false, 46.6f, 47.0f, B, BT, C, CAP, .012f, .19f, .04f); rimJoints(w, e, z - .20f, 1.55f, .04f, 1); boxW(w, {-33.95f, 133.95f, 47.30f}, {-33.2f, 134.65f, 47.40f}, C, CAP); }')
# Schapiro's bed: its wall runs behind the lamp pier (518, 536)
R('{{{-26.95f, 172.1f}, {-26.35f, 172.1f}, z}, {{-26.95f, 160.7f}, {-26.35f, 161.35f}, z}, {{-20.3f, 160.7f}, {-20.3f, 161.35f}, z}}; rim(w, p, false, 46.6f, 47.3f, M_BRICK_RED, BT, M_CONCRETE, CAP, .012f, .09f); }','{{{-26.05f, 173.6f}, {-25.45f, 173.6f}, z}, {{-26.05f, 160.7f}, {-25.45f, 161.35f}, z}, {{-20.3f, 160.7f}, {-20.3f, 161.35f}, z}}; rim(w, p, false, 46.6f, 47.3f, M_BRICK_RED, BT, M_CONCRETE, CAP, .012f, .10f, .03f); rimJoints(w, p, z - .11f, 1.5f, .03f, 2); }')
R('boxW(w, {-26.15f, 156.72f, 46.6f}, {-16.6f, 157.28f, 47.22f}, M_CONCRETE, CAP); boxW(w, {-26.15f, 159.92f, 46.6f}, {-17.6f, 160.75f, 47.23f}, M_CONCRETE, CAP);','''boxW(w, {-26.15f, 159.60f, 46.6f}, {-16.4f, 160.75f, 47.212f}, M_JURA, {226, 232, 232}); for (float x = -24.0f; x < -17; x += 2.2f) quadW(w, {x - .006f, 159.6f, 47.214f}, {x + .006f, 159.6f, 47.214f}, {x + .006f, 160.72f, 47.214f}, {x - .006f, 160.72f, 47.214f}, M_CONCRETE, {96, 94, 92});
    for (int e = 0; e < 2; e++) for (float x = e ? 19.4f : -25.2f; x < (e ? 31.f : -16.2f); x += 2.2f) { const float ya = 157.37f, yb = e ? 159.45f : 159.58f, z = w.groundZ(x, 158.5f) + .004f; quadW(w, {x - .006f, ya, z}, {x + .006f, ya, z}, {x + .006f, yb, z}, {x - .006f, yb, z}, M_CONCRETE, {108, 104, 100}); }      // joints across both ramps''')
# ---- sculpture: smaller, light turquoise, two round-bottomed leaves (516, 518, 520)
between('// two square plates of green bronze','void place(World& w,','''// two leaves of turquoise bronze, straight above and round below, standing against each other on a round drum of pinkish granite (516, 518, 520)
void sculpture(World& w) {
    auto& m = w.st; const vec2 c{-33.35f, 153.4f}; const float z = w.groundZ(c.x, c.y); m.frame({c.x, c.y, z}, 0); m.tint = {212, 196, 190}; m.lathe({{.53f, -.05f}, {.53f, .275f}, {.515f, .29f}, {0, .29f}}, 40, {0, 0, 0}, M_GRANITE, 0, 2 * PI, false); m.tint = {150, 172, 160}; m.lathe({{.275f, .29f}, {.275f, .43f}, {.262f, .445f}, {0, .445f}}, 32, {0, 0, 0}, M_VERDIGRIS, 0, 2 * PI, false); const Tint LT{176, 250, 240}, DK{70, 104, 100};
    auto leaf = [&](vec3 o, vec3 u, vec3 v, float t) { u = normalize(u); v = v - u * dot(u, v); const vec3 vn = normalize(v), n = cross(u, vn) * t; const float W = .235f, H = length(v); std::vector<vec3> q; auto P = [&](float a, float b) { return o + u * a + vn * b; }; q.push_back(P(W, H)); q.push_back(P(-W, H)); for (int k = 0; k <= 12; k++) { const float a = PI + PI * k / 12; q.push_back(P(W * std::cos(a), W * 1.05f + W * 1.05f * std::sin(a))); } std::vector<vec3> f, b; for (auto& e : q) f.push_back(e + n); for (size_t k = q.size(); k--;) b.push_back(q[k] - n); m.tint = LT; m.poly(f, M_VERDIGRIS); m.poly(b, M_VERDIGRIS); m.tint = mul(LT, 1.0f); for (size_t k = 0; k < q.size(); k++) { const vec3 a = q[k], e = q[(k + 1) % q.size()]; m.quad(a - n, e - n, e + n, a + n, M_VERDIGRIS); } };
    leaf({.02f, -.03f, .50f}, {.42f, .90f, 0}, {.42f, -.10f, .46f}, .016f); leaf({-.02f, .03f, .52f}, {.88f, -.42f, .1f}, {-.36f, .06f, .44f}, .016f); m.tint = DK; m.tube({{.02f, .0f, .44f}, {.05f, -.01f, .56f}}, .05f, 8, M_VERDIGRIS); m.tube({{-.10f, .02f, .44f}, {-.01f, .0f, .60f}}, .035f, 8, M_VERDIGRIS); m.tint = {}; m.frame({0, 0, 0});
}
''')
# lift house: running bond
R('{x1 + .003f, y0, z + .010f}, M_SASH, {188, 188, 188}); }\n','''{x1 + .003f, y0, z + .010f}, M_SASH, {188, 188, 188}); }
    for (int c = 0; c < 9; c++) { const float z = 47.04f + c * .31f, zt = std::min(z + .31f, 49.9f); for (float u = c % 2 ? .31f : .62f; u < 4.5f; u += .62f) { if (u < x1 - x0 - .1f) quadW(w, {x0 + u, y0 - .003f, z}, {x0 + u + .009f, y0 - .003f, z}, {x0 + u + .009f, y0 - .003f, zt}, {x0 + u, y0 - .003f, zt}, M_SASH, {188, 188, 188}); quadW(w, {x1 + .003f, y0 + u, z}, {x1 + .003f, y0 + u + .009f, z}, {x1 + .003f, y0 + u + .009f, zt}, {x1 + .003f, y0 + u, zt}, M_SASH, {188, 188, 188}); } }
''')
# ---- the ramp's walls: ribs of the boards, ragged arrises
R('const float e = std::min(L, x + g.range(.03f, .11f)); run','const float e = std::min(L, x + g.range(.030f, .052f)); run')
R('z.c[2] = c[k].b; } x = e;','z.c[2] = c[k].b; } const vec2 s0 = q - d * .007f + o, s1 = q + o; m.tint = mul(lo, .74f); m.quad({s0.x, s0.y, la}, {s1.x, s1.y, lb}, {s1.x, s1.y, hb - .02f}, {s0.x, s0.y, ha - .02f}, M_PAINT); m.tint = {}; x = e;')
R('quadW(w, {x0 + r, a.x, a.y}, {x1 - r, a.x, a.y}, {x1 - r, b.x, b.y}, {x0 + r, b.x, b.y}, C, {255, 255, 250}); quadW(w, {x1, a.x, a.y - r}, {x1, b.x, b.y - r}, {x1 - r, b.x, b.y}, {x1 - r, a.x, a.y}, C, PALE); quadW(w, {x0, b.x, b.y - r}, {x0, a.x, a.y - r}, {x0 + r, a.x, a.y}, {x0 + r, b.x, b.y}, C, PALE);','''{ const int n = std::max(1, int((b.x - a.x) / .13f)); Rng g(seed * 7 + k); float e0 = r, f0 = r; for (int i = 0; i < n; i++) { const float e1 = g.range(.006f, .034f), f1 = g.range(.006f, .034f), ya = mixf(a.x, b.x, float(i) / n), yb = mixf(a.x, b.x, float(i + 1) / n), za = mixf(a.y, b.y, float(i) / n), zb = mixf(a.y, b.y, float(i + 1) / n); const Tint T = mul({255, 255, 250}, g.range(.90f, 1.0f)); quadW(w, {x0 + f0, ya, za}, {x1 - e0, ya, za}, {x1 - e1, yb, zb}, {x0 + f1, yb, zb}, C, T); quadW(w, {x1, ya, za - r}, {x1, yb, zb - r}, {x1 - e1, yb, zb}, {x1 - e0, ya, za}, C, PALE); quadW(w, {x0, yb, zb - r}, {x0, ya, za - r}, {x0 + f0, ya, za}, {x0 + f1, yb, zb}, C, PALE); e0 = e1; f0 = f1; } }''')
R('line({-46.2f, 99.2f}, {-46.2f, 125.2f}, .008f); for (float y : {99.2f, 105.6f, 112.0f, 118.4f})','for (float x : {-48.49f, -43.90f}) for (float y = 99.0f; y < 125; y += 2) quadW(w, {x - .012f, y, rampZ(y) + .005f}, {x + .012f, y, rampZ(y) + .005f}, {x + .012f, y + 2, rampZ(y + 2) + .005f}, {x - .012f, y + 2, rampZ(y + 2) + .005f}, C, {240, 236, 226}); line({-46.2f, 99.2f}, {-46.2f, 125.2f}, .008f); for (float y : {99.2f, 104.7f, 110.2f, 115.7f, 121.2f})')
R("      for (float x = -53.0f; x < -43.7f; x += 1.18f)","      quadW(w, {-53.0f, 127.135f, rampZ(125.3f) + .005f}, {-43.6f, 127.135f, rampZ(125.3f) + .005f}, {-43.6f, 127.162f, rampZ(125.3f) + .005f}, {-53.0f, 127.162f, rampZ(125.3f) + .005f}, C, {246, 244, 236});\n      for (float x = -53.0f; x < -43.7f; x += 1.18f)")
open(p,'w').write(s)
