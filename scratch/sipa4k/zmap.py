# zmap.py CX CY R STEP: heights and materials seen from straight above
import sys,os,re,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F, video_match as v
cx,cy,R,st=map(float,sys.argv[1:5]); F.size(1000,1000); v.FOV,v.K1,v.K2=55.5,0,0; c=[cx,cy,float(sys.argv[5]) if len(sys.argv)>5 else 90,90,-89.9,30,0]
e=v.Engine('/tmp/zm%d'%os.getpid(),tex=256,frames=1); r=e.shot('s',c,'overcast'); e.close()
en=re.search(r'enum[^{]*\{([^}]*M_COUNT)',open('src/world.h').read(),re.S); en=re.sub(r'//[^\n]*','',en.group(1)); en=[x.strip()[2:6] for x in en.split(',') if x.strip()]
H,W=r.z.shape; V,U=np.mgrid[0:H,0:W]; P=v.unproject(np.stack([U.ravel(),V.ravel()],1).astype(float),r.z.ravel(),c); I=r.id[...,0].ravel()
from scipy.spatial import cKDTree
T=cKDTree(P[:,:2]); xs=np.arange(cx-R,cx+R+.01,st); print('y\\x  '+' '.join('%9.1f'%x for x in xs))
for y in np.arange(cy+R,cy-R-.01,-st): d,i=T.query(np.c_[xs,np.full(len(xs),y)]); print('%6.1f '%y+' '.join('%5.2f%4s'%(P[k,2],en[I[k]]) for k in i))
