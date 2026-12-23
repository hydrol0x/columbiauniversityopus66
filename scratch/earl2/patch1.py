import re
p='src/b_earl.cpp'; s=open(p).read()
def rep(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(c,a[:90]); s=s.replace(a,b)
rep('''// Congress views of 1903 (south-east) and 1907 (Broadway) and checked on stills of the December 2021 film.''','''// Congress views of 1903 (south-east) and 1907 (Broadway) and checked on stills of the December 2021 film. Corners, bays, windows and the
// fire stair were measured again from photographs and drone frames whose cameras were solved together (2026).''')
rep('const float A = 6.36f, E = 17.82f, W = -12.57f, X1 = 9.03f, X2 = 7.04f, B = 8.35f, PV = 5.15f, BP = 8.60f, AN = 5.16f, D = .15f, RD = .10f;      // arms, their ends, the cut corners, the pavilions, the antae and how far they stand out, depth of the recesses between the piers',
'''const float A = 6.22f, E = 17.52f, EP = 17.82f, W = -12.57f, X1 = 8.55f, X2 = 6.62f, X3 = 8.05f, Y3 = 6.60f, S2 = .40f, B = 8.40f, PV = 5.08f, BP = 8.60f, AN = 5.16f, D = .15f, RD = .11f;      // arms, their ends (EP: the plane the porch is set out from), the corners between the arms: a strip beside the pavilion to X2, a short return S2, the cut face to X3, Y3 and a strip to X1; the pavilions, the antae and how far they stand out, depth of the recesses between the piers''')
rep('BLIND{116, 150, 136}, GS{232, 234, 230};','GS{232, 234, 230}, ASH{206, 199, 184};'); rep('pale weathered copper of the dome, blinds, granite of the steps','pale weathered copper of the dome, granite of the steps, limestone of ledge and base, grey with dirt')
rep('BK{232, 211, 212}, BKD{206, 186, 188}, ','BK{255, 255, 255}, ')
# bays
a=s.index('struct Bay {'); b=s.index('typedef std::vector<vec2> Line;')
s=s[:a]+'''struct Bay { vec2 p; float ra, rb, hw; bool up; float bas; int kind; float sill = 0, lint = 0, tab = 0; };      // middle of the window on the wall, from there to the two ends of the recess (towards the smaller and the larger x or y), half width of the window, glazed above, half width of the basement window, 1 campus door 2 Broadway door 3 arm 4 cut corner; half lengths of sill, lintel (0: from pier to pier) and tablet
std::vector<Bay> bays() {
    std::vector<Bay> r{{{EP + D, 0}, 1.40f, 1.40f, .80f, true, 0, 1, 0, 0, .82f}, {{W - D, 0}, 1.22f, 1.22f, .82f, false, 0, 2, 0, 0, .84f}};
    for (float s : {-1.f, 1.f}) { r.push_back({{EP + D, s * 3.20f}, 1.13f, 1.13f, .82f, true, 0, 0, 0, 0, .84f}); r.push_back({{W - D, s * 3.16f}, 1.0f, 1.0f, .56f, false, .47f, 0, 0, 0, .58f});
        r.push_back({{14.95f, s * A}, 1.62f, 1.59f, .56f, true, .52f, 3, .80f, .90f, .69f}); r.push_back({{10.86f, s * A}, 1.62f, 1.59f, .56f, true, .53f, 3, .80f, .90f, .69f}); r.push_back({{-10.45f, s * A}, 1.19f, 1.67f, .56f, true, .52f, 3, .80f, .90f, .69f});
        for (float x : {-1.f, 1.f}) r.push_back({{x * (X2 + X3) / 2, s * (B - S2 + Y3) / 2}, 9, 9, .57f, false, .52f, 4, .68f, .77f, .58f});
        for (float x : {-3.15f, 0.f, 3.15f}) r.push_back({{x, s * BP}, x ? .98f : 1.24f, x ? .98f : 1.24f, x ? .56f : .82f, true, .54f, 0, 0, 0, x ? .59f : .80f}); }
    return r;
}
'''+s[b:]
a=s.index('Line plan(bool antae'); b=s.index('Line shift(')
s=s[:a]+'''Line corner(bool gableEnd = false) { (void)gableEnd; return {{X2, -B}, {X2, S2 - B}, {X3, -Y3}, {X1, -Y3}, {X1, -A}}; }      // south-east corner between pavilion and arm
Line plan(bool antae, bool porch) { Line a, c = corner(); if (antae) a = {{W - D, -AN}, {W, -AN}}; a.push_back({W, -A}); for (size_t k = c.size(); k-- > 0;) a.push_back({-c[k].x, c[k].y}); for (vec2 q : Line{{-PV, -B}, {-PV, -BP}, {PV, -BP}, {PV, -B}}) a.push_back(q); for (vec2 q : c) a.push_back(q); a.push_back({E, -A}); if (porch) { a.push_back({E, -PY}); a.push_back({PX, -PY}); } else if (antae) for (vec2 q : Line{{E, -AN}, {17.745f, -AN}, {17.745f, -4.93f}, {EP + D, -4.93f}}) a.push_back(q); return mirror(a); }
'''+s[b:]
a=s.index('Line octagon(float d = 0)'); b=s.index('struct Kit {')
s=s[:a]+'''Line octagon(float d = 0) { Line c = corner(), a; c.pop_back(); for (size_t k = c.size(); k-- > 0;) a.push_back({-c[k].x, c[k].y}); for (vec2 q : c) a.push_back(q); return shift(mirror(a), d); }      // the attic stands on the same corners
'''+s[b:]
s=s.replace('Line corner(bool gableEnd = false) { (void)gableEnd; return','Line corner() { return')
rep('if (b.v[i].mat == L || b.v[i].mat == M_GRANITE)','if (b.v[i].mat == L || b.v[i].mat == M_GRANITE || b.v[i].mat == M_GRANITE_PALE)')
open(p,'w').write(s)
