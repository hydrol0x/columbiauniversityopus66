"""rect.py OUT SEC U0 V0 [W H PPM] [FULLDIR]: flatten the wall seen at pixel (U0,V0) of a solved frame: W x H metres round that point, film over ours"""
import sys,os,json,math,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a0587d1262d757e37'; sys.path.insert(0,R+'/tools'); import video_match as v
K=json.load(open(S+'poses_pool.json')); 
def rect(sec,u0,v0,W=6.,H=4.,ppm=100,full=S+'full/'):
    k=K[str(sec)]; n=np.load(full+f'{sec:04d}.npz'); z=n['z']/50.; ids=n['id'][...,0].astype(int)-1 if n['id'].ndim==3 else n['id'].astype(int)-1
    yy,xx=np.mgrid[0:360,0:640]; P=v.unproject(np.stack([xx.ravel()+.5,yy.ravel()+.5],1).astype(float),z.ravel().astype(float),k).reshape(360,640,3); q=P[max(0,v0-9):v0+10,max(0,u0-9):u0+10].reshape(-1,3); zz=z[max(0,v0-9):v0+10,max(0,u0-9):u0+10].ravel(); q=q[(zz>0)&(ids[max(0,v0-9):v0+10,max(0,u0-9):u0+10].ravel()==ids[v0,u0])]; c=np.median(q,0); _,sv,vt=np.linalg.svd(q-q.mean(0),full_matrices=False); nr=vt[2]
    if abs(nr[2])<.5: nr[2]=0; nr/=np.linalg.norm(nr); up=np.array([0,0,1.])
    else: nr=np.array([0,0,1.]); up=np.array([math.cos(k[3]),math.sin(k[3]),0])
    d=np.array(k[:3])-c; nr=nr if nr@d>0 else -nr; rt=np.cross(up,nr); w,h=int(W*ppm),int(H*ppm); gx=(np.arange(w)+.5-w/2)/ppm; gy=(np.arange(h)+.5-h/2)/ppm
    G=c+gx[None,:,None]*rt-gy[:,None,None]*up; r=v.project(G.reshape(-1,3),k); uv=r[0] if isinstance(r,tuple) else r; mp=(uv.reshape(h,w,2)-.5).astype(np.float32); i=cv2.imread(full+f'{sec:04d}.png'); a,b=[cv2.remap(x,mp[...,0],mp[...,1],cv2.INTER_CUBIC) for x in (i[:,:640],i[:,640:])]; print(sec,'centre',c.round(2),'normal',nr.round(2),'mm/px',round(np.linalg.norm(d)/v.focal(k[5])*1000,1),'mat',ids[v0,u0]); return a,b,c
if __name__=='__main__':
    a=sys.argv; f=a[8] if len(a)>8 else S+'full/'; A,B,c=rect(int(a[2]),int(a[3]),int(a[4]),*(float(x) for x in a[5:7]),float(a[7]) if len(a)>7 else 100,full=f); g=lambda x:np.clip(x*(125/np.median(x[x>12])),0,255).astype(np.uint8); cv2.imwrite(a[1],np.vstack([g(A),g(B)]))
