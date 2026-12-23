import sys; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools')
import cv2,numpy as np,video_match as vm
S='/tmp/claude-0/s/948675706019/scratchpad'
def und(sec):   # undistorted 1280x720 (upsampled)
    im=cv2.imread(f'{S}/all/f_{sec//2+1:04d}.jpg'); u=cv2.resize(im,(1280,720),interpolation=cv2.INTER_CUBIC)
    W,H=1280,720; f=2*vm.focal(vm.FOV); y,x=np.mgrid[0:H,0:W].astype(np.float32); p=np.stack([(x-W/2+.5)/f,(y-H/2+.5)/f],-1); q=vm.distort(p,vm.K1)*f
    return cv2.remap(u,(q[...,0]+W/2-.5).astype(np.float32),(q[...,1]+H/2-.5).astype(np.float32),cv2.INTER_CUBIC)
def grid(u,x0=0,y0=0,k=1,step=50):
    u=u.copy(); h,w=u.shape[:2]
    for gx in range((x0//step+1)*step,x0+int(w/k),step):
        X=int((gx-x0)*k); cv2.line(u,(X,0),(X,h),(0,255,255) if gx%(step*2)==0 else (0,160,160),1); cv2.putText(u,str(gx),(X+1,10),0,.38,(0,0,255),1)
    for gy in range((y0//step+1)*step,y0+int(h/k),step):
        Y=int((gy-y0)*k); cv2.line(u,(0,Y),(w,Y),(0,255,255) if gy%(step*2)==0 else (0,160,160),1); cv2.putText(u,str(gy),(1,Y-1),0,.38,(0,0,255),1)
    return u
if __name__=='__main__':
    out=sys.argv[1]; s=int(sys.argv[2]); a=[float(v) for v in sys.argv[3:]]
    u=und(s)
    if len(a)>=4:
        x0,y0,x1,y1=map(int,a[:4]); k=a[4] if len(a)>4 else 1; st=int(a[5]) if len(a)>5 else 50; u=cv2.resize(u[y0:y1,x0:x1],None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC); u=grid(u,x0,y0,k,st)
    else: u=grid(u)
    cv2.imwrite(out,u,[1,92])
