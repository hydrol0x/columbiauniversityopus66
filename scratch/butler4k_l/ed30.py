P='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a56a5d1cf919fb7a4/'
f=P+'src/b_butler.cpp'; s=open(f).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('q.m.box({xd - XP, y1 - .012f, 59.36f}','q.m.box({xd - XP, y1 - .012f, 59.325f}')
r('Tint ink{122, 112, 100}','Tint ink{150, 140, 128}',2); r('PI, {132, 124, 116}); m.tint = ink;','PI, {196, 186, 176}); m.tint = ink;')
r('PI / 2, {138, 132, 128}','PI / 2, {186, 178, 170}',2)
r('{214, 204, 192}); else { w.put(k ? "butler_seal"','{255, 250, 244}); else { w.put(k ? "butler_seal"')
r('Fr q(w, g, T); for (int k = -7; k <= 7; k++) { const float x = X(k), a = std::max','Fr q(w, g, {176, 168, 160}); for (int k = -1; k <= 1; k++) q.m.quad({X(k) - .92f, .085f, 49.08f}, {X(k) + .92f, .085f, 49.08f}, {X(k) + .92f, .085f, 50.54f}, {X(k) - .92f, .085f, 50.54f}, L); q.m.tint = T; for (int k = -7; k <= 7; k++) { const float x = X(k), a = std::max')
r('return vec3{1 - .80f * q, 1 - .78f * q, 1 - .76f * q}; }); };','return vec3{1 - .38f * q, 1 - .37f * q, 1 - .36f * q}; }); };')
s=s.replace('{236, 190, 174}','{196, 168, 156}')
r('PI, 1.27f, .635f, {84, 60, 52}','PI, 1.27f, .635f, {74, 55, 49}')
open(f,'w').write(s)
f=P+'shaders/facade.glsl'; s=open(f).read(); r('emit *= mix(.12, 2.6, sat((LAMPS - .0132) * 1500.)); }','emit *= mix(vec3(.46, .34, .32), vec3(2.6), sat((LAMPS - .0132) * 1500.)); }'); open(f,'w').write(s)
