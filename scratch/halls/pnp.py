"""pnp.py: refine a drone camera with clicked points; functions solve(view, pts3d, px) -> cam; onplane(cam, ax, val, uv)"""
import sys,json,numpy as np
from scipy.optimize import least_squares
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F, video_match as v
F.size(3840,2160)
def proj(P,c): B=v.basis(c[3],c[4],c[6]); f=v.focal(c[5]); q=(np.asarray(P,float)-c[:3])@B.T; return np.stack([1920+f*q[:,0]/q[:,2],1080+f*q[:,1]/q[:,2]],1)
def solve(view,P,px,w=(1,1,1,2,2,2,2)):
    f,s=F.view(view); c0=np.array(F.poses(f)[s][:7],float); px=np.array(px,float); w=np.array(w)
    r=least_squares(lambda d:np.concatenate([(proj(P,c0+d)-px).ravel()/6,d*w*.5]),np.zeros(7)); c=c0+r.x; print(view,'offset',r.x.round(2),'resid',np.abs(proj(P,c)-px).max(1).round(1)); return c
def on(c,ax,val,uv): B=v.basis(c[3],c[4],c[6]); fo=v.focal(c[5]); r=np.array([(uv[0]-1920)/fo,(uv[1]-1080)/fo,1])@B; t=(val-c['xyz'.index(ax)])/r['xyz'.index(ax)]; return (np.array(c[:3])+r*t).round(2)
