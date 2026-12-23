import sys;sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/riverside/scripts')
from ov import *
L={n:layer(n) for n in ('sidewalk','roadbed','median','openpark','boardwalk','retaining','railstruct','openother','pavedge')}
C=dict(sidewalk=(255,120,0),roadbed=(60,60,255),median=(0,200,0),openpark=(0,120,60),boardwalk=(255,0,255),retaining=(0,255,255),railstruct=(255,255,0),openother=(200,200,255),pavedge=(0,140,255))
for k,(a,b) in enumerate([(-700,-350),(-350,0),(0,350),(350,700)]):
    v=V(-660,a,-290,b,3.2,50)
    for n in ('sidewalk','roadbed','median','boardwalk','openother'):
        for g,p in L[n]:
            if g.intersects(box(-660,a,-290,b)): v.fill(g,C[n],.4)
    for n in ('openpark','retaining','railstruct','pavedge'):
        for g,p in L[n]:
            if g.intersects(box(-660,a,-290,b)): v.line(g,C[n],2 if n=='retaining' else 1)
    v.save(f'riverside/tmp/p{k}.jpg')
