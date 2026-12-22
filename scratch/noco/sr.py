# sharper still from many video frames: align neighbours to a reference by homography, average upsampled, unsharp
import sys,cv2,numpy as np,subprocess; cv2.setNumThreads(1)
V='/mnt/user-data/uploads/628b29af-b16c-4952-9b55-f7d5546a920e/columbiatour.mp4'
def frames(t0,t1):
    p=subprocess.run(['ffmpeg','-v','error','-ss',str(t0),'-t',str(t1-t0),'-i',V,'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout; return np.frombuffer(p,np.uint8).reshape(-1,360,640,3)
def sr(t,dt,out,k=4,box=None,step=1):
    A=frames(t-dt,t+dt)[::step]; r=len(A)//2; ref=A[r]; g=lambda i:cv2.createCLAHE(2.,(8,8)).apply(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY)); up=lambda i:cv2.resize(i,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
    sift=cv2.SIFT_create(6000,contrastThreshold=.01); m=np.zeros((360,640),np.uint8); b=box or (0,0,640,360); m[b[1]:b[3],b[0]:b[2]]=255; M2=cv2.resize(m,(1280,720)); kr,dr=sift.detectAndCompute(up(g(ref)),M2); acc=np.zeros((360*k,640*k,3),np.float64); W=np.zeros((360*k,640*k,1)); S=np.diag([k/2,k/2,1.]); n=0
    base=cv2.resize(ref,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC).astype(np.float64)
    for j,a in enumerate(A):
        if j==r: H=np.eye(3)
        else:
            ka,da=sift.detectAndCompute(up(g(a)),None); mt=cv2.BFMatcher().knnMatch(dr,da,k=2); mt=[p for p,q in mt if p.distance<.75*q.distance]
            if len(mt)<30: continue
            H,inl=cv2.findHomography(np.float32([ka[p.trainIdx].pt for p in mt]),np.float32([kr[p.queryIdx].pt for p in mt]),cv2.RANSAC,1.2)
            if H is None or inl.sum()<30: continue
        w=cv2.warpPerspective(up(a),S@H,(640*k,360*k),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT).astype(np.float64); v=(w.sum(-1,keepdims=True)>0); d=np.abs(cv2.GaussianBlur(w-base,(0,0),k)).mean(-1,keepdims=True); v=v*np.exp(-(d/14)**2); s=cv2.Laplacian(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY),cv2.CV_64F).var(); acc+=w*v*s; W+=v*s; n+=1
    im=acc/np.maximum(W,1e-6); bl=cv2.GaussianBlur(im,(0,0),k*.9); im=np.clip(im+1.1*(im-bl),0,255).astype(np.uint8); print(out,n,'of',len(A)); cv2.imwrite(out,im); return im
if __name__=='__main__':
    a=sys.argv; sr(float(a[1]),float(a[2]),a[3],int(a[4]) if len(a)>4 else 4,tuple(map(int,a[5].split(','))) if len(a)>5 else None)
