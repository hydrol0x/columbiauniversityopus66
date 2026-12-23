p='src/b_dodge.cpp'; s=open(p).read()
def sub(a,b,n=1):
    global s
    assert a in s,'NOT FOUND: '+a[:120]; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
# tints
sub('ST{228, 220, 212}','ST{240, 232, 223}'); sub('BK{255, 250, 236}','BK{250, 238, 224}'); sub('SOOT{214, 204, 196}','SOOT{216, 207, 197}')
# sash: glass well behind the frame's face
sub('float g = y + .05f;','const float g = y + .085f;'); sub('{x0, g + .045f, z0}, {x1, g + .045f, z0}, {x1, g + .045f, zm}, {x0, g + .045f, zm}','{x0, g + .05f, z0}, {x1, g + .05f, z0}, {x1, g + .05f, zm}, {x0, g + .05f, zm}')
i=s.index('void sash('); j=s.index('\n}\n',i); t=s[i:j]; t=t.replace('y + .1f','y + .16f').replace('{a, y + .025f, zm - .03f}, {c, y + .07f, zm + .03f}','{a, y + .055f, zm - .03f}, {c, y + .105f, zm + .03f}').replace('yy = y + (u ? .025f : .07f)','yy = y + (u ? .055f : .105f)'); s=s[:i]+t+s[j:]
sub('sash(b, -hw, hw, -hh, hh, o.rev - .1f, l, o.t, o.t2);','sash(b, -hw, hw, -hh, hh, o.rev - .04f, l, o.t, o.t2);'); sub('o.rev - .08f, hh}','o.rev - .02f, hh}')
# blinds: behind both sashes
i=s.index('// Pale roller blinds'); j=s.index('int blindOf',i)
s=s[:i]+'''// Pale roller blinds, drawn right behind the sashes; y: face of the frame, or, with one = true, the plane of the blind itself. how: 0 none, 1 down to the meeting rail or a little past it, 2 right down
void blind(Fc& F, float x, float y, float z0, float z1, float W, int how, int k, bool one = false) {
    if (how <= 0) return; const float r1 = hashf(k * 13 + 5, 71), r2 = hashf(k * 7 + 3, 37), lo = how == 2 ? z0 + .03f : mixf(z0, z1, .42f + .22f * r1), zm = one ? z0 : (z0 + z1) / 2; const Tint A{182, 194, 168}, B{196, 194, 172}, C{170, 188, 182}; Tint t = r2 < .45f ? A : r2 < .75f ? B : C; t = mas::shade(t, .84f + .16f * r1);
    const float up = std::max(lo, zm); F.put("dg_blind", x, one ? y : y + .080f, (up + z1) / 2, W, z1 - up, t); if (lo < zm) F.put("dg_blind", x, y + .130f, (lo + zm) / 2, W, zm - lo, t);
}
'''+s[j:]
sub('blind(F, x + s * xc, yp - .012f, z0, z1, 2 * hw, t, q); blind(F, x + s * xc, yp - .012f, z2, z3, 2 * hw, u, q + 40);','blind(F, x + s * xc, yp - .012f, z0, z1, 2 * hw, t, q, true); blind(F, x + s * xc, yp - .012f, z2, z3, 2 * hw, u, q + 40, true);')
sub('blindOf(q + 40 + int(s)), q + 40);','blindOf(q + 40 + int(s)), q + 40, true);')
sub('.22f - .1f + .044f, z - H / 2','.18f, z - H / 2'); s=s.replace('r + .164f, 55.15f','r + .18f, 55.15f').replace('blind(F, x, .164f,','blind(F, x, .18f,')
# columns: soot in the flutes, more towards the capital
sub('b.tint = mas::shade(ST, .92f - .42f * dm); for (int v = 0; v < V; v++) b.quad(','for (int v = 0; v < V; v++) { b.tint = mas::shade(ST, (.88f - .55f * dm) * (1 - .16f * v / V)); b.quad('); sub('zfix(at(v + 1, a, prof[j].d), v + 1), m); }\n    // capital','zfix(at(v + 1, a, prof[j].d), v + 1), m); } }\n    // capital')
# boss: a plain disc with a raised rim and a button
i=s.index('    { Part P; P.n = 2; for (int l = 0; l < 2; l++) { MeshBuilder& b = P.k[l]; b.tint = mas::shade(ST, .93f); disc('); j=s.index('\n',i)
s=s[:i]+'    { Part P; P.n = 2; for (int l = 0; l < 2; l++) { MeshBuilder& b = P.k[l]; b.tint = ST; disc(b, 0, 0, 0, {{.29f, 0}, {.29f, .055f}, {.275f, .075f}, {.245f, .078f}, {.225f, .055f}, {.12f, .046f}, {.085f, .05f}, {.07f, .072f}, {0, .08f}}, l ? 12 : 28, LM); } reg3(w, "dg_boss", P, 60, 1e9f, 0, .5f, false); }'+s[j:]
# air conditioner: greyer
sub('b.tint = {206, 205, 200}; b.box({-.34f, -.62f, 0}, {.34f, .2f, .42f}','b.tint = {168, 168, 164}; b.box({-.32f, -.50f, 0}, {.32f, .2f, .40f}'); sub('b.quad({-.28f, -.625f, .06f}, {.28f, -.625f, .06f}, {.28f, -.625f, .36f}, {-.28f, -.625f, .36f}, M_PAINT)','b.quad({-.27f, -.505f, .06f}, {.27f, -.505f, .06f}, {.27f, -.505f, .35f}, {-.27f, -.505f, .35f}, M_PAINT)')
s=s.replace('for (float x : {-.345f, .345f}) b.quad({x, x > 0 ? -.55f : -.2f','for (float x : {-.325f, .325f}) b.quad({x, x > 0 ? -.45f : -.15f').replace('{x, x > 0 ? -.2f : -.55f, .10f}, {x, x > 0 ? -.2f : -.55f, .30f}, {x, x > 0 ? -.55f : -.2f, .30f}','{x, x > 0 ? -.15f : -.45f, .10f}, {x, x > 0 ? -.15f : -.45f, .30f}, {x, x > 0 ? -.45f : -.15f, .30f}').replace('b.box({-.28f, -.632f, .08f + k * .042f}, {.28f, -.625f, .092f + k * .042f}','b.box({-.27f, -.512f, .08f + k * .040f}, {.27f, -.505f, .092f + k * .040f}').replace('b.cyl({x, -.55f, 0}, {x, .02f, -.42f}','b.cyl({x, -.46f, 0}, {x, .02f, -.38f}')
# lantern: scroll bracket, six-sided glass, low crown with a fringe of points and one tall finial
i=s.index('        Part P; P.n = 2; for (int l = 0; l < 2; l++) { MeshBuilder& b = P.k[l]; const float o = .52f; int S = 8;'); j=s.index('        reg3(w, "dg_torch"',i)
s=s[:i]+'''        Part P; P.n = 2; for (int l = 0; l < 2; l++) { MeshBuilder& b = P.k[l]; const float o = .50f; const int S = 8; const vec3 c{0, -o, 0}; b.box({-.085f, -.045f, -.46f}, {.085f, .02f, .04f}, M_IRON, NOB); b.box({-.06f, -.06f, -.42f}, {.06f, -.04f, 0}, M_IRON);
            { std::vector<vec3> q; const int n = l ? 5 : 14; for (int k = 0; k <= n; k++) { float t = float(k) / n; q.push_back({0, -.04f - (o - .04f) * (.5f - .5f * std::cos(PI * t)), -.30f + .13f * std::sin(2 * PI * t) * (1 - .4f * t) + .16f * t}); } b.tube(q, .036f, l ? 5 : 8, M_IRON); if (!l) { std::vector<vec3> v; for (int k = 0; k <= 16; k++) { float a = k / 16.f * 2.6f * PI, r = .085f * (1 - .055f * k); v.push_back({0, -.20f - r * std::cos(a), -.27f - r * std::sin(a)}); } b.tube(v, .017f, 5, M_IRON); } }
            b.lathe({{.02f, -.26f}, {.05f, -.22f}, {.03f, -.17f}, {.075f, -.10f}, {.095f, -.02f}, {.06f, .06f}, {.042f, .12f}, {.052f, .16f}, {.036f, .20f}, {.05f, .30f}, {.085f, .40f}, {.10f, .44f}}, l ? 6 : 14, c, M_IRON);
            b.lathe({{.10f, .44f}, {.155f, .47f}, {.165f, .52f}, {.15f, .56f}, {.142f, .575f}}, S, c, M_IRON, PI / 8, 2 * PI + PI / 8, false); b.lathe({{.137f, .575f}, {.208f, 1.10f}}, S, c, M_GLOBE, PI / 8, 2 * PI + PI / 8, false); for (int k = 0; k < S; k++) { float a = k * PI / 4 + PI / 8; b.cyl(c + vec3{.140f * std::cos(a), .140f * std::sin(a), .57f}, c + vec3{.212f * std::cos(a), .212f * std::sin(a), 1.11f}, .015f, .015f, 4, M_IRON, false); }
            b.lathe({{.205f, 1.09f}, {.25f, 1.10f}, {.262f, 1.135f}, {.25f, 1.165f}, {.215f, 1.18f}, {.19f, 1.22f}, {.11f, 1.27f}, {.045f, 1.30f}, {.03f, 1.33f}, {.048f, 1.36f}, {.03f, 1.39f}, {.012f, 1.45f}, {.003f, 1.52f}}, S, c, M_IRON, PI / 8, 2 * PI + PI / 8, false);
            for (int k = 0; k < S; k++) { const float a = k * PI / 4 + PI / 8; const vec3 d{std::cos(a), std::sin(a), 0}; b.cyl(c + d * .245f + vec3{0, 0, 1.15f}, c + d * .285f + vec3{0, 0, 1.27f}, .020f, .012f, 4, M_IRON, false); b.cyl(c + d * .285f + vec3{0, 0, 1.27f}, c + d * .275f + vec3{0, 0, 1.36f}, .012f, .002f, 4, M_IRON, false); if (!l) for (float q : {-.09f, 0.f, .09f}) { const float a1 = a + PI / 8; const vec3 e{std::cos(a1), std::sin(a1), 0}, t{-e.y, e.x, 0}; b.cyl(c + e * .235f + t * q + vec3{0, 0, 1.155f}, c + e * .245f + t * q + vec3{0, 0, q == 0.f ? 1.255f : 1.215f}, .014f, .003f, 4, M_IRON, false); } } }
'''+s[j:]
# oculus: thin metal ring in a plain round hole, eight thin bars
i=s.index('void oculus('); j=s.index('\n}\n',i)
s=s[:i]+'''void oculus(Fc& F, float x, float z) {                                    // round window over the College Walk doors: a plain hole in the ashlar, a thin dark ring, eight thin bars round a small hub before dark glass
    MeshBuilder& b = F.b; const int S = 40; F.in({238, 226, 218}); disc(b, x, 0, z, {{.575f, .001f}, {.555f, -.012f}, {.55f, -.12f}}, S, GM); b.tint = {104, 116, 104}; disc(b, x, 0, z, {{.552f, -.075f}, {.545f, -.055f}, {.515f, -.055f}, {.50f, -.075f}, {.50f, -.14f}}, S, M_PAINT); b.tint = {}; disc(b, x, 0, z, {{.53f, -.13f}, {0, -.13f}}, S, M_GLASS);
    b.tint = {178, 172, 162}; for (int k = 0; k < 8; k++) { const float a = (k + .5f) * PI / 4, w0 = .013f; const vec3 d{std::cos(a), 0, std::sin(a)}, t{-d.z, 0, d.x}, o{x, .125f, z}, y{0, -.045f, 0}; const vec3 p0 = o + d * .05f - t * w0, p1 = o + d * .505f - t * w0, p2 = o + d * .505f + t * w0, p3 = o + d * .05f + t * w0; b.quad(p0 + y, p1 + y, p2 + y, p3 + y, M_PAINT); b.quad(p0, p1, p1 + y, p0 + y, M_PAINT); b.quad(p3 + y, p2 + y, p2, p3, M_PAINT); } disc(b, x, 0, z, {{.07f, -.12f}, {.07f, -.075f}, {.055f, -.06f}, {0, -.055f}}, 16, M_PAINT); b.tint = {};'''+s[j:]
