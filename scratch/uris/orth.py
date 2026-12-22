# rectify a sharpened still onto a wall plane, with poses from poses_mine.json
import sys,json,os,cv2,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/hamilton'); sys.path.insert(0,'/home/user/columbiauniversityopus66/tools')
import video_match as v
from sr import sr
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a7cacf4941b18e8af'; S='/tmp/claude-0/s/948675706019/scratchpad'
def pose(s): return json.load(open(R+'/poses_mine.json'))[str(s)]
def srf(sec,dt=.5):
    p=f'{S}/uris/sr{sec}.png'
    if not os.path.exists(p): sr(sec,dt,p,4)
    return cv2.imread(p)
def hom(sec,im):
    f=cv2.imread(f'{S}/all/f_{sec//2+1:04d}.jpg'); A=cv2.resize(f,(1280,720),interpolation=cv2.INTER_CUBIC); B=cv2.resize(im,(1280,720),interpolation=cv2.INTER_AREA); s=cv2.SIFT_create(6000,contrastThreshold=.01); k1,d1=s.detectAndCompute(A,None); k2,d2=s.detectAndCompute(B,None); m=[p for p,q in cv2.BFMatcher().knnMatch(d1,d2,k=2) if p.distance<.8*q.distance]
    H,i=cv2.findHomography(np.float32([k1[p.queryIdx].pt for p in m])/2,np.float32([k2[p.trainIdx].pt for p in m])/2,cv2.RANSAC,1.5); print(sec,'match',len(m),int(i.sum())); return H
def ortho(sec,out,o,ux,x0,x1,z0,z1,ppm,grid=1,gam=.75,lines=True):
    im=srf(sec); H=hom(sec,im); c=pose(sec); w,h=int((x1-x0)*ppm),int((z1-z0)*ppm); j,i=np.meshgrid(np.arange(w),np.arange(h)); X=x0+(j+.5)/ppm; Z=z1-(i+.5)/ppm; P=np.stack([o[0]+ux[0]*X,o[1]+ux[1]*X,Z],-1).reshape(-1,3); uv,z=v.project(P,c,v.K1); q=np.c_[uv,np.ones(len(uv))]@H.T; q=(q[:,:2]/q[:,2:]).reshape(h,w,2); r=cv2.remap(im,(q[...,0]*4-.5).astype(np.float32),(q[...,1]*4-.5).astype(np.float32),cv2.INTER_CUBIC); r[z.reshape(h,w)<.1]=0; r=(255*(r/255.)**gam).astype(np.uint8)
    if lines:
        for g in range(int(np.ceil(x0/grid)),int(np.ceil(x1/grid))): a=int((g*grid-x0)*ppm); cv2.line(r,(a,0),(a,h),(0,255,255) if g%5==0 else (0,130,130),1); cv2.putText(r,'%g'%(g*grid),(a+2,10),0,.4,(0,255,0),1)
        for g in range(int(np.ceil(z0/grid)),int(np.ceil(z1/grid))): a=int((z1-g*grid)*ppm); cv2.line(r,(0,a),(w,a),(0,255,255) if g%5==0 else (0,130,130),1); cv2.putText(r,'%g'%(g*grid),(2,a-2),0,.4,(0,255,0),1)
    cv2.imwrite(out,r)
if __name__=='__main__':
    ortho(380,'o380a.jpg',(0,69.6),(1,0),-26,0,47,63,60); ortho(380,'o380b.jpg',(0,69.6),(1,0),0,26,47,63,60); ortho(380,'o380t.jpg',(0,84.4),(1,0),-26,26,60,87,32)
    ortho(372,'o372a.jpg',(0,69.6),(1,0),-26,0,47,63,60)
