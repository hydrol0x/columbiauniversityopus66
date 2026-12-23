"""rect.py LIST [film]: walls seen square on at given planes (uses video_match renders). LIST: 'view VIEW' then 'OUT x y ux uy length z0 height mm [st]' (origin, direction along the wall)
each OUT.jpg: film above, ours below (only film with the word film)"""
import sys,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F
def el(im,c,o,u,L,H,mm):
    o=np.array(o,float); u=np.array([u[0],u[1],0],float); u/=np.linalg.norm(u); n,m=int(L/mm),int(H/mm); gx,gy=np.meshgrid(np.arange(n)*mm,(m-np.arange(m))*mm)
    P=o+gx[...,None]*u+gy[...,None]*np.array([0,0,1.]); q=F.v.project(P.reshape(-1,3),c)[0].reshape(m,n,2).astype(np.float32); return cv2.remap(im,q[...,0],q[...,1],cv2.INTER_LINEAR)
def grid(im,mm,s0,z0,H,st):
    h,w=im.shape[:2]
    k=np.ceil(s0/st)*st
    while (k-s0)/mm<w: x=int((k-s0)/mm); cv2.line(im,(x,0),(x,12),(0,255,255),2); cv2.putText(im,'%g'%k,(x+3,14),0,.5,(0,255,255),1); k+=st
    k=np.ceil(z0/.5)*.5
    while k<z0+H: y=h-int((k-z0)/mm); cv2.line(im,(0,y),(12,y),(0,255,255),2); cv2.putText(im,'%.1f'%k,(14,y),0,.45,(0,255,255),1); k+=.5
    return im
only=len(sys.argv)>2; im=[]
for l in open(sys.argv[1]):
    a=l.split()
    if not a: continue
    if a[0]=='view':
        f,s=F.view(a[1]); c=F.cam(f,s); im=[F.film(f,s)]
        if not only: im.append(F.shot(f,s,3840,2160).rgb)
        continue
    x,y,ux,uy,L,z0,H,mm=map(float,a[1:9]); s0=float(a[9]) if len(a)>9 else 0; mm/=1000
    cv2.imwrite(a[0],np.vstack([grid(el(i,c,(x,y,z0),(ux,uy),L,H,mm),mm,s0,z0,H,1) for i in im]),[1,90])
