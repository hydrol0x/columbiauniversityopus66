// ---- windows -------------------------------------------------------------------------
void sash(MeshBuilder& b, float x0, float x1, float z0, float z1, float y, int l, Tint t, float zm = -99, float fr = .055f) {   // one double-hung pair; y = outer face of the frame, zm the meeting rail
    if (zm < z0) zm = (z0 + z1) / 2; b.tint = {}; float g = y + .06f;
    if (l == 2) { b.quad({x0, g, z0}, {x1, g, z0}, {x1, g, z1}, {x0, g, z1}, M_GLASS); b.tint = t; b.quad({x0, y, zm - .04f}, {x1, y, zm - .04f}, {x1, y, zm + .04f}, {x0, y, zm + .04f}, M_SASH); for (float x : {x0, x1 - fr}) b.quad({x, y, z0}, {x + fr, y, z0}, {x + fr, y, z1}, {x, y, z1}, M_SASH); b.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z0 + fr}, {x0, y, z0 + fr}, M_SASH); b.tint = {}; return; }
    b.quad({x0, g, zm}, {x1, g, zm}, {x1, g, z1}, {x0, g, z1}, M_GLASS); b.quad({x0, g + .05f, z0}, {x1, g + .05f, z0}, {x1, g + .05f, zm}, {x0, g + .05f, zm}, M_GLASS); b.tint = t;
    b.box({x0, y, z0}, {x0 + fr, y + .12f, z1}, M_SASH, NOB | 16 | 32 | 1); b.box({x1 - fr, y, z0}, {x1, y + .12f, z1}, M_SASH, NOB | 16 | 32 | 2); b.box({x0, y, z0}, {x1, y + .12f, z0 + fr * 1.3f}, M_SASH, NOB | 16 | 1 | 2); b.box({x0, y, z1 - fr}, {x1, y + .12f, z1}, M_SASH, NOB | 32 | 1 | 2);
    float s = .045f, a = x0 + fr, c = x1 - fr; b.box({a, y + .03f, zm - .03f}, {c, y + .08f, zm + .03f}, M_SASH, NOB | 1 | 2);
    if (l == 0) for (int u = 0; u < 2; u++) { float yy = y + (u ? .03f : .08f), q0 = u ? zm : z0 + fr, q1 = u ? z1 - fr : zm; b.box({a, yy, q0}, {a + s, yy + .03f, q1}, M_SASH, NOB | 1 | 16 | 32); b.box({c - s, yy, q0}, {c, yy + .03f, q1}, M_SASH, NOB | 2 | 16 | 32); if (!u) b.box({a, yy, q0}, {c, yy + .03f, q0 + s * 1.5f}, M_SASH, NOB | 1 | 2 | 16); }
    b.tint = {};
}
struct Ring { float r, zs, y; };                                        // surface lofted between rings that run up one jamb, round the arch and down the other: radius, springing, depth; outer ring first
void archLoft(MeshBuilder& b, const std::vector<Ring>& R, float zb, int S, Mat m, float a0 = 0, float a1 = PI, bool jambs = true) {
    for (size_t q = 0; q + 1 < R.size(); q++) {
        Ring A = R[q], B = R[q + 1]; float dr = B.r - A.r, dy = B.y - A.y, len = std::sqrt(dr * dr + dy * dy); if (len < 1e-5f) continue; float nr = -dy / len, ny = dr / len; uint32_t base = uint32_t(b.v.size()); int n = 0;
        auto pt = [&](float ca, float sa, bool foot) { for (int e = 0; e < 2; e++) { const Ring& G = e ? B : A; b.vert({ca * G.r, G.y, foot ? zb : G.zs + sa * G.r}, {ca * nr, ny, sa * nr}, 0, 0, m); } n++; };
        if (jambs) pt(1, 0, true); for (int s = 0; s <= S; s++) { float a = a0 + (a1 - a0) * s / S; pt(std::cos(a), std::sin(a), false); } if (jambs) pt(-1, 0, true);
        for (int s = 0; s + 1 < n; s++) { uint32_t o = base + s * 2; for (auto t : {std::array<uint32_t, 3>{o, o + 1, o + 2}, std::array<uint32_t, 3>{o + 2, o + 1, o + 3}}) { vec3 p0 = b.v[t[0]].p, p1 = b.v[t[1]].p, p2 = b.v[t[2]].p, nn = unpackN(b.v[t[0]].n) + unpackN(b.v[t[1]].n) + unpackN(b.v[t[2]].n); if (dot(cross(p1 - p0, p2 - p0), nn) < 0) std::swap(t[1], t[2]); b.i.insert(b.i.end(), {t[0], t[1], t[2]}); } }
    }
}
const float ZW = 47.50f;                                                 // stone sills stand on the plinth cap; the glass starts .26 higher
std::vector<float> beds(float z0, float z1) { std::vector<float> r{z0}; for (int k = 0; k < 14; k++) { float z = 48.24f + CO * k; if (z > z0 + .2f && z < z1 - .06f) r.push_back(z); } r.push_back(z1); return r; }
void jamb(MeshBuilder& b, float xi, float xo, float z0, float z1, float zc, int s, int l) {      // blocks up one side of a window: a slot between two of them, a low point in a sunk margin on each. xi, xo: inner and outer edge; heights relative to zc
    const float yf = -.062f, g = .020f, p = s > 0 ? xi : -xo, q = s > 0 ? xo : -xi; const Tint T = b.tint; b.tint = mas::shade(T, .42f); b.quad({p, -.004f, z0}, {q, -.004f, z0}, {q, -.004f, z1}, {p, -.004f, z1}, LM); auto J = beds(z0 + zc, z1 + zc);
    for (size_t k = 0; k + 1 < J.size(); k++) { const float a = J[k] - zc + (k ? g : 0), c = J[k + 1] - zc - (k + 2 < J.size() ? g : 0); b.tint = mas::vary(T, uint32_t(k * 7 + s + 40), .03f); if (l > 1) { b.quad({p, yf, a}, {q, yf, a}, {q, yf, c}, {p, yf, c}, LM); continue; } stone(b, {{p, a}, {q, a}, {q, c}, {p, c}}, {0, 0, 0, 0}, 0, -yf, .010f, .010f); if (c - a > .3f) { b.tint = mas::shade(b.tint, 1.01f); point4(b, {p, a}, {q, a}, {q, c}, {p, c}, yf, .058f, l ? .012f : .014f, .062f); } }
    b.tint = T;
}
// Great round-arched window: smooth splayed frame, pointed blocks round it, transom at the springing, fanlight, two pairs of sashes. Heights relative to zc. modern: the metal glazing of the east end
void archWindow(World& w, const char* name, float Ro, float r, float crown, bool modern = false, float rev = .48f) {
    Part P; const float zc = 50.5f, z0 = ZW - zc, zs = crown - r - zc, zi = z0 + .26f, y1 = rev, yf = -.062f;
    for (int l = 0; l < 3; l++) {
        MeshBuilder& b = P.k[l]; int S = l == 0 ? 24 : l == 1 ? 14 : 8; b.tint = ST; const float yg = y1 - .10f;
        archLoft(b, {{r + .012f, zs, yf}, {r + .001f, zs, yf + .012f}, {r - .055f, zs, y1}}, z0, S, LM);      // the reveal, splayed a little
        for (int s = -1; s <= 1; s += 2) jamb(b, r + .012f, Ro, z0, zs, zc, s, l);
        { const int N = 11; archLoft(b, {{Ro, zs, .01f}, {Ro, zs, yf + .01f}, {Ro - .01f, zs, yf}, {r + .012f, zs, yf}}, zs, S, LM, 0, PI, false);
          if (l < 2) for (int k = 0; k < N; k++) { const float g = .010f, a = PI * k / N, c = PI * (k + 1) / N; auto Q = [&](float rr, float t) { return vec2{rr * std::cos(t), zs + rr * std::sin(t)}; }; b.tint = mas::vary(ST, uint32_t(k + 5), .04f); if (k != N / 2) { point4(b, Q(r + .012f, c), Q(r + .012f, a), Q(Ro, a), Q(Ro, c), yf, .058f, .014f, .062f); }
              if (k) { b.tint = mas::shade(ST, .5f); vec2 u{-std::sin(a) * g * .8f, std::cos(a) * g * .8f}, p = Q(r + .014f, a), q = Q(Ro - .008f, a); b.quad({p.x - u.x, yf - .002f, p.y - u.y}, {q.x - u.x, yf - .002f, q.y - u.y}, {q.x + u.x, yf - .002f, q.y + u.y}, {p.x + u.x, yf - .002f, p.y + u.y}, LM); b.quad({p.x + u.x, yf - .002f, p.y + u.y}, {q.x + u.x, yf - .002f, q.y + u.y}, {q.x - u.x, yf - .002f, q.y - u.y}, {p.x - u.x, yf - .002f, p.y - u.y}, LM); } } }
        const float R = r - .05f; b.tint = ST; b.box({-r, -.02f, z0}, {r, y1 + .1f, zi - .05f}, LM, NOB | 1 | 2); b.box({-r, .04f, zi - .05f}, {r, y1 + .1f, zi}, LM, NOB | 1 | 2 | 32);
        if (modern) {      // two uprights, two bars, no fan
            b.tint = {}; std::vector<vec3> p{{-R, yg + .06f, zi}, {R, yg + .06f, zi}}; for (int s = 0; s <= S; s++) { float a = PI * s / S; p.push_back({R * std::cos(a), yg + .06f, zs + R * std::sin(a)}); } b.poly(p, M_GLASS); b.tint = {206, 208, 214}; const float t = .045f; auto top = [&](float x) { return zs + std::sqrt(std::max(0.f, R * R - x * x)); };
            for (float x : {-R * .40f, R * .40f}) b.box({x - t, yg, zi}, {x + t, yg + .1f, top(x) - .01f}, M_SASH, NOB | 16 | 32); for (float z : {48.95f - zc, 51.95f - zc}) b.box({-R, yg - .01f, z - t}, {R, yg + .1f, z + t}, M_SASH, NOB | 1 | 2); b.box({-R, yg - .01f, zi}, {R, yg + .1f, zi + .08f}, M_SASH, NOB | 1 | 2 | 16); archLoft(b, {{R + .01f, zs, yg}, {R - .08f, zs, yg}, {R - .08f, zs, yg + .06f}}, zi, S, M_SASH); b.tint = {}; continue; }
        const float mu = .13f, ca = .15f, zt = zs - .22f; b.tint = {214, 205, 190}; if (l < 2) mas::run(b, -R, R, yg - .05f, mas::Mould().up(.035f).out(.02f).up(.05f).out(.015f).reversa(.05f, .06f, 4).out(.02f).up(.035f).in(.08f).up(.04f), zt, M_SASH); else b.box({-R, yg - .06f, zt}, {R, y1 + .1f, zt + .22f}, M_SASH, NOB | 1 | 2); b.tint = SA;
        b.box({-mu, yg - .05f, zi}, {mu, y1 + .1f, zt}, M_SASH, NOB | 16 | 32); if (l == 0) { b.box({-mu * .62f, yg - .065f, zi + .1f}, {mu * .62f, yg - .04f, zt - .10f}, M_SASH, NOB); b.box({-mu - .015f, yg - .075f, zt - .09f}, {mu + .015f, yg - .04f, zt}, M_SASH, NOB); }
        for (int s = -1; s <= 1; s += 2) { b.tint = SA; b.box({s < 0 ? -R : R - ca, yg - .05f, zi}, {s < 0 ? -R + ca : R, y1 + .1f, zt}, M_SASH, NOB | 16 | 32); if (l == 0) b.box({s < 0 ? -R + .03f : R - ca + .03f, yg - .065f, zi + .1f}, {s < 0 ? -R + ca - .03f : R - .03f, yg - .04f, zt - .10f}, M_SASH, NOB); sash(b, s < 0 ? -R + ca : mu, s < 0 ? -mu : R - ca, zi, zt, yg - .02f, l, SA, 49.78f - zc); }
        { b.tint = {}; std::vector<vec3> p; for (int s = 0; s <= S; s++) { float a = PI * s / S; p.push_back({R * std::cos(a), yg + .06f, zs + R * std::sin(a)}); } b.poly(p, M_GLASS); b.tint = SA;
          if (l < 2) { archLoft(b, {{R + .01f, zs, yg - .03f}, {R - .10f, zs, yg - .03f}, {R - .13f, zs, yg + .01f}, {R - .16f, zs, yg + .06f}}, zs, S, M_SASH, 0, PI, false); archLoft(b, {{.27f, zs, yg + .01f}, {.10f, zs, yg - .01f}, {.0f, zs, yg - .01f}}, zs, 8, M_SASH, 0, PI, false); for (int k = 1; k < 6; k++) { float a = PI * k / 6; vec3 d{std::cos(a), 0, std::sin(a)}, u{-std::sin(a) * .020f, 0, std::cos(a) * .020f}, A{0, yg + .012f, zs}; vec3 p0 = A + d * .22f, p1 = A + d * (R - .13f); b.quad(p0 + u, p0 - u, p1 - u, p1 + u, M_SASH); } } }
        b.tint = {};
    }
    reg3(w, name, P, 34, 110, 1e9f, 4.2f);
}
struct Win { int n = 1; float mull = .3f; float sur = 0, lint = 0; int key = 0; bool shelf = false; Tint t = SU; float rev = .22f; bool grid = false; };
void flatWindow(World& w, const char* name, float W, float H, const Win& o) {            // W x H opening with n sash pairs; optional stone frame with a small key, frieze with brackets and shelf
    Part P; float hw = W / 2, hh = H / 2; Mat m = LM;
    for (int l = 0; l < 3; l++) {
        MeshBuilder& b = P.k[l]; float pw = (W - o.mull * (o.n - 1)) / o.n; for (int k = 0; k < o.n; k++) { float x = -hw + k * (pw + o.mull); sash(b, x, x + pw, -hh, hh, o.rev - .12f, l, o.t); if (k) { b.tint = o.t; b.box({x - o.mull, o.rev - .14f, -hh}, {x, o.rev, hh}, M_SASH, NOB | 16 | 32); } } b.tint = ST;
        if (o.sur > 0) {      // frame: flat, a fillet round the opening and a raised edge outside, mitred
            const float s = o.sur, t = hh + o.lint; const V2 in{{hw, -hh}, {hw, hh}, {-hw, hh}, {-hw, -hh}}; struct R { float d, y; }; const std::vector<R> r = l == 0 ? std::vector<R>{{-.001f, o.rev - .10f}, {0, -.040f}, {.045f, -.040f}, {.050f, -.052f}, {.72f, -.052f}, {.74f, -.068f}, {.82f, -.076f}, {.97f, -.080f}, {1.f, -.068f}, {1.001f, .01f}} : std::vector<R>{{-.001f, o.rev - .10f}, {0, -.045f}, {.75f, -.052f}, {.80f, -.078f}, {1.f, -.078f}, {1.001f, .01f}};
            auto at = [&](int k, const R& q) { const float e = q.d <= .05f ? q.d : q.d * (k == 1 || k == 2 ? s : s); const float u = q.d <= .05f ? q.d : q.d * o.lint; float x = k < 2 ? hw + e : -hw - e, z = k == 0 || k == 3 ? -hh : hh + u; return vec3{x, q.y, z}; }; for (size_t j = 0; j + 1 < r.size(); j++) for (int k = 0; k < 3; k++) b.quad(at(k, r[j]), at(k, r[j + 1]), at(k + 1, r[j + 1]), at(k + 1, r[j]), m); (void)in;
            if (o.key) { b.tint = mas::shade(ST, 1.01f); stone(b, {{-.17f, hh + .02f}, {.17f, hh + .02f}, {.21f, t + (o.key == 1 ? .12f : 0.f)}, {-.21f, t + (o.key == 1 ? .12f : 0.f)}}, {0, 0, 0, 0}, -.05f, o.key == 1 ? .045f : .055f, .012f, .012f, m); }
            if (o.shelf) { const float zf = t, x = hw + s; b.tint = ST; b.box({-x + .01f, -.05f, zf - .01f}, {x - .01f, .02f, zf + .16f}, m, NOB | 16 | 32); b.tint = mas::shade(ST, .60f); if (l < 2) for (float e : {-1.f, 1.f}) { const float c = e * (x - .13f); stone(b, {{c - .10f, zf - .16f}, {c + .10f, zf - .16f}, {c + .13f, zf + .12f}, {c - .13f, zf + .12f}}, {0, 0, 0, 0}, -.05f, .13f, .02f, .05f, m); } b.tint = mas::shade(ST, .92f); if (l < 2) mas::run(b, -x, x, -.05f, mas::Mould().out(.03f).up(.02f).ovolo(.05f, .05f, 3).out(.03f).up(.02f).out(.16f).drip(.02f, .012f).out(.02f).up(.10f).out(.012f).reversa(.05f, .06f, 4).up(.025f).slope(-.40f, .05f), zf + .10f, m, .06f, .06f); else b.box({-x - .30f, -.35f, zf + .16f}, {x + .30f, .02f, zf + .38f}, m, NOB); } }
        if (o.grid && l < 2) { b.tint = {}; float y = -.02f; for (int k = 0; k <= 7; k++) { float x = -hw + .03f + (W - .06f) * k / 7; b.box({x - .011f, y, -hh}, {x + .011f, y + .022f, hh}, M_IRON, NOB | 16 | 32); } for (int k = 0; k <= 5; k++) { float z = -hh + .03f + (H - .06f) * k / 5; b.box({-hw, y, z - .012f}, {hw, y + .022f, z + .012f}, M_IRON, NOB | 1 | 2); } }
        b.tint = {};
    }
    reg3(w, name, P, 30, 105, 1e9f, std::max(hw + o.sur, hh + o.lint) + .6f);
}
// Main-floor window with a square head: smooth reveal, pointed blocks, a flat arch of pointed stones with a raised key
void rectWindow(World& w, const char* name, float W, float sur, float zTop, float lint) {
    Part P; const float zc = 49.6f, z0 = ZW - zc, zi = z0 + .26f, z1 = zTop - zc, hw = W / 2, rev = .42f, yg = rev - .10f, yf = -.062f, o = hw + sur;
    for (int l = 0; l < 3; l++) {
        MeshBuilder& b = P.k[l]; b.tint = ST; for (int s = -1; s <= 1; s += 2) { float x = s * hw; if (s < 0) b.quad({x, yf, z0}, {x, rev, z0}, {x, rev, z1}, {x, yf, z1}, LM); else b.quad({x, rev, z0}, {x, yf, z0}, {x, yf, z1}, {x, rev, z1}, LM); jamb(b, hw, o, z0, z1, zc, s, l); }
        b.quad({-hw, rev, z1}, {hw, rev, z1}, {hw, yf, z1}, {-hw, yf, z1}, LM);
        if (l < 2) { b.tint = mas::shade(ST, .5f); b.quad({-o, -.004f, z1}, {o, -.004f, z1}, {o, -.004f, z1 + lint}, {-o, -.004f, z1 + lint}, LM); const int n = 7; const float kw = W * .20f, p = (W - kw) / (n - 1), f = 1.42f; auto foot = [&](int i) { return i <= n / 2 ? -hw + p * i : hw - p * (n - i); }; for (int i = 0; i < n; i++) { const bool k = i == n / 2; const float a = foot(i), e = foot(i + 1), zt = z1 + lint + (k ? .085f : 0), g = 1 + (f - 1) * (zt - z1) / lint, ta = std::max(-o, a * g), te = std::min(o, e * g); b.tint = mas::vary(ST, uint32_t(i + 60), .04f); V2 q; if (i == 0) q = {{-o, z1}, {e, z1}, {te, zt}, {-o, zt}}; else if (i == n - 1) q = {{a, z1}, {o, z1}, {o, zt}, {ta, zt}}; else q = {{a, z1}, {e, z1}, {te, zt}, {ta, zt}}; const float d = -yf + (k ? .02f : 0); stone(b, q, {0, .007f, 0, .007f}, 0, d, .010f, .010f); if (!k) point4(b, q[0], q[1], q[2], q[3], -d, .055f, .013f, .050f); else { b.quad({a + .07f, -d - .002f, z1 + .07f}, {e - .07f, -d - .002f, z1 + .07f}, {te - .06f, -d - .012f, zt - .08f}, {ta + .06f, -d - .012f, zt - .08f}, LM); } } }
        else b.box({-o, yf, z1}, {o, .02f, z1 + lint}, LM, NOB); b.tint = ST; b.box({-hw, -.02f, z0}, {hw, rev + .1f, zi - .05f}, LM, NOB | 1 | 2); b.box({-hw, .04f, zi - .05f}, {hw, rev + .1f, zi}, LM, NOB | 1 | 2 | 32);
        const float ca = .10f; b.tint = SA; for (int s = -1; s <= 1; s += 2) b.box({s < 0 ? -hw : hw - ca, yg - .05f, zi}, {s < 0 ? -hw + ca : hw, rev + .1f, z1}, M_SASH, NOB | 16 | 32); b.box({-hw, yg - .05f, z1 - .10f}, {hw, rev + .1f, z1}, M_SASH, NOB | 1 | 2 | 32);
        sash(b, -hw + ca, hw - ca, zi, z1 - .10f, yg - .02f, l, SA, 49.78f - zc, .06f); if (l < 2) { b.tint = SA; b.box({-.028f, yg + .0f, zi}, {.028f, yg + .07f, z1 - .1f}, M_SASH, NOB | 16 | 32); } b.tint = {};
    }
    reg3(w, name, P, 34, 110, 1e9f, 3.4f);
}
void tabletProto(World& w, const char* name, float W) {                  // stone tablet: a field in a raised edge, feet at both ends, a small carved crest
    Part P; const float a = W / 2, h = .90f, d = .060f; for (int l = 0; l < 3; l++) { MeshBuilder& b = P.k[l]; b.tint = ST; if (l == 2) { b.box({-a, -d, 0}, {a, .02f, h}, LM, NOB); b.box({-a * .5f, -d, h}, {a * .5f, .02f, h + .07f}, LM, NOB | 16); continue; }
        b.box({-a, -d, 0}, {a, .02f, h}, LM, NOB | 4); mas::sunk(b, -a, a, 0, h, -d, .035f, .13f, .085f, .035f, .016f, LM); for (float s : {-1.f, 1.f}) b.box({s > 0 ? a - .36f : -a, -d - .004f, -.055f}, {s > 0 ? a : -a + .36f, .02f, 0}, LM, NOB | 32); b.box({-a * .52f, -d, h}, {a * .52f, .02f, h + .05f}, LM, NOB | 16); b.box({-a * .30f, -d - .004f, h + .05f}, {a * .30f, .02f, h + .095f}, LM, NOB | 16);
        if (l == 0) { const vec3 o = b.org; b.org = {0, -d, 0}; mas::ell(b, 0, h + .115f, .15f, .065f, {{1.f, 0}, {.9f, .03f}, {.55f, .045f}, {0, .05f}}, 12, LM); for (float s : {-1.f, 1.f}) { mas::roll(b, s * .20f, h + .085f, .045f, .03f, 10, LM); mas::leaf(b, {s * .06f, h + .02f}, s * 1.3f, .24f, .035f, .02f, s * .5f, LM); } b.org = o; } b.tint = {}; }
    reg3(w, name, P, 40, 120, 1e9f, 1.2f, false, false, true);
}
void keyProto(World& w) {                                                // carved keystone of the second floor: a mask under a shell, leaves, a shield, a drop below. Stands on the face of the stone; z 0 = foot of the arch
    Part P; P.n = 2; for (int l = 0; l < 2; l++) { MeshBuilder& b = P.k[l]; b.tint = {214, 200, 182}; if (l) { b.tint = {170, 156, 140}; mas::ell(b, 0, .82f, .13f, .17f, {{1.f, 0}, {.7f, .06f}, {0, .08f}}, 7, LM); mas::ell(b, 0, .36f, .11f, .2f, {{1.f, 0}, {.6f, .035f}, {0, .04f}}, 7, LM); continue; }
        for (float s : {-1.f, 1.f}) { mas::roll(b, s * .125f, 1.00f, .06f, .05f, 10, LM); mas::leaf(b, {s * .03f, .92f}, s * .9f, .22f, .045f, .045f, s * 1.1f, LM); mas::leaf(b, {s * .05f, .66f}, s * 2.3f, .20f, .040f, .035f, s * .8f, LM); mas::leaf(b, {s * .06f, .56f}, s * 2.9f, .24f, .035f, .030f, s * -.7f, LM); mas::cord(b, {{s * .13f, -.03f, .92f}, {s * .15f, -.04f, .74f}, {s * .12f, -.035f, .56f}, {s * .13f, -.03f, .38f}, {s * .08f, -.03f, .20f}}, .010f, .020f, 5, LM); }
        for (int k = -2; k <= 2; k++) mas::leaf(b, {k * .02f, .94f}, k * .42f, .15f, .028f, .05f, 0, LM); mas::ell(b, 0, .83f, .095f, .125f, {{1.f, 0}, {.95f, .05f}, {.7f, .085f}, {0, .10f}}, 12, LM); b.tint = {120, 108, 98}; for (float s : {-1.f, 1.f}) mas::ell(b, s * .036f, .86f, .018f, .012f, {{1.f, .094f}, {0, .098f}}, 6, LM); mas::ell(b, 0, .775f, .032f, .012f, {{1.f, .092f}, {0, .096f}}, 6, LM); b.tint = {214, 200, 182}; mas::ell(b, 0, .82f, .016f, .045f, {{1.f, .09f}, {0, .125f}}, 6, LM);
        mas::ell(b, 0, .40f, .085f, .15f, {{1.f, 0}, {1.f, .03f}, {.86f, .042f}, {.80f, .028f}, {0, .045f}}, 14, LM); mas::roll(b, 0, .185f, .045f, .03f, 10, LM); mas::leaf(b, {0, .13f}, PI, .16f, .045f, .03f, 0, LM); }
    reg3(w, "kt_mask", P, 45, 1e9f, 0, 1.f, false);
}
void parts(World& w) {
    teethProtos(w); archWindow(w, "kt_arch", 1.79f, 1.15f, 53.50f); archWindow(w, "kt_archm", 1.79f, 1.15f, 53.50f, true); archWindow(w, "kt_archd", 1.72f, 1.06f, 53.42f); tabletProto(w, "kt_tab", 1.70f); tabletProto(w, "kt_tabn", 1.40f); keyProto(w);
    rectWindow(w, "kt_rect", 1.60f, .57f, 51.56f, .60f); rectWindow(w, "kt_rectn", 1.24f, .39f, 51.56f, .60f);
    { Win o; flatWindow(w, "kt_2", 1.47f, 2.71f, o); flatWindow(w, "kt_2b", 1.80f, 2.71f, o); flatWindow(w, "kt_2d", 1.25f, 2.71f, o); }
    { Win o; o.sur = .42f; o.lint = .35f; o.key = 1; flatWindow(w, "kt_3", 1.47f, 3.23f, o); o.key = 2; o.lint = .56f; o.shelf = true; flatWindow(w, "kt_3b", 1.47f, 3.23f, o); Win n; flatWindow(w, "kt_3d", 1.24f, 3.23f, n); }
    { Win o; flatWindow(w, "kt_4", 1.42f, 1.30f, o); flatWindow(w, "kt_4d", 1.18f, 1.30f, o); Win p; p.sur = .42f; p.lint = .36f; flatWindow(w, "kt_3p", 1.42f, 1.55f, p); }
    { Win o; o.t = SAG; o.rev = .36f; flatWindow(w, "kt_side", .86f, 4.10f, o); }
    { Win o; o.n = 2; o.mull = .07f; o.t = DK; o.rev = .30f; o.grid = true; flatWindow(w, "kt_base", 1.30f, 2.25f, o); }
    { Part P; P.n = 2; for (int l = 0; l < 2; l++) { MeshBuilder& b = P.k[l]; b.tint = ST; float r = .075f; std::vector<vec2> p{{r * .8f, 0}, {r * .8f, .05f}, {r * .5f, .08f}, {r * 1.05f, .20f}, {r * .95f, .27f}, {r * .45f, .45f}, {r * .8f, .51f}, {r * .8f, .56f}}; if (l) p = {{r * .7f, 0}, {r, .22f}, {r * .5f, .44f}, {r * .8f, .56f}}; b.lathe(p, l ? 5 : 10, {0, 0, 0}, LM, PI, 2 * PI); } reg3(w, "kt_baluster", P, 40, 1e9f, 0, .7f, false); }
    {   // plain sheet of glass sized by the instance, for doors: its seed can be chosen, static glass picks its own blinds
        Proto q; q.name = "kt_pane"; q.nlod = 1; q.dist[0] = 1e9f; q.radius = 1.6f; q.shadow = false; MeshBuilder b; b.quad({-1, 0, -1}, {1, 0, -1}, {1, 0, 1}, {-1, 0, 1}, M_GLASS); const float U[4] = {-1, 1, 1, -1}, V[4] = {-1, -1, 1, 1}; for (int k = 0; k < 4; k++) { b.v[k].p = {0, 0, 0}; b.v[k].u = U[k]; b.v[k].v = V[k]; } q.lod[0].v = b.v; q.lod[0].i = b.i; w.addProto(std::move(q)); }
}
