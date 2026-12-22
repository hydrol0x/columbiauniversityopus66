# undistorted frame crop, upscaled, with a pixel grid in 640x360 undistorted coordinates
import sys,cv2,numpy as np
W,H=640,360; f=H/2/np.tan(np.radians(55.5)/2); K1,K2=-.08,.01
def und(img,k=4):
    y,x=np.mgrid[0:H*k,0:W*k].astype(np.float32); p=np.stack([((x+.5)/k-W/2)/f,((y+.5)/k-H/2)/f],-1); r2=(p**2).sum(-1,keepdims=True); q=p*(1+K1*r2+K2*r2*r2)*f
    return cv2.remap(img,(q[...,0]+W/2-.5).astype(np.float32),(q[...,1]+H/2-.5).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
def crop(s,x0,y0,x1,y1,k,out,step=10,gam=1.0):
    im=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/all/f_%04d.jpg'%(int(s)//2+1)); u=und(im,k)[int(y0*k):int(y1*k),int(x0*k):int(x1*k)].copy()
    if gam!=1: u=(255*(u/255.)**gam).astype(np.uint8)
    for g in range(int(np.ceil(x0/step))*step,int(x1),step): X=int((g-x0)*k); cv2.line(u,(X,0),(X,u.shape[0]),(0,255,255) if g%50==0 else (0,130,130),1); cv2.putText(u,str(g),(X+2,10),0,.38,(0,255,0),1)
    for g in range(int(np.ceil(y0/step))*step,int(y1),step): Y=int((g-y0)*k); cv2.line(u,(0,Y),(u.shape[1],Y),(0,255,255) if g%50==0 else (0,130,130),1); cv2.putText(u,str(g),(2,Y-2),0,.38,(0,255,0),1)
    cv2.imwrite(out,u)
if __name__=='__main__': a=sys.argv; crop(a[1],*map(float,a[2:6]),int(a[6]),a[7],int(a[8]) if len(a)>8 else 10,float(a[9]) if len(a)>9 else 1)
