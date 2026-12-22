# ortho(sec, srfile, out, x0,x1,z0,z1, ppm, plane): rectify a sharpened still onto a wall plane. poses from ba.json, undistorted pixel frame.
import sys,json,cv2,numpy as np; sys.path.insert(0,'.')
from ba import basis,F
import gr
def undsr(p,k=4):
    im=cv2.imread(p); W,H,f=gr.W,gr.H,gr.f; ks=im.shape[1]/W; y,x=np.mgrid[0:H*k,0:W*k].astype(np.float32); q=np.stack([((x+.5)/k-W/2)/f,((y+.5)/k-H/2)/f],-1); r2=(q**2).sum(-1,keepdims=True); q=q*(1+gr.K1*r2+gr.K2*r2*r2)*f
    return cv2.remap(im,((q[...,0]+W/2)*ks-.5).astype(np.float32),((q[...,1]+H/2)*ks-.5).astype(np.float32),cv2.INTER_CUBIC)
def hom(a,b,ka=4,kb=4):
    s=cv2.SIFT_create(6000,contrastThreshold=.01); A=cv2.resize(a,(1280,720),interpolation=cv2.INTER_AREA); B=cv2.resize(b,(1280,720),interpolation=cv2.INTER_AREA); k1,d1=s.detectAndCompute(cv2.cvtColor(A,6),None); k2,d2=s.detectAndCompute(cv2.cvtColor(B,6),None); m=[p for p,q in cv2.BFMatcher().knnMatch(d1,d2,k=2) if p.distance<.8*q.distance]
    H,i=cv2.findHomography(np.float32([k1[p.queryIdx].pt for p in m])/2,np.float32([k2[p.trainIdx].pt for p in m])/2,cv2.RANSAC,1.5); print('match',len(m),int(i.sum())); return H       # a px -> b px, 640 units
def ortho(sr,H,pose,out,o,ux,x0,x1,z0,z1,ppm,grid=1,gam=.8,k=4):
    # o: world xy at x=0; ux: unit along wall (to the right seen from outside)
    w,h=int((x1-x0)*ppm),int((z1-z0)*ppm); j,i=np.meshgrid(np.arange(w),np.arange(h)); X=x0+(j+.5)/ppm; Z=z1-(i+.5)/ppm; P=np.stack([o[0]+ux[0]*X,o[1]+ux[1]*X,Z],-1); B=basis(*pose[3:]); d=(P-np.array(pose[:3]))@B.T; uv=np.stack([F*d[...,0]/d[...,2]+320,F*d[...,1]/d[...,2]+180,np.ones_like(X)],-1); q=uv@np.linalg.inv(H).T; q=q[...,:2]/q[...,2:]; im=cv2.remap(sr,(q[...,0]*k-.5).astype(np.float32),(q[...,1]*k-.5).astype(np.float32),cv2.INTER_CUBIC); im[d[...,2]<.1]=0; im=(255*(im/255.)**gam).astype(np.uint8)
    for g in range(int(np.ceil(x0/grid)),int(np.ceil(x1/grid))): a=int((g*grid-x0)*ppm); cv2.line(im,(a,0),(a,h),(0,255,255) if g%5==0 else (0,150,150),1); cv2.putText(im,'%g'%(g*grid),(a+2,10),0,.4,(0,255,0),1)
    for g in range(int(np.ceil(z0/grid)),int(np.ceil(z1/grid))): a=int((z1-g*grid)*ppm); cv2.line(im,(0,a),(w,a),(0,255,255) if g%5==0 else (0,150,150),1); cv2.putText(im,'%g'%(g*grid),(2,a-2),0,.4,(0,255,0),1)
    cv2.imwrite(out,im)
def frame(sec): return gr.und(cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(sec)//2+1)),4)
def pose(sec): return json.load(open('ba.json'))['cams'][str(sec)]
