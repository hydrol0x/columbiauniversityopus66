# cor.py "view U V [h]" ... : point of a table top (h above the ground)
import sys
from gp import *
G2=np.load('gz.npy'); g=lambda x,y: float(G2[int(np.clip(round(y+245),0,G2.shape[0]-1)),int(np.clip(round(x+130),0,G2.shape[1]-1))])
def top(q,U,V,h=.745):
    z=None
    for _ in range(8):
        o,d=ray(q,U,V)
        if z is None: z=g(*np.array(F.cam(*F.view(q))[:2]))+h
        p=o+d*(z-o[2])/d[2]; z=g(p[0],p[1])+h
    return np.round(p[:2],2)
for a in sys.argv[1:]:
    q,U,V,*h=a.split(); print(a,top(q,float(U),float(V),*(float(x) for x in h)))
