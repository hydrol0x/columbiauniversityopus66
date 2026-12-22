# residual of the current terrain on roads and pavements against lidar ground
import sys,json,struct,numpy as np,shapely
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad2a2e1538358379f'
sys.path.insert(0,W+'/tools')
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
def grid(p):
    d=open(p,'rb').read(); x0,y0,st,nx,ny=struct.unpack('<fffii',d[:20]); return x0,y0,st,np.frombuffer(d,np.float32,nx*ny,20).reshape(ny,nx)
def ground(p):
    d=open(p,'rb').read(); o=4; n=struct.unpack('<i',d[:4])[0]; out={}
    for i in range(n):
        L=d[o]; s=d[o+1:o+1+L].decode(); o+=1+L; k=struct.unpack('<i',d[o:o+4])[0]; o+=4
        out[s]=np.frombuffer(d,np.float32,k*9,o).reshape(-1,3,3); o+=k*36
    return out
P=np.load('../furnald/gnd.npy')
def surf_z(G,names,Q):
    """height of drawn triangles under points Q (nan where none), via STRtree"""
    T=np.concatenate([G[n] for n in names if len(G[n])]); pol=shapely.polygons(shapely.linearrings(np.concatenate([T[:,:,:2],T[:,:1,:2]],1).astype(float)))
    tr=shapely.STRtree(pol); ip,it=tr.query(shapely.points(Q[:,:2].astype(float)),predicate='intersects')
    a,b,c=T[it,0].astype(float),T[it,1].astype(float),T[it,2].astype(float); q=Q[ip]; den=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1])
    u=((q[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(q[:,1]-a[:,1]))/den; v=((b[:,0]-a[:,0])*(q[:,1]-a[:,1])-(q[:,0]-a[:,0])*(b[:,1]-a[:,1]))/den
    z=np.full(len(Q),np.nan); ok=abs(den)>1e-7; z[ip[ok]]=(a[:,2]+u*(b[:,2]-a[:,2])+v*(c[:,2]-a[:,2]))[ok]; return z
STREETS={'Broadway':(-172,-119,-480,420),'Amsterdam':(118.5,150,-480,420),'Claremont':(-262,-236,-100,420),'Riverside Dr':(-345,-300,-480,420),
 'W 113th':(-420,260,-352,-322),'W 114th':(-420,260,-282,-262),'W 116th W':(-420,-165,-118,-92),'W 116th E':(150,260,-118,-92),'W 119th W':(-240,-165,95,130),'W 120th':(-420,260,184,212),'W 121st':(-420,260,262,292),'W 122nd':(-420,260,345,372)}
if __name__=='__main__':
    rng=np.random.default_rng(1); G=ground(sys.argv[1]); Q=P[rng.random(len(P))<.35]
    for nm in (['road','paint','crosswalk','median'],['sidewalk']):
        z=surf_z(G,nm,Q); m=np.isfinite(z); e=z[m]-Q[m,2]; q=Q[m]
        print(nm[0],'points',m.sum(),'median %.3f  mean|e| %.3f  rms %.3f  p5 %.3f p95 %.3f  max95.. |e|>.25: %.1f%%'%(np.median(e),abs(e).mean(),np.sqrt((e**2).mean()),*np.percentile(e,[5,95]),100*(abs(e)>.25).mean()))
        for k,(x0,x1,y0,y1) in STREETS.items():
            w=(q[:,0]>x0)&(q[:,0]<x1)&(q[:,1]>y0)&(q[:,1]<y1)
            if w.sum()>30: print('   %-12s n %6d  median %+.3f  mean|e| %.3f  p5 %+.2f p95 %+.2f  |e|>.25 %.1f%%'%(k,w.sum(),np.median(e[w]),abs(e[w]).mean(),*np.percentile(e[w],[5,95]),100*(abs(e[w])>.25).mean()))
