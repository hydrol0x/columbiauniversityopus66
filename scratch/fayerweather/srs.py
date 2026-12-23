# small-crop super resolution: srs.py T dt x0 y0 x1 y1 k out
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/hamilton'); from sr import frames
import cv2,numpy as np; cv2.setNumThreads(1)
def srs(t,dt,box,k,out):
    A=frames(t-dt,t+dt); r=int(round(dt*30)) ; r=min(r,len(A)-1); x0,y0,x1,y1=box; m=24; X0,Y0,X1,Y1=max(0,x0-m),max(0,y0-m),min(640,x1+m),min(360,y1+m)
    ref=A[r][Y0:Y1,X0:X1]; up=lambda i,f=2:cv2.resize(i,None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC); g=lambda i:cv2.createCLAHE(2.,(4,4)).apply(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY)); s=cv2.SIFT_create(2500,contrastThreshold=.008)
    kr,dr=s.detectAndCompute(up(g(ref)),None); H0,W0=ref.shape[:2]; base=up(ref,k).astype(np.float32); acc=np.zeros_like(base); W=np.zeros(base.shape[:2]+(1,),np.float32); n=0; S2=np.diag([k/2,k/2,1.]) if hasattr(k,'__float__') else None
    for j,a in enumerate(A):
        if j==r: H=np.eye(3); src=ref; off=(X0,Y0)
        else:
            src=a[max(0,Y0-60):Y1+60,max(0,X0-60):X1+60]; ka,da=s.detectAndCompute(up(g(src)),None)
            if da is None: continue
            mt=[p for p,q in cv2.BFMatcher().knnMatch(dr,da,k=2) if p.distance<.75*q.distance]
            if len(mt)<25: continue
            H,inl=cv2.findHomography(np.float32([ka[p.trainIdx].pt for p in mt]),np.float32([kr[p.queryIdx].pt for p in mt]),cv2.RANSAC,1.5)
            if H is None or inl.sum()<20: continue
        w=cv2.warpPerspective(up(src),S2@H,(W0*k,H0*k),flags=cv2.INTER_CUBIC).astype(np.float32); v=(w.sum(-1,keepdims=True)>0).astype(np.float32); d=np.abs(cv2.GaussianBlur(w-base,(0,0),k)).mean(-1,keepdims=True); L=cv2.Laplacian(cv2.cvtColor(src,cv2.COLOR_BGR2GRAY),cv2.CV_64F).var(); v=v*np.exp(-(d/14)**2)*L; acc+=w*v; W+=v; n+=1
    im=acc/np.maximum(W,1e-6); bl=cv2.GaussianBlur(im,(0,0),k*.8); im=np.clip(im+1.3*(im-bl),0,255).astype(np.uint8); im=im[(y0-Y0)*k:(y1-Y0)*k,(x0-X0)*k:(x1-X0)*k]; cv2.imwrite(out,im); print(out,n,len(A),im.shape)
if __name__=='__main__': a=sys.argv; srs(float(a[1]),float(a[2]),tuple(map(int,a[3:7])),int(a[7]),a[8])
