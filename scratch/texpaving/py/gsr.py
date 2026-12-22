"""gsr.py SEC [dt] : stack the video frames round SEC on the ground plane (homography per frame) and rectify to a top view. Writes g_SEC.jpg (top view, 1 m ticks) and returns the array."""
import sys,json,cv2,numpy as np,subprocess,math,os
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
S='/tmp/claude-0/s/948675706019/scratchpad/'; O=S+'texpaving/'; V='/mnt/user-data/uploads/628b29af-b16c-4952-9b55-f7d5546a920e/columbiatour.mp4'; cv2.setNumThreads(2)
P=json.load(open(S+'poses_pool.json')); names=None
def frames(t0,n):
    p=subprocess.run(['ffmpeg','-v','error','-ss',f'{max(t0,0):.3f}','-i',V,'-frames:v',str(n),'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout; return np.frombuffer(p,np.uint8).reshape(-1,360,640,3)
def mats():
    import re; L=[]
    for t in re.search(r'enum Mat[^{]*\{(.*?)\}',re.sub(r'//.*','',open('/home/user/columbiauniversityopus66/src/world.h').read()),re.S).group(1).split(','):
        n=t.split('=')[0].strip()
        if n and n not in('M_LAYERS','M_COUNT'): L.append(n)
    return L
M=mats()
def und(a): return v.undistort(a,v.FOV,v.K1)
def stack(sec,mat=('M_HERRINGBONE',),dt=.6,up=3):
    """returns stacked picture (undistorted frame, x up) ; uses only the ground area of the material to align"""
    ref=cv2.imread(S+f'all/f_{sec//2+1:04d}.jpg'); n=int(dt*60); A=frames(sec+.985-dt,n+1); d=[np.abs(a.astype(int)-ref).mean() for a in A]; r=int(np.argmin(d)); 
    if d[r]>6: print('ref offset',r,d[r])
    npz=np.load(S+f'full/{sec:04d}.npz'); ids=npz['id'][...,0].astype(int)-1 if npz['id'].ndim==3 else npz['id'].astype(int)-1; m=np.isin(ids,[M.index(q) for q in mat]).astype(np.uint8)*255; m=cv2.erode(m,np.ones((5,5)))
    U=[und(a) for a in A]; g=lambda i:cv2.createCLAHE(3.,(8,8)).apply(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY)); G=[g(u) for u in U]; H=[None]*len(U); H[r]=np.eye(3)
    p0=cv2.goodFeaturesToTrack(G[r],900,.004,4,mask=m)
    base=G[r]
    for step in (1,-1):
        Hc=np.eye(3)
        for j in range(r+step,len(U) if step>0 else -1,step):
            # track from the reference with the last homography as a start
            q0=cv2.perspectiveTransform(p0,Hc).astype(np.float32); q,st,_=cv2.calcOpticalFlowPyrLK(base,G[j],p0,q0.copy(),winSize=(21,21),maxLevel=2,flags=cv2.OPTFLOW_USE_INITIAL_FLOW); b,sb,_=cv2.calcOpticalFlowPyrLK(G[j],base,q,p0.copy(),winSize=(21,21),maxLevel=2,flags=cv2.OPTFLOW_USE_INITIAL_FLOW)
            ok=(st[:,0]>0)&(sb[:,0]>0)&(np.linalg.norm((b-p0)[:,0],axis=1)<.7)
            if ok.sum()<25: break
            h,inl=cv2.findHomography(p0[ok],q[ok],cv2.RANSAC,1.)
            if h is None or inl.sum()<20 or inl.mean()<.4: break
            H[j]=h; Hc=h
    k=up; Z=np.diag([k,k,1.]); acc=np.zeros((360*k,640*k,3)); W=np.zeros((360*k,640*k,1)); c=0; bs=cv2.resize(U[r],None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC).astype(float)
    for j,h in enumerate(H):
        if h is None: continue
        T=np.array([[k,0,(k-1)/2],[0,k,(k-1)/2],[0,0,1.]])@np.linalg.inv(h); w=cv2.warpPerspective(U[j],T,(640*k,360*k),flags=cv2.INTER_CUBIC).astype(float); d=np.abs(cv2.GaussianBlur(w-bs,(0,0),2*k)).mean(-1,keepdims=True); a=np.exp(-(d/10)**2)*cv2.Laplacian(G[j],cv2.CV_64F).var(); acc+=w*a; W+=a; c+=1
    im=acc/np.maximum(W,1e-6); return im,c,len(U),U[r]
def top(im,sec,up,x0,x1,y0,y1,ppm,z=None,yaw=None,cam=None):
    """top view in walk axes: x to the right of the view, y ahead; metres from the camera's foot"""
    K=list(cam or P[str(sec)]); a=math.radians(K[3] if yaw is None else yaw); h=1.6 if z is None else z; X,Y=np.meshgrid(np.arange(x0,x1,1/ppm),np.arange(y1,y0,-1/ppm)); f=np.array([math.cos(a),math.sin(a),0]); r=np.array([math.sin(a),-math.cos(a),0]); G=np.array([K[0],K[1],K[2]-h])+X.reshape(-1,1)*r+Y.reshape(-1,1)*f; uv,zz=v.project(G,K); uv[zz<.2]=-99; uv=(uv.reshape(X.shape+(2,))*up-.5).astype(np.float32); return cv2.remap(im.astype(np.float32),uv[...,0],uv[...,1],cv2.INTER_CUBIC,borderValue=(0,0,0))
def sharpen(o,s,k=1.5): b=cv2.GaussianBlur(o,(0,0),s); return np.clip(o+k*(o-b),0,255)
if __name__=='__main__':
    sec=int(sys.argv[1]); mt=tuple(sys.argv[2].split(',')) if len(sys.argv)>2 else ('M_HERRINGBONE',); dt=float(sys.argv[3]) if len(sys.argv)>3 else .6
    im,c,n,ref=stack(sec,mt,dt); print(sec,'stacked',c,'of',n); cv2.imwrite(O+f'st_{sec:04d}.png',np.clip(im,0,255).astype(np.uint8)); cv2.imwrite(O+f'st_{sec:04d}_ref.png',ref)
