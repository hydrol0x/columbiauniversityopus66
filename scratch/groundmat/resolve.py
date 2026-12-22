import re
H=re.compile(r"<<<<<<< ours\n(.*?)\|\|\|\|\|\|\| base\n(.*?)=======\n(.*?)>>>>>>> theirs\n",re.S)
def rep(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:90]); return s.replace(a,b)
def res(p,fs):
    s=open(p).read(); hs=H.findall(s); assert len(hs)==len(fs),(p,len(hs)); it=iter(zip(hs,fs))
    def f(m): h,g=next(it); return g(h[0],h[1],h[2])
    s=H.sub(f,s); assert '<<<<<<<' not in s and '>>>>>>>' not in s; open(p,'w').write(s)
res('src/world.h',[lambda o,b,t: rep(t,"M_LITROOM, M_COUNT","M_LITROOM, M_HEDGE, M_BURLAP, M_COUNT"),
  lambda o,b,t: rep(o,"extern const float kDepth[N_LAYERS];","extern const float kDepth[N_LAYERS]; extern const float kBond[N_LAYERS][2];")])
def mats(o,b,t):
    O=o.split('\n'); T=t.split('\n'); r=[T[0]]
    g=re.search(r"\{M_HERRINGBONE.*",O[1]).group(0); r.append(re.sub(r"\{M_HERRINGBONE.*",lambda m:g,T[1]))
    a=re.search(r"\{M_ASPHALT.*?\}, \{M_SIDEWALK.*?\}",O[2]).group(0); r.append(re.sub(r"\{M_ASPHALT.*?\}, \{M_SIDEWALK.*?\}",lambda m:a,T[2]))
    return '\n'.join(r+[O[3],O[4],T[5]])+'\n'
def der(o,b,t):
    O=o.split('\n'); T=t.split('\n'); i=O[2].index(" /* HEDGE */"); hb=O[2][i+1:]
    return '\n'.join([O[0],O[1],rep(O[2][:i],"{M_LIMESTONE, 2.8f, .9f","{M_LIMESTONE, 1.6f, .9f"),T[3],"    "+hb])+'\n'
res('src/world.cpp',[mats,der,
  lambda o,b,t: "const float kDepth[N_LAYERS] = {.009f, .009f, .009f, .010f, .0f, .0f, .0f, .011f, .010f, .006f, .0f, .0f, .010f, .014f, .024f, .008f, .018f, .055f, .026f, .014f, .0f, .045f, .014f, .0f, .0f, .0f, .042f};\n"+rep('\n'.join(t.split('\n')[1:]),"kBond[M_LAYERS][2]","kBond[N_LAYERS][2]"),
  lambda o,b,t: o.split('\n')[0]+'\n'+t.split('\n')[1]+'\n'])
res('src/render.cpp',[lambda o,b,t: rep(rep(t,"LITROOM=%d;","LITROOM=%d,HERRING=%d,HEXP=%d,PAVERM=%d,ASPH=%d,WALKM=%d,BURLAP=%d;"),"M_LITROOM);","M_LITROOM, M_HERRINGBONE, M_HEX, M_PAVER, M_ASPHALT, M_SIDEWALK, M_BURLAP);")])
def lawn(o,b,t):
    o=rep(o,"vec3 dorm = mix(","bool deck = vP.z > 48.5 && vP.x > 118. && vP.x < 205.; vec3 dorm = deck ? vec3(.61, .82, .35) : mix(")
    return rep(o,"* (1. - SEASON)); } }","* (deck ? 0. : 1. - SEASON)); } }")
res('shaders/gbuffer.frag',[lambda o,b,t: o+'\n'.join(t.split('\n')[1:]), lambda o,b,t: o+t, lawn])
res('src/trees.cpp',[lambda o,b,t:o, lambda o,b,t:o, lambda o,b,t: rep(o,"0, 0, {b, b, b}, g.range(s0, s1) * sz","0, 0, {uint8_t(p.z > 48.5f && p.x > 118 && p.x < 205 ? b * .7f : b), b, b}, g.range(s0, s1) * sz"), lambda o,b,t: t.split('\n')[0]+'\n'+o])
