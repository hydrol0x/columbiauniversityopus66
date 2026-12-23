import re,subprocess
T='/tmp/claude-0/s/948675706019/scratchpad/railings/mg/'; M='\x01'
def js(s): return s.replace(M+'\n','')
def res(p,ch):
    s=open(T+p.replace('/','_')+'.c').read(); i=[0]
    def f(m):
        c=ch[i[0]]; i[0]+=1; o,b,t=m.group(1),m.group(2),m.group(3)
        return o if c=='o' else t if c=='t' else o+t if c=='ot' else t+o if c=='to' else c
    s=re.sub(r'^<<<<<<< OURS\n(.*?)^\|\|\|\|\|\|\| BASE\n(.*?)^=======\n(.*?)^>>>>>>> THEIRS\n',f,s,flags=re.S|re.M); assert i[0]==len(ch),(p,i[0]); return js(s)
def w(p,s): open(p,'w').write(s); subprocess.run(['git','add',p])
def theirs(p): return subprocess.run(['git','show','origin/main:'+p],capture_output=True).stdout.decode()
for p in ('src/b_furnald.cpp','src/b_hamilton.cpp','src/b_hartley.cpp','src/b_philosophy.cpp','src/b_pulitzer.cpp'): w(p,res(p,['ot']))
w('src/b_low.cpp',res('src/b_low.cpp',['ot']))
w('src/area_chapelcourt_grounds.cpp',res('src/area_chapelcourt_grounds.cpp',['#include "campus.h"\n#include "railkit.h"\n']))
w('src/area_uppercampus.cpp',res('src/area_uppercampus.cpp',['#include "railkit.h"\n#include "lettering.h"\n']))
G='{\x01\n'
w('src/area_revson.cpp',res('src/area_revson.cpp',['V(97.72f, N, 45.70f), V(98.87f, N, 45.72f), V(115.93f, N, 48.46f), V(116.7f, N)}, 1.02f, true); rail(w, {V(116.82f, N), V(149.2f, N), V(149.2f, -14.45f), V(156.8f, -14.45f)}','V(97.72f, -16.80f, 45.70f), V(98.87f, -16.80f, 45.72f), V(115.93f, -16.80f, 48.46f), V(116.7f, -16.80f)}, 1.02f, true); rail(w, {V(116.82f, -16.80f), V(Wx, -16.80f), V(Wx, -65.45f), V(116.6f, -65.45f), V(110.6f, -65.45f, 45.75f)}']))
s=res('src/area_southeast.cpp',['ot','t','o','o','o','o']); w('src/area_southeast.cpp',s)
w('src/props.cpp',res('src/props.cpp',['']))
w('tools/campus_layout.py',res('tools/campus_layout.py',['t','t','t']))
w('tools/cook_world.py',res('tools/cook_world.py',["F = dict(stairs=[], walls=C.WALLS, hedges=C.HEDGES, points=C.P, conifers=C.CONIFERS, trees=[], street=[], names=[])\nF[\"edging\"] = C.EDGING                       # strips, kerbs and brick bands between surfaces, see src/area_edging.cpp\n"]))
for p in ('src/area_lowplaza.cpp','src/b_dodge.cpp','src/gate.cpp','src/b_butler.cpp'): w(p,theirs(p))
