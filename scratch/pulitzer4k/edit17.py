R0='/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa5636a3fb3c10fcb/src/'
F=R0+'masonry.h'; s=open(F).read()
def R(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(c,a[:120]); s=s.replace(a,b)
R("struct Rustic { float ch = .5f, len = 1.2f, d = .03f, bev = .03f, groove = 0; Tint t{243, 234, 217}; Mat m = M_LIMESTONE; float vary = .05f; };       // course height, mean length, relief, bevel, flat bottom of the channel between two blocks",
'''// Rounded rustication (Pulitzer, tour 1884 and 1898 s): the lower edge of a stone is cut back in a broad round slope that runs out in a point before each end, upright joints are shallow
// V grooves, the upper edge is crisp and carries the shadow. slope: its height, d: its depth, stop: length over which it runs out, vee, vd: half width and depth of the upright groove,
// arris: small chamfer along the upper edge (0: left to the renderer, which rounds every hard edge by 9 mm), dirt: tone at the bottom of the bed joint
struct Dressed { float slope = .052f, d = .045f, stop = .06f, vee = .019f, vd = .011f, arris = 0, dirt = .30f; };
// One such stone; its front lies in the plane y, the groove goes in to y + d, so nothing is needed behind it. l and r: x of its ends at the foot and at the top (they may slant). Ends: 0 joint
// with the next stone, 1 plain end, the slope runs out `margin` before it, 2 goes on (cut flat). gapLo, gapHi: stretch of the lower or upper edge over or under an opening, left uncut. 14 triangles
inline void dressed(MeshBuilder& b, vec2 l, vec2 r, float z0, float z1, float y, const Dressed& q, int e0, int e1, Mat m, float margin = .03f, bool lo = true, bool top = true, vec2 gapLo = {0, 0}, vec2 gapHi = {0, 0}) {
    const Tint t0 = b.tint; const float H = z1 - z0, t = std::min(q.slope, H * .4f), v0 = e0 ? 0 : q.vee, v1 = e1 ? 0 : q.vee; auto XL = [&](float z) { return l.x + (l.y - l.x) * (z - z0) / H; }; auto XR = [&](float z) { return r.x + (r.y - r.x) * (z - z0) / H; }; const float zt = z1 - q.arris;
    auto at = [&](size_t back, float deg, float k, float warm, int ao) { Vtx& v = b.v[b.v.size() - back]; if (deg >= 0) v.n = packN(b.xn({0, -std::cos(deg * PI / 180), -std::sin(deg * PI / 180)})); v.c[0] = uint8_t(t0.r * k); v.c[1] = uint8_t(t0.g * k * (1 - warm * .5f)); v.c[2] = uint8_t(t0.b * k * (1 - warm)); v.ex[2] = uint8_t(ao); };
    struct G { float a, b; bool sa, sb; }; G g[2]; int n = 0; if (lo) { float a = l.x + (e0 == 1 ? margin : v0), c = r.x - (e1 == 1 ? margin : v1); const bool sa = e0 != 2, sc = e1 != 2; if (gapLo.y > gapLo.x) { if (gapLo.x - margin - a > 2 * q.stop) g[n++] = {a, gapLo.x - margin, sa, true}; if (c - gapLo.y - margin > 2 * q.stop) g[n++] = {gapLo.y + margin, c, true, sc}; } else if (c - a > .05f) g[n++] = {a, c, sa, sc}; }
    float x = l.x + v0; for (int k = 0; k < n; k++) {      // face, from slope to slope
        const float a = g[k].a, c = g[k].b, w = std::min(q.stop, (c - a) * .45f), a1 = a + (g[k].sa ? w : 0), c1 = c - (g[k].sb ? w : 0), xe = k + 1 < n ? (c + g[k + 1].a) / 2 : r.x - v1, f = .70f, ym = y + q.d * f, zm = z0 + t * (1 - f), yb = y + q.d; const float ua = k ? x : XL(zt) + v0, ue = k + 1 < n ? xe : XR(zt) - v1;
        b.quad({a1, y, z0 + t}, {c1, y, z0 + t}, {ue, y, zt}, {ua, y, zt}, m); if (x < a - .001f) b.quad({x, y, z0}, {a, y, z0}, {a1, y, z0 + t}, {ua, y, zt}, m); else if (a1 > x + .001f) b.tri({x, y, z0}, {a1, y, z0 + t}, {ua, y, zt}, m); else if (std::fabs(ua - x) > .001f) b.tri({a1, y, z0 + t}, {ua, y, zt}, {x, y, z0 + t}, m);
        if (xe > c + .001f) b.quad({c1, y, z0 + t}, {c, y, z0}, {xe, y, z0}, {ue, y, zt}, m); else if (c1 < xe - .001f) b.tri({c1, y, z0 + t}, {c, y, z0}, {ue, y, zt}, m);
        b.quad({a1, ym, zm}, {c1, ym, zm}, {c1, y, z0 + t}, {a1, y, z0 + t}, m); at(4, 50, .84f, .10f, 200); at(3, 50, .84f, .10f, 200); at(2, 14, .97f, .02f, 245); at(1, 14, .97f, .02f, 245);
        b.quad({a1, yb, z0}, {c1, yb, z0}, {c1, ym, zm}, {a1, ym, zm}, m); at(4, 78, q.dirt, .14f, 90); at(3, 78, q.dirt, .14f, 90); at(2, 50, .84f, .10f, 200); at(1, 50, .84f, .10f, 200);
        if (g[k].sa) { b.tri({a, y, z0}, {a1, yb, z0}, {a1, y, z0 + t}, m); at(2, -1, q.dirt * 1.3f, .12f, 110); at(3, -1, .8f, .06f, 200); at(1, -1, .95f, .02f, 240); } if (g[k].sb) { b.tri({c, y, z0}, {c1, y, z0 + t}, {c1, yb, z0}, m); at(1, -1, q.dirt * 1.3f, .12f, 110); at(3, -1, .8f, .06f, 200); at(2, -1, .95f, .02f, 240); }
        x = xe; }
    if (!n) b.quad({l.x + v0, y, z0}, {r.x - v1, y, z0}, {XR(zt) - v1, y, zt}, {XL(zt) + v0, y, zt}, m);
    if (!e0) { b.quad({l.x, y + q.vd, z0}, {l.x + v0, y, z0}, {l.y + v0, y, z1}, {l.y, y + q.vd, z1}, m); at(4, -1, .70f, .05f, 170); at(1, -1, .70f, .05f, 170); } if (!e1) { b.quad({r.x - v1, y, z0}, {r.x, y + q.vd, z0}, {r.y, y + q.vd, z1}, {r.y - v1, y, z1}, m); at(3, -1, .70f, .05f, 170); at(2, -1, .70f, .05f, 170); }
    if (q.arris > 0) b.quad({XL(zt) + v0, y, zt}, {XR(zt) - v1, y, zt}, {r.y - v1, y + q.arris, z1}, {l.y + v0, y + q.arris, z1}, m);
    if (top) { auto lid = [&](float a, float c) { if (c - a < .01f) return; b.quad({a, y + q.arris, z1}, {c, y + q.arris, z1}, {c, y + q.d, z1}, {a, y + q.d, z1}, m); at(2, -1, .45f, .1f, 130); at(1, -1, .45f, .1f, 130); }; if (gapHi.y > gapHi.x) { lid(l.y, gapHi.x); lid(gapHi.y, r.y); } else lid(l.y, r.y); }
    b.tint = t0;
}
struct Rustic { float ch = .5f, len = 1.2f, d = .03f, bev = .03f, groove = 0; Tint t{243, 234, 217}; Mat m = M_LIMESTONE; float vary = .05f; float slope = 0, stop = .06f, vee = .019f, arris = 0, margin = .03f; };       // course height, mean length, relief, bevel, flat bottom of the channel between two blocks; slope > 0: rounded rustication (Dressed above), d is then the depth of the bed joint, margin what stays smooth before an opening or a corner''')
R("b.tint = vary(r.t, hash2(int(std::floor((p0 + 97) * 41)) + i * 7 + idx * 131, k * 13 + int(a * 10)), r.vary); block(b,",
  "b.tint = vary(r.t, hash2(int(std::floor((p0 + 97) * 41)) + i * 7 + idx * 131, k * 13 + int(a * 10)), r.vary); if (r.slope > 0) { dressed(b, {mixf(p0, q.l0, f0), mixf(p1, q.l1, f0)}, {mixf(p0, q.l0, f1), mixf(p1, q.l1, f1)}, a, c, y - r.d, {r.slope, r.d, r.stop, r.vee, r.vee * .58f, r.arris}, i ? 0 : 1, i + 1 < m ? 0 : 1, r.m, r.margin); continue; } block(b,")
open(F,'w').write(s)
F=R0+'ashlar.h'; s=open(F).read()
R('#include "campus.h"','#include "campus.h"\n#include "masonry.h"')
R("struct Cut { float cz, cx, dep, stop; };","struct Cut { float cz, cx, dep, stop; const mas::Dressed* round = nullptr; };")
R("// smooth margin left where a bed joint stops short of a corner","// smooth margin left where a bed joint stops short of a corner; round: the lower edges are cut back in a rounded slope instead (masonry.h), stop is then the margin") if "// smooth margin left where a bed joint stops short of a corner" in s else R("depth of the joint, smooth margin left where a bed joint stops short of a corner","depth of the joint, smooth margin left where a bed joint stops short of a corner; round: the lower edges are cut back in a rounded slope instead (masonry.h)")
R("size_t v = b.v.size(); stone(b, xa, xb, q.z0, q.z1, q.y + s.jy * ((h / 7 % 100) / 50.f - 1), c, k ? 0 : i.e0, k + 2 < j.size() ? 0 : i.e1, q.lo, q.hi, gl, gh, s.m);",
  "size_t v = b.v.size(); if (c.round) mas::dressed(b, {xa, xa}, {xb, xb}, q.z0, q.z1, q.y, *c.round, k ? 0 : i.e0, k + 2 < j.size() ? 0 : i.e1, s.m, c.stop, q.lo, q.hi, gl, gh); else stone(b, xa, xb, q.z0, q.z1, q.y + s.jy * ((h / 7 % 100) / 50.f - 1), c, k ? 0 : i.e0, k + 2 < j.size() ? 0 : i.e1, q.lo, q.hi, gl, gh, s.m);")
open(F,'w').write(s)
F=R0+'b_pulitzer.cpp'; s=open(F).read()
R("const Cut VJ{.046f, .017f, .036f, .040f},","const mas::Dressed ROUND{.052f, .045f, .065f, .019f, .011f}, ROUNDQ{.046f, .040f, .055f, .016f, .010f};      // measured on the straightened film: 1884 and 1898 s (base), 4 and 6 s (corner piers)\nconst Cut VJ{.052f, .019f, .045f, .030f, &ROUND},")
R("Cut{.030f, .013f, .026f, .012f}, s);","Cut{.046f, .016f, .040f, .045f, &ROUNDQ}, s);")
i=s.index("const mas::Dressed ROUND{"); 
# the piers stand before these lines: forward them
line="const mas::Dressed ROUND{.052f, .045f, .065f, .019f, .011f}, ROUNDQ{.046f, .040f, .055f, .016f, .010f};      // measured on the straightened film: 1884 and 1898 s (base), 4 and 6 s (corner piers)\n"
s=s.replace(line,""); k=s.index("void pier(World& w, const Face& f,"); s=s[:k]+line+s[k:]
open(F,'w').write(s); print('ok')
