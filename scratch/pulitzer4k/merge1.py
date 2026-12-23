import re
def rd(p): return open(p).read()
def wr(p,s): open(p,'w').write(s)
def hunks(s,f):
    out=[];i=0;n=0
    pat=re.compile(r'<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> origin/main\n',re.S)
    def r(m):
        nonlocal n; n+=1; return f(n,m.group(1),m.group(2))
    return pat.sub(r,s)
s=rd('src/b_furnald.cpp'); s=hunks(s,lambda n,a,b:a+b); wr('src/b_furnald.cpp',s)
s=rd('tools/blender/letters.py'); s=hunks(s,lambda n,a,b:b+''.join(l+'\n' for l in a.split('\n') if 'txt_pz_founded' in l or 'txt_fu_tablet' in l or 'txt_pz_corner' in l)); wr('tools/blender/letters.py',s)
s=rd('shaders/facade.glsl')
def fg(n,a,b):
    if n==1: return b.replace('if (coat == 14 || coat == 15) c =','if (coat == 14 || coat == 15 || coat == 16) c =').replace('else if (coat == 17 || coat == 18) c =','else if (coat == 13 || coat == 17 || coat == 18) c =')
    return b.replace('if (coat > 13 && coat < 20) alb = coat == 15','if (coat > 12 && coat < 20) alb = coat == 13 || coat == 16 ? vec3(.066, .096, .100) : coat == 15').replace('// 15, 18: clear old panes (Low Library)','// 15, 18: clear old panes (Low Library); 13, 16: a dark room, a drawn blind behind old greenish panes (Pulitzer, Furnald)')
s=hunks(s,fg); wr('shaders/facade.glsl',s)
s=rd('src/b_pulitzer.cpp')
def pz(n,a,b):
    if n==1: return '#include "ashlar.h"\n#include "campus.h"\n#include "lettering.h"\n'
    if n==2:
        i=b.index('    fixedProto(w, "pz_door"'); j=a.index('    fixedProto(w, "pz_door"'); return b[:i]+a[j:]
    if n==3: return b
    if n==4: return a.replace('M_SIDEWALK','M_SLAB')
    if n==5: return a
    if n==6: return b
s=hunks(s,pz); wr('src/b_pulitzer.cpp',s)
