p='src/hall1896.h'; s=open(p).read()
def sub(a,b,n=1):
    global s
    assert a in s,a[:100]; s=s.replace(a,b,n)
sub('fr(); b.tint = s.brick; wall(b, a, b1, 0, s.wallTop, y, op, .26f, M_BRICK_HALL);','fr(); b.tint = s.brick; size_t v0 = b.v.size(); wall(b, a, b1, 0, s.wallTop, y, op, .26f, M_BRICK_HALL); mas::rain(b, v0, s.zf + s.wallTop + .3f); v0 = b.v.size();')
sub('r, r.empty() ? 0 : .2f, M_BRICK_HALL); }\n    b.tint = {};','r, r.empty() ? 0 : .2f, M_BRICK_HALL); }\n    mas::rain(b, v0, s.zf + s.eave + .2f); b.tint = {};')
sub('''    run(b, O, true, {{0, e - .20f}, {.03f, e - .19f}, {.03f, e - .11f}, {.045f, e - .10f}, {.055f, e - .03f}, {.09f, e}, {.10f, e + .06f}, {.12f, e + .34f}, {.47f, e + .345f}, {.47f, e + .36f}, {.495f, e + .37f}, {.50f, e + .56f}}, 0, L);''',
'''    b.tint = mas::shade(s.stone, .80f); run(b, O, true, {{0, e - .20f}, {.03f, e - .19f}, {.03f, e - .11f}, {.045f, e - .10f}, {.055f, e - .03f}, {.09f, e}, {.10f, e + .06f}}, 0, L); b.tint = mas::shade(s.stone, .42f); run(b, O, true, {{.10f, e + .06f}, {.12f, e + .34f}, {.47f, e + .345f}, {.47f, e + .36f}}, 0, L); b.tint = mas::shade(s.stone, .90f); mas::stones(b, O, true, {{.47f, e + .36f}, {.495f, e + .37f}, {.50f, e + .56f}}, L, 1.5f, .55f, 11);      // the soffit is black with soot, the face of the cornice stained at every joint''')
sub('''    run(b, O, true, {{0, lo - .02f},''','''    mas::stones(b, O, true, {{0, lo - .02f},'''); sub('{.11f, hi - .015f}, {-.02f, hi + .01f}}, 0, L);','{.11f, hi - .015f}, {-.02f, hi + .01f}}, L, 1.6f, .16f, 21);')
open(p,'w').write(s)
p='src/b_mathematics.cpp'; s=open(p).read()
sub('using namespace h96; hero(w, 1084467)->hero = true; Spec s;','using namespace h96; hero(w, 1084467)->hero = true; look.stone = M_PALESTONE; Spec s; s.stone = {242, 234, 214}; s.brick = {228, 206, 206}; s.sash = {200, 200, 196}; s.blind = {116, 150, 136}; s.copper = {206, 222, 196};      // colours measured in the drone film of December 2022 (202 and 300 s)\n   ')
sub('for (float y : {29.85f, 51.25f}) ventilator(w, s, -108.78f, y, 70.0f, 2.9f, 1.6f, 72.40f, 72.95f);','for (float y : {29.85f, 51.25f}) cupola(w, s, -108.78f, y);')
i=s.rindex('}\nstatic Own reg'); s=s[:i]+'    look = Look{};\n'+s[i:]
sub('static void build(World& w) {','''// ventilator astride the ridge: a box of dull sheet metal under a pale ledge, open between copper posts on all four sides, a hipped roof of three sheets
static void cupola(World& w, const h96::Spec& s, float x, float y) {
    MeshBuilder& b = w.st; const float a = .80f, l = 1.40f, zb = 70.6f, zs = 72.34f, zt = 72.86f, o = .22f, zr = 73.38f; const Tint lead{150, 160, 156}, rim = mas::shade(s.copper, 1.06f), cu = s.slope; b.frame({x, y, 0});
    b.tint = lead; b.box({-a, -l, zb}, {a, l, zs}, M_COPPERDARK, 16 | 32); b.tint = mas::shade(lead, .7f); for (float e : {-1.f, 1.f}) b.box({e * a - .012f, -.012f, zb}, {e * a + .012f, .012f, zs - .08f}, M_COPPERDARK, 16 | 32); b.tint = rim; b.box({-a - .07f, -l - .07f, zs - .09f}, {a + .07f, l + .07f, zs}, M_COPPER);
    for (float e : {-1.f, 1.f}) { for (float v : {-l + .06f, -(l - .06f) / 3, (l - .06f) / 3, l - .06f}) b.box({e * (a - .06f) - .055f, v - .055f, zs}, {e * (a - .06f) + .055f, v + .055f, zt}, M_COPPER, 16 | 32); b.box({-.055f, e * (l - .06f) - .055f, zs}, {.055f, e * (l - .06f) + .055f, zt}, M_COPPER, 16 | 32); }
    b.box({-a - o, -l - o, zt}, {a + o, l + o, zt + .05f}, M_COPPER); b.box({-a - o + .03f, -l - o + .03f, zt - .05f}, {a + o - .03f, l + o - .03f, zt}, M_COPPER); b.tint = {}; b.frame({0, 0, 0}); h96::copperHip(w, rectPath(x - a, y - l, x + a, y + l), zt + .05f, o + .02f, a - .02f, zr - zt - .05f, .706f, cu);
}
static void build(World& w) {''')
open(p,'w').write(s)
