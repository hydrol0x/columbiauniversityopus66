# fsr.py K "SEC x0 y0 x1 y1 name [dt]" ... fast joined still of a small box. SEC as in the frame files (video time = SEC + 1)
import sys,cv2,numpy as np,subprocess; cv2.setNumThreads(1)
V='/mnt/user-data/uploads/628b29af-b16c-4952-9b55-f7d5546a920e/columbiatour.mp4'; D='/tmp/claude-0/s/948675706019/scratchpad/posts/'
def frames(t0,t1): p=subprocess.run(['ffmpeg','-v','error','-ss',str(t0),'-t',str(t1-t0),'-i',V,'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout; return np.frombuffer(p,np.uint8).reshape(-1,360,640,3)
def go(sec,box,name,k,dt=.3):
    t=sec+.985; A=frames(t-dt,t+dt); f=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(sec)//2+1)) if sec%2==0 else None
    r=int(np.abs(A.astype(np.int16)-f).mean((1,2,3)).argmin()) if f is not None else len(A)//2; ref=A[r]; x0,y0,x1,y1=box; W,H=(x1-x0)*k,(y1-y0)*k; m=60; X0,Y0,X1,Y1=max(0,x0-m),max(0,y0-m),min(640,x1+m),min(360,y1+m)
    g=lambda i:cv2.createCLAHE(2.,(8,8)).apply(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY)); up=lambda i:cv2.resize(i,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); sift=cv2.SIFT_create(3000,contrastThreshold=.01); msk=np.zeros((720,1280),np.uint8); msk[Y0*2:Y1*2,X0*2:X1*2]=255; kr,dr=sift.detectAndCompute(up(g(ref)),msk)
    S=np.array([[k,0,-x0*k],[0,k,-y0*k],[0,0,1.]]); base=cv2.warpPerspective(ref,S,(W,H),flags=cv2.INTER_CUBIC).astype(np.float64); acc=np.zeros((H,W,3)); w8=np.zeros((H,W,1)); n=0; gr=g(ref); tb=gr[y0:y1,x0:x1]
    for j,a in enumerate(A):
        if abs(j-r)>int(dt*30): continue
        Hm=np.eye(3)
        if j!=r:
            ka,da=sift.detectAndCompute(up(g(a)),msk)
            if da is None or len(ka)<12: continue
            mt=[p for p,q in cv2.BFMatcher().knnMatch(dr,da,k=2) if p.distance<.75*q.distance]
            if len(mt)<10: continue
            M,inl=cv2.estimateAffinePartial2D(np.float32([ka[p.trainIdx].pt for p in mt])/2,np.float32([kr[p.queryIdx].pt for p in mt])/2,method=cv2.RANSAC,ransacReprojThreshold=1.5)
            if M is None: continue
            Hm=np.vstack([M,[0,0,1]])
            try:                       # refine on the box itself, so that a near post lines up although the background slides behind it
                Wm=(np.linalg.inv(Hm)@np.array([[1,0,x0],[0,1,y0],[0,0,1.]]))[:2].astype(np.float32); cc,Wm=cv2.findTransformECC(tb,g(a),Wm,cv2.MOTION_AFFINE,(3,40,1e-4),None,3); Hm=np.linalg.inv(np.vstack([Wm.astype(float),[0,0,1]])@np.array([[1,0,-x0],[0,1,-y0],[0,0,1.]]))
            except cv2.error: continue
        w=cv2.warpPerspective(a,S@Hm,(W,H),flags=cv2.INTER_CUBIC).astype(np.float64); d=np.abs(cv2.GaussianBlur(w-base,(0,0),k*.8)).mean(-1,keepdims=True); v=(w.sum(-1,keepdims=True)>0)*np.exp(-(d/12)**2); acc+=w*v; w8+=v; n+=1
    im=acc/np.maximum(w8,1e-6); bl=cv2.GaussianBlur(im,(0,0),k*.8); im=np.clip(im+1.2*(im-bl),0,255).astype(np.uint8); cv2.imwrite(D+'sr_%s.png'%name,im); print(name,n,'of',len(A),flush=True)
if __name__=='__main__':
    for a in sys.argv[2:]:
        v=a.split(); go(float(v[0]),tuple(map(int,v[1:5])),v[5],int(sys.argv[1]),float(v[6]) if len(v)>6 else .3)
