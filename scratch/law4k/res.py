import re,subprocess
def blocks(p,fn):
    s=open(p).read(); n=[0]
    def f(m): n[0]+=1; return fn(n[0],m.group(1),m.group(2))
    s=re.sub(r'<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> origin/main\n',f,s,flags=re.S); open(p,'w').write(s); print(p,n[0])
def rev(i,a,b):
    if i==1:
        k='P(148.6f, -61.4f, 154, -57, "sett");'; assert b.count(k)==1
        return b.replace(k,k+' P(154, -61.4f, 162, -57, "sett"); P(154, -71.2f, 162, -61.4f, "tanpaver");')
    k='P(157, -89.6f, 208.6f, -80, "tanpaver");'; assert b.count(k)==1
    return b.replace(k,'P(148.5f, -89.7f, 208.7f, -77.4f, nullptr); P(191.0f, -77.5f, 208.7f, -67.4f, nullptr);      // the Law School and its wing on 116th Street')
blocks('src/area_revson.cpp',rev)
s=open('src/area_revson.cpp').read(); k='V(Wx, S), V(148.7f, S), V(148.7f, -77.2f)});'; assert s.count(k)==1; s=s.replace(k,'V(Wx, S), V(148.4f, S)});'); open('src/area_revson.cpp','w').write(s)
def wor(i,a,b):
    k='      /* walls of its own: b_eastcampus.cpp */'; assert b.count(k)==1
    return b.replace(k,' if (a.z > 47.9f && a.x > 148.4f && a.x < 208.9f && a.y > -90.2f && a.y < -28.7f && (a.x > 208.4f || a.y < -67)) continue;      /* walls of their own: b_eastcampus.cpp, b_law.cpp */')
blocks('src/world.cpp',wor)
blocks('tests/walks.txt',lambda i,a,b:a+b)
s=subprocess.check_output(['git','show','HEAD:src/b_law.cpp'],text=True)
s=s.replace('G{"law_lit", 16}','G{"law_lit", 19}')
i=s.index('#include "world.h"') if '#include "world.h"' in s else s.index('#include'); s=s[:i]+'#include "railkit.h"\n'+s[i:]
a=s.index("    m.tint = {58, 50, 50}; for (float y : {cy - ha + .06f"); b=s.index("    off(m);\n    // canopy")
s=s[:a]+'''    { rk::Rail r; r.m = M_SASH; r.t = {58, 50, 50}; r.top = rk::bar(.03f, .045f); r.mid = rk::bar(.025f, .04f); r.post = rk::bar(.045f, .04f); r.mids = {.18f}; r.foot = 0; r.bend = .02f; r.ends = false; for (float y : {cy - ha + .06f, cy - .85f, cy + ha - .06f}) { const float xe = xs + 7 * tr; const vec3 a{xs - .30f, y, z1}, b{xs + .02f, y, z1 + .02f}, c{xe - .1f, y, FL}, d{xe + .55f, y, FL}; const float L = length(c - b); rk::rail(w, {a, b, c, d}, r, {.32f + L * .12f, .32f + L * .5f, .32f + L * .88f}); m.frame({0, 0, 0}); m.tint = r.t; m.box({a.x - .03f, y - .075f, z1}, {a.x + .03f, y + .075f, z1 + .92f}, M_SASH, 16); m.box({d.x - .03f, y - .075f, FL}, {d.x + .03f, y + .075f, FL + .92f}, M_SASH, 16); } }
'''+s[b:]
open('src/b_law.cpp','w').write(s)
