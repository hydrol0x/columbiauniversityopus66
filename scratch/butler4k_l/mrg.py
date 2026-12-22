import re,subprocess
def split(t): return re.split(r'<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> origin/main\n',t,flags=re.S)
p='assets/models/sculpture_index.txt'; a=split(open(p).read()); open(p,'w').write(a[0]+a[1]+a[2]+a[3])
p='src/b_butler.cpp'; a=split(open(p).read()); assert len(a)==4,len(a); open(p,'w').write(a[0]+a[1]+a[3])
p='src/area_lettering.cpp'; a=split(open(p).read()); assert len(a)==4
m=a[1]; old='low = grime({232, 226, 232}, .80f), lowf = grime({232, 226, 232}, .58f)'; assert old in m
open(p,'w').write(a[0]+m.replace(old,'low = {224, 219, 218}, lowf = grime({232, 226, 226}, .70f)')+a[3])
p='shaders/facade.glsl'; a=split(open(p).read()); assert len(a)==7,len(a)
t1=a[2].replace('vec3(.37, .50, .60) * INTERIOR * .30','vec3(.50, .52, .50) * INTERIOR * .46'); assert t1!=a[2]
mine=[l for l in a[4].split('\n') if 'reading room' in l]; assert len(mine)==1
open(p,'w').write(a[0]+t1+a[3]+a[5]+mine[0]+'\n'+a[6])
p='src/b_butler_terrace.cpp'; L=open(p).read().split('\n'); i=[k for k,l in enumerate(L) if l.startswith('void yew(World')][0]; j=i
while L[j]!='}': j+=1
del L[i:j+1]; t='\n'.join(L)
k=t.index('MeshBuilder& m = w.st; yew(w);'); e=t.index('\n',k); t=t[:k]+'MeshBuilder& m = w.st; plant(w, "yewcone", 32.5f, -209.3f, 1.28f, 4.3f); plant(w, "yewcone", -32.9f, -209.3f, 1.05f, 3.5f);'+t[e:]
k=t.index('for (auto q : {vec3{41.4f, 4.1f, .42f}'); e=t.index('\n',k); t=t[:k]+'plant(w, "rhodo", 41.6f, -225.78f + s * 4.75f, .98f, s < 0 ? 1.65f : 1.15f, {208, 216, 204}); plant(w, "yew", 40.6f, -225.78f + s * 5.8f, .65f, s < 0 ? 1.45f : 1.0f, {215, 220, 212}); }'+t[e:]
open(p,'w').write(t)
