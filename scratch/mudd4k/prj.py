import sys,math; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/mudd4k')
from tri2 import *
# pixel of a world point, by search on the ray function
def px(sec,P,c):
    import numpy as np
    o,_=ray('tour',sec,(1920,1080),c); d=np.array(P)-o; d=d/np.linalg.norm(d)
    u=np.array([1920.,1080.])
    for _ in range(12):
        f=lambda q:ray('tour',sec,tuple(q),c)[1]/np.linalg.norm(ray('tour',sec,tuple(q),c)[1])-d
        e=f(u); J=np.stack([(f(u+np.array([4.,0]))-e)/4,(f(u+np.array([0,4.]))-e)/4],1); u=u-np.linalg.lstsq(J,e,rcond=None)[0]
    return np.round(u/3,0)
for s in (330,334):
    P=film.poses('tour')[str(s)]
    for n,p in (('Mudd SW foot',(37.05,173.4,46.3)),('Mudd SW top',(37.05,173.4,86.7)),('Mudd SE top',(112.3,173.4,86.7)),('Mudd tower top',(63,173.4,103.2)),('Fairchild S W corner top',(52,140,70)),('Fairchild x74',(74,140,70))): print(s,n,px(s,p,P))