# centre: sooty stone, brick only as panels in the single bays of the second floor
sub('const Tint WS{222, 211, 202}; const float z2 = 55.05f;','const Tint WS = south ? Tint{188, 174, 168} : Tint{160, 151, 141}; const float z2 = 55.05f;')
sub('{ F.in(BK); mas::Wall W(b, M_BRICK_HALL, BK, X(-CEN), X(CEN), z2, ZEN + .4f, r); W.cornerL','{ F.in(WS); mas::Wall W(b, LM, WS, X(-CEN), X(CEN), z2, ZEN + .4f, r); W.ashH = .62f; W.ashZ = ZF; W.cornerL')
sub('{X(o) + .52f, r + .02f, ZEN + .4f}, LM, NOB | 16 | 32);\n','{X(o) + .52f, r + .02f, ZEN + .4f}, LM, NOB | 16 | 32);\n    for (int k = 0; k < 5; k++) { const float x = X(bo[k]), h = k % 2 == 0 ? 1.265f : .65f; F.in(WS); for (float e : {-1.f, 1.f}) b.box({x + e * (h + .11f) - .11f, r - .05f, z2 + .05f}, {x + e * (h + .11f) + .11f, r + .02f, 58.22f}, LM, NOB | 16); b.box({x - h - .22f, r - .05f, 58.0f}, {x + h + .22f, r + .02f, 58.22f}, LM, NOB | 1 | 2); if (k % 2) for (float e : {-1.f, 1.f}) { F.in(BK); b.box({x + e * 1.30f - .36f, r - .012f, z2 + .30f}, {x + e * 1.30f + .36f, r + .02f, 58.0f}, M_BRICK_HALL, NOB); } }\n')
sub('mas::block(b, {{a, 56.05f}, {a + .19f, 56.6f}, {a, 57.15f}, {a - .19f, 56.6f}}, r, .035f, .02f, LM);','mas::block(b, {{a, 56.05f}, {a + .19f, 56.6f}, {a, 57.15f}, {a - .19f, 56.6f}}, r - .012f, .035f, .02f, LM);')
# entablature: pale and stained, the dentil course black
sub('F.in(SOOT); size_t v0 = b.v.size(); mas::run(b, pe, false, entM(), ZEN, LM); mas::rain(b, v0, ZEN + 1.5f);','F.in(SOOT); size_t v0 = b.v.size(); mas::run(b, pe, false, entM(), ZEN, LM); mas::rain(b, v0, ZEN + 1.5f); { mas::Mould k; k.o = .111f; k.p[0].o = .111f; k.up(.195f); F.in({96, 90, 84}); mas::run(b, pe, false, k, ZEN + 1.043f, LM); }')
sub('o = entM().p.back().o; F.in(ST);','o = entM().p.back().o; F.in({244, 244, 236});'); sub('F.w.put("dentil", {q.x, q.y, ZEN + 1.125f}, yaw, 0, 0, SOOT, .82f);','F.w.put("dentil", {q.x, q.y, ZEN + 1.125f}, yaw, 0, 0, Tint{150, 142, 132}, .82f);')
# belt, doors, letters
sub('ZBELT - .13f, {120, 106, 100})','ZBELT - .13f, {146, 133, 126})'); sub('ZBELT, {158, 144, 137})','ZBELT, {182, 169, 161})')
sub('if (glow > 0) b.tint = {58, 44, 30}; b.poly(p, glow > 0 ? M_PAINT : M_GLASS);','const bool solid = !solidLow && wood.r <= 26; if (glow > 0) b.tint = {58, 44, 30}; if (solid) b.tint = wood; b.poly(p, glow > 0 || solid ? M_PAINT : M_GLASS);')
sub('fp(F.f, .85f, -.014f, 42.88f)','fp(F.f, .75f, -.014f, 42.80f)')
s=s.replace('wing(*F, 1.84f, XM - CEN','wing(*F, 1.79f, XM - CEN').replace('XM + CEN, L - 1.84f, r','XM + CEN, L - 1.79f, r').replace('wing(*F, 1.84f, D - 1.84f','wing(*F, 1.79f, D - 1.79f')
open(p,'w').write(s)
p='src/area_lettering.cpp'; s=open(p).read()
sub('{{"DODGE HALL", .265f, 0, -.132f, 2.90f}}, BLACK, M_PAINT, RAISED, 0, .020f)','{{"DODGE HALL", .120f, 0, -.060f, 1.35f}}, BLACK, M_PAINT, RAISED, 0, .014f)')
sub('{{"COLUMBIA UNIVERSITY", .200f, 0, .060f, 2.70f}, {"SCHOOL OF THE ARTS   MILLER THEATRE", .112f, 0, -.186f, 2.84f}}, BLACK, M_PAINT, RAISED, 0, .018f, T_GILLB)','{{"COLUMBIA UNIVERSITY", .165f, 0, .050f, 3.02f}, {"SCHOOL OF THE ARTS   MILLER THEATRE", .095f, 0, -.160f, 3.02f}}, BLACK, M_PAINT, RAISED, 0, .016f)')
open(p,'w').write(s)
