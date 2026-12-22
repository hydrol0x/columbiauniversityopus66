import re
p='src/b_low.cpp'; s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(a[:90],s.count(a)); s=s.replace(a,b)
R('const float h = .50f, r = 17.25f - h, c = 10.2f - .2f, e = 9.97f - .2f, dd = 14.85f - h, q = 15.2f - h; const Path I = inset(C, -.16f), E{{','const float r = 17.25f, c = 10.2f, e = 9.97f, dd = 14.85f, q = 15.2f; const Path I = inset(C, -.16f), E0{{')
i=s.index('E0{{{-c, -r}'); j=s.index('true};',i)+6; s=s[:j].rstrip(';')+', E = inset(E0, .95f);'+s[j:]
R('{.50f, 1.96f}, {-.30f, 1.90f}}, zw, L, T);','{.50f, 1.96f}, {-.30f, 1.90f}, {-.30f, 1.70f}}, zw, L, T);')
R("        for (int k = 0; k < N; k++) { float t0 = float(k) / N, t1 = std::min(1.f, (k + 1.5f) / N)","        { std::vector<vec2> p; for (int k = 0; k <= 14; k++) { vec3 a = at(k / 14.f, 0, -.012f); p.push_back({std::max(a.x, 0.f), a.z}); } m.tint = {150, 150, 150}; m.lathe(p, 84, {0, 0, 0}, L); }      // the bed below, dark in the joints\n        for (int k = 0; k < N; k++) { float t0 = float(k) / N, t1 = std::min(1.f, (k + 1.5f) / N)")
open(p,'w').write(s)
