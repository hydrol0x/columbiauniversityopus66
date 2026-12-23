import re,sys
sys.argv=['x']; src=open('/tmp/claude-0/s/948675706019/scratchpad/plants2/res.py').read().split("def sh(h,a,b,c)")[0]; exec(src)
def rv(h,a,b,c):
    if h==1: return rp(c,'put("rv_planter", 158.6f, -72.6f);','put("rv_planter", 151.9f, -60.15f, 0); put("rv_planter", 152.1f, -69.5f, 0);')
    k=c.index('for (vec2 q : {vec2{163.4f'); return a[:a.index('for (vec2 q : {vec2{163.4f')]+c[k:]
res('src/area_revson.cpp',rv)
res('src/area_shrubs.cpp',lambda h,a,b,c:a)
def uc(h,a,b,c):
    if h==1:
        L=c.split('\n'); O=a.split('\n'); L[0]=rp(L[0],'place(w, "uc_planter", q.x, q.y, q.z);','place(w, "uc_planter", q.x, q.y, q.z), vase(w, q.x, q.y, w.groundZ(q.x, q.y) + .82f, .85f, 2.0f);')
        i=[k for k,l in enumerate(L) if 'uc_planterlow' in l]; j=[k for k,l in enumerate(O) if 'uc_planterlow' in l]; assert len(i)==1==len(j); L[i[0]]=O[j[0]]; return '\n'.join(L)
    if h==2: return None
    return c
res('src/area_uppercampus.cpp',uc)
def pz(h,a,b,c):
    if h==1:
        L=c.split('\n'); assert len(L)==3; k=L[1].index(' m.tint = {118, 98, 90};'); return L[0]+'\n'+L[1][:k]+' m.tint = {}; };'
    return rp(c,'-137.80f)}, .03f * x);','-137.80f)}, .03f * x), vase(w, x, -137.80f, w.groundZ(x, -137.80f) + .66f, .68f, 1.55f);')
res('src/b_pulitzer.cpp',pz)
res('src/campus.h',lambda h,a,b,c:a+'\n'+c)
def cv(h,a,b,c):
    if h==1: return c+'\n'+a
    return rp(c,'y < -208 &&','y < -218.5f &&')
res('src/cover.cpp',cv)
res('src/trees.cpp',lambda h,a,b,c: rp(c,'makeConifer(w);','coniferProtos(w);'))
res('src/world.cpp',lambda h,a,b,c: a+'\n'+c.split('\n',1)[1])
def ly(h,a,b,c):
    if h==1: return rp(a,'(-24.6, 147, 4.3, "arbor"), (-23, 160.5, 5.9, "holly")','(-24.1, 147.5, 3.4, "arbor"), (-20.7, 147.7, 3.0, "arbor")')
    return c
res('tools/campus_layout.py',ly)
