import re
def res(p,pick):
    s=open(p).read(); n=0
    def f(m):
        nonlocal n; n+=1; return pick(m.group(1),m.group(2))
    s=re.sub(r'<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> origin/main\n',f,s,flags=re.S); open(p,'w').write(s); print(p,n)
res('src/b_lerner.cpp',lambda a,b:a)
k=[0]
def se(a,b):
    k[0]+=1
    return a+b if k[0]==1 else ''
res('src/area_southeast.cpp',se)
res('src/mirror.cpp',lambda a,b:a.replace('M_BRICK_BUFF,','M_BRICK_BUFF, M_BRICK_PALE,'))
q=[0]
def wc(a,b):
    q[0]+=1
    if q[0]==1: return b+a if 0 else a+b
    return 'const float kBond[N_LAYERS][2] = {{5, 124}, {7, 222}, {11, 336}, {11, 336}, {}, {}, {}, {}, {}, {}, {}, {}, {10, 214}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {6, 128}};\n'
res('src/world.cpp',wc)
res('src/world.h',lambda a,b:a.replace('M_STACKBRICK, M_COUNT','M_STACKBRICK, M_BRICK_PALE, M_COUNT'))
res('tools/cook_walls.py',lambda a,b:b)
def gb(a,b):
    l=b.split('\n'); fine=l[0]; pal=l[1][l[1].index('if (mat == PALEBR)'):]
    return fine+'\n'+a.rstrip('\n')+'\n        '+pal+'\n'
res('shaders/gbuffer.frag',gb)
