import sys,numpy as np,cv2
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa82c58ea578d56d0/tools')
import film as F, video_match as v
def strip(view,o,u,w,L,H,mm=.02):
    f,s=F.view(view); im=F.film(f,s); c=F.cam(f,s); o,u,w=[np.array(a,float) for a in (o,u,w)]; u/=np.linalg.norm(u); w/=np.linalg.norm(w)
    n,m=int(L/mm),int(H/mm); gx,gy=np.meshgrid(np.arange(n)*mm,np.arange(m)*mm); P=o+gx[...,None]*u+gy[...,None]*w
    k=F.v.K1,F.v.K2; q=F.v.project(P.reshape(-1,3),c); q=q[0] if isinstance(q,tuple) else q; q=np.asarray(q).reshape(m,n,-1)[...,:2].astype(np.float32)
    return cv2.remap(im,q[...,0],q[...,1],cv2.INTER_LINEAR)
def pitch(im,mm=.02,lo=.3,hi=1.1):
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(float).mean(0); g=g-cv2.GaussianBlur(g[None],(0,0),.6/mm)[0]; N=len(g); r=[(g[:N-l]*g[l:]).mean()/(g*g).mean() for l in range(int(lo/mm),int(hi/mm))]; i=int(np.argmax(r)); return (i+int(lo/mm))*mm, r[i], [round(x,2) for x in r[::3]]
if __name__=='__main__':
    # west slope: up direction (9.72,0,4.6)
    for vw,y0 in (('drone2:202',-60),('drone2:204',-50),('drone2:204',-40)):
        im=strip(vw,(-117.5,y0+16,67.27),(0,-1,0),(9.72,0,4.6),16,1.2); cv2.imwrite(S+'masonry/lew/s_%s_%d.jpg'%(vw[-3:],-y0),im); print(vw,y0,pitch(im))
    im=strip('drone2:204',(-103,-17,67.24),(-1,0,0),(0,-10.4,4.6),9,1); cv2.imwrite(S+'masonry/lew/s_n.jpg',im); print('north',pitch(im))
    im=strip('drone1:172',(-100,-38,67.27),(0,1,0),(-9.72,0,4.6),18,1.2); print('172 e',pitch(im))
