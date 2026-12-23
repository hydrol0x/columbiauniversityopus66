import re
def ed(p,reps):
    s=open(p).read()
    for a,b in reps:
        assert s.count(a)==1,(p,s.count(a),a[:110]); s=s.replace(a,b)
    open(p,'w').write(s)
ed('src/b_tourday.cpp',[("tz = std::pow(std::sin(t), .62f)","tz = std::pow(std::max(0.f, std::sin(t)), .62f)")])
ed('src/world.cpp',[("/* HEDGE */ {Mat(L_HEDGE), .9f, 1, 0, 1, 1, 1, 1, 6}","/* HEDGE */ {Mat(L_HEDGE), .9f, 1.25f, 0, 1, 2.8f, 2.2f, 2.8f, 6}"),("{M_IVY, 1.5f, 1, 0, 1.f, 2.4f, 1.9f, 2.2f, 7}","{M_IVY, 1.5f, 1, 0, 1.f, 3.85f, 2.75f, 4.6f, 7}"),("{M_LAWN, 1.7f, 1, 0, 1, 1.05f, 1.08f, 1.3f, 7}","{M_LAWN, 1.7f, 1, 0, 1, 1.22f, 1.25f, 1.45f, 7}")])
s=open('src/world.cpp').read(); m=re.search(r"\{M_HEX, 1\.4245f, ([^}]*)\}",s); print(m.group(0)); v=[x.strip() for x in m.group(1).split(',')]; print(v)
for k,q in zip((3,4,5),(.84,.80,.71)): v[k]=('%.3g'%(float(v[k].rstrip('f'))*q)).lstrip('0')+'f'
s=s.replace(m.group(0),"{M_HEX, 1.4245f, "+", ".join(v)+"}"); print("->",", ".join(v)); open('src/world.cpp','w').write(s)
ed('shaders/gbuffer.frag',[("mix(vec3(1.22, 1.20, .60), vec3(1.84, 1.38, .88)","mix(vec3(1.26, 1.20, .57), vec3(1.88, 1.38, .84)")])
ed('src/trees.cpp',[(".ex[2] = 130; }",".ex[2] = 200; }"),("float sz = l ? .23f : .16f, a = g.gauss() * .5f + k * PI;","float sz = l ? .19f : .125f, a = g.gauss() * .5f + k * PI;"),("int c = int(L * 44);","int c = int(L * 52);")])
