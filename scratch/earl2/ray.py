# ray.py CAM plane=value u v ... : where the ray through a pixel meets x=, y= or z= (relative to Earl's centre; z absolute)
import sys,json,numpy as np
from pnp import *
j=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/earl2/cam.json')); S={'14':(4096,1856),'08':(4096,1856),'07':(4096,1856)}
def hit(k,ax,val,u,vv):
    v.W,v.H=S.get(k,(3840,2160)); c=j[k]; d=(np.array([(u-v.W/2)/v.focal(c[5]),(vv-v.H/2)/v.focal(c[5]),1.]))@v.basis(c[3],c[4],c[6]); o=np.array(c[:3])-[XC,YC,0]; i='xyz'.index(ax); t=(val-o[i])/d[i]; return o+d*t
if __name__=='__main__':
    k=sys.argv[1]
    for a in sys.argv[2:]:
        p,u,w=a.split(','); ax,val=p.split('='); print(a,np.round(hit(k,ax,float(val),float(u),float(w)),3).tolist())
