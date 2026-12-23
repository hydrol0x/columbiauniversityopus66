# gray.py: rays of the photographs on to the ground of the lidar; world coordinates
import sys,numpy as np
sys.argv=[sys.argv[0]]+sys.argv[1:]
from pnp import *; import json
j=json.load(open('cam.json')); P=np.load('../earl2_private/pts.npy'); 
P=P[:,:3]; 
def gz(x,y,r=1.2):
    q=P[(abs(P[:,0]-x)<r)&(abs(P[:,1]-y)<r)]; return float(np.percentile(q[:,2],4)) if len(q)>3 else np.nan
def g(k,u,vv):
    v.W,v.H=(4096,1856); c=j[k]; d=(np.array([(u-v.W/2)/v.focal(c[5]),(vv-v.H/2)/v.focal(c[5]),1.]))@v.basis(c[3],c[4],c[6]); o=np.array(c[:3]); pr=None
    for t in np.arange(3,90,.25):
        p=o+d*t/np.linalg.norm(d); z=gz(p[0],p[1])
        if not np.isnan(z) and p[2]<=z: return [round(float(q),2) for q in p]
    return None
if __name__=='__main__':
    print('pts',P.min(0),P.max(0))
    for a in sys.argv[2:]: u,w=map(float,a.split(',')[:2]); print(a.split(',')[-1],g(sys.argv[1],u,w))
