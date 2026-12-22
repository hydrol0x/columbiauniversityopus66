import re
def res(f, fn):
    s=open(f).read(); n=[0]
    def r(m): n[0]+=1; return fn(n[0], m.group(1), m.group(2))
    s2=re.sub(r'<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> origin/main\n', r, s, flags=re.S); open(f,'w').write(s2); print(f,n[0])
def rc(i,a,b):
    if i==1: return b.replace('loadEdges(w); rss("edges");','loadEdges(w); rss("edges"); loadCover(w); rss("ground cover");')
    return b.replace('drawGrass(pl, cam); tick','drawGrass(pl, cam); drawCover(pl, cam); tick')
res('src/render.cpp',rc)
res('src/render.h',lambda i,a,b: ''.join(a.splitlines(True)[:3])+b)
def t(i,a,b):
    if i==1: return b.replace('#include "treegrow.h"\n','#include "treegrow.h"\n#include "cover.h"\n')
    k='if (bed < 0) { bool kerb'; assert k in b
    return b.replace(k,'if (bed < 0) { if (pr[0] == "ivy_tuft" && coverKind(p.x, p.y) >= 0) continue; bool kerb')
res('src/trees.cpp',t)
def w(i,a,b):
    if i==1: return '#include "cover.h"\n'+b
    k='if (med) { m = M_ROADPAINT'; assert k in b
    return b.replace(k,'if (m0 == M_IVY && coverKind((t.a.x + t.b.x + t.c.x) / 3, (t.a.y + t.b.y + t.c.y) / 3) >= 0) { m = M_LITTER; b.tint = {168, 158, 150}; } '+k)
res('src/world.cpp',w)
s=open('src/shader_ids.inc').read().splitlines(); out=[]
[out.append(l) for l in s if not (l.startswith('ID(') and l in out)]
open('src/shader_ids.inc','w').write('\n'.join(out)+'\n')
