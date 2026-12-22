import sys,re,json,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); sys.path.insert(0,'/home/user/columbiauniversityopus66/tools')
import video_match as v
P=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/poses_pool.json'))
def proj(s,X):
    cam=P[str(s)]; X=np.atleast_2d(np.array(X,float))-np.array(cam[:3]); B=v.basis(cam[3],cam[4],cam[6]); q=X@B.T
    z=q[:,2]; q=q[:,:2]/z[:,None]; r2=(q**2).sum(1); q=q*(1+v.K1*r2+v.K2*r2*r2)[:,None]; f=v.focal(v.FOV); return np.stack([q[:,0]*f+320,q[:,1]*f+180,z],1)
def blds():
    o=[]
    for l in open('/tmp/claude-0/s/948675706019/scratchpad/buildings.txt'):
        m=re.match(r'(\d+)\s+x (\S+?)\.\.(\S+)\s+y (\S+?)\.\.(\S+)\s+z (\S+?)\.\.(\S+)\s+(\d+)?(.*)',l)
        if m: o.append((int(m[1]),)+tuple(map(float,m.groups()[1:7]))+(m[8],m[9].strip()))
    return o
if __name__=='__main__':
    s=int(sys.argv[1]); u0,u1=float(sys.argv[2]),float(sys.argv[3]); vt=float(sys.argv[4]) if len(sys.argv)>4 else 999
    for b in blds():
        x0,x1,y0,y1,z0,z1=b[1:7]; c=[[x,y,z1] for x in (x0,x1) for y in (y0,y1)]; q=proj(s,c)
        if q[:,2].min()<3: continue
        if q[:,2].min()>1500: continue
        a,e=q[:,0].min(),q[:,0].max()
        if e<u0 or a>u1: continue
        if q[:,1].min()>vt: continue
        print(b[0],'u %.0f..%.0f top v %.0f..%.0f dist %.0f'%(a,e,q[:,1].min(),q[:,1].max(),q[:,2].min()),'x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f'%b[1:7],b[7],b[8])
