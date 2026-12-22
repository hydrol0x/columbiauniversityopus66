import numpy as np, sys
from ba import *
p=np.load('ba.npy'); q,C=split(p); CAM=dict(zip('AB',C)); ZJ=48.65
def m(k,plane,u,v,off=0):
    """plane E (coordinate = y - Y0, i.e. distance north from the SE corner), S (x - X1, negative west), C (centre wall), R; off = metres the feature stands in front of the plane"""
    c=CAM[k]
    pl={'E':('x',X1+off),'S':('y',Y0-off),'C':('y',Y0+q[1]-off)}.get(plane,plane)
    z,pt=zof(c,u,v,pl,q); return round(float(pt[1]-Y0 if plane=='E' else pt[0]-X1 if plane in 'SC' else 0),2), round(float(z+ZJ),2)
if __name__=='__main__':
    for a in sys.argv[2:]:
        t=a.split(','); print(a, m(sys.argv[1][0],sys.argv[1][1],float(t[0]),float(t[1]),float(t[2]) if len(t)>2 else 0))
