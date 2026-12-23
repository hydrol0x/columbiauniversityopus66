import re
def res(f,fn):
    s=open(f).read(); n=[0]
    def r(m):
        n[0]+=1; return fn(n[0],m.group(1),m.group(2)).rstrip('\n')+'\n'
    s=re.sub(r'<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> mrg\n',r,s,flags=re.S); open(f,'w').write(s); print(f,n[0])
T=lambda h,a,c:c
res('shaders/gbuffer.frag',T); res('shaders/season.glsl',T)
def se(h,a,c):
    if h==2:
        assert 'if (is("turf_leaf")) live[k]' in c; c=c.replace('if (is("turf_leaf")) live[k]','if (is("twig_shrub_")) live[k] = day < 85 || day > 318; else if (is("turf_leaf")) live[k]')
    return c
res('src/seasons.cpp',se)
def sh(h,a,c):
    if h==1:
        i=c.index('const Form D = mound(161'); k=c.index('{ Kind K = LAUREL;'); 
        return a+c[k:c.index(' K.side = {.60f',k)]+c[c.index(' K.side = {.60f',k):c.index(' Form F = mound(151',k)]+'\n       '+c[i:]
    L=c.split('\n'); 
    b=L[5]; assert 'yearOf(a)' in b
    aa=a.split('\n'); at=[l for l in aa if 'SHRUBAT' in l][0]; sz=[l for l in aa if 'const Size& s = pick' in l][0]; lf=[l for l in aa if 'auto leafy' in l][0]; en=[l for l in aa if 's.with == "leaf_shrub"' in l][0]
    sz=sz.replace('a.t, k, a.seed);','a.t, k, a.seed, s.proto.rfind("twig_", 0) == 0 ? year : 0);')
    lf=lf.replace('springKind(a)','year ? year : leafKind("red osier")'); en=en.replace('{}, k, a.seed, springKind(a))','{}, k, a.seed)')
    assert 'springKind' not in lf+en+sz
    return '\n'.join(L[:5]+[at,b,sz,lf,en])
res('src/area_shrubs.cpp',sh)
def rv(h,a,c):
    A=a.split('\n'); C=c.split('\n'); i=[k for k,l in enumerate(C) if 'Rng h(1052)' in l][0]; C[i]=[l for l in A if 'Rng h(1052)' in l][0]
    c='\n'.join(C); assert '1.22f, {255, 255, 255}' in c; return c.replace('1.22f, {255, 255, 255}','1.22f, {196, 202, 214}')
res('src/area_revson.cpp',rv)
