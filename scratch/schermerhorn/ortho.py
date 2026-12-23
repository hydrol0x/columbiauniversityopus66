import sys; sys.path.insert(0,'.')
import numpy as np, cv2
from cal import pj
def ortho(plate,cam,axis,plane,a0,a1,z0,z1,k,out,zf=None,flip=False,step=1):
    im=cv2.imread(plate); zf=cam_zf if zf is None else zf
    W=int((a1-a0)*k);H=int((z1-z0)*k); a=np.linspace(a0,a1,W); z=np.linspace(z1,z0,H); A,Z=np.meshgrid(a,z)
    X=np.stack([A.ravel(),np.full(A.size,plane),Z.ravel()+zf],1) if axis=='y' else np.stack([np.full(A.size,plane),A.ravel(),Z.ravel()+zf],1)
    q=pj(cam.p,X); m=q.reshape(H,W,2).astype(np.float32); r=cv2.remap(im,m[...,0],m[...,1],cv2.INTER_AREA if False else cv2.INTER_LINEAR)
    if flip: r=r[:,::-1].copy()
    for t in np.arange(np.ceil(a0/step)*step,a1,step):
        x=int((t-a0)*k); x=W-1-x if flip else x; cv2.line(r,(x,0),(x,H),(255,160,80),1); cv2.putText(r,f'{t:g}',(x+2,10),0,.35,(0,255,255),1)
    for t in np.arange(np.ceil(z0/step)*step,z1,step):
        y=int((z1-t)*k); cv2.line(r,(0,y),(W,y),(255,160,80),1); cv2.putText(r,f'{t:g}',(2,y-2),0,.35,(0,255,255),1)
    cv2.imwrite(out,r)
cam_zf=47.60
if __name__=='__main__':
    from calB import Bc; from calA import *
    import calA; A=[v for v in vars(calA).values() if isinstance(v,calA.Cam)][0]
    ortho('ref/4a11091u.png',Bc,'y',73.98,56,68,-1.6,11,70,'oW1.jpg'); ortho('ref/4a11091u.png',Bc,'y',73.98,56,73.2,10,21,70,'oW2.jpg')
    ortho('ref/4a11091u.png',Bc,'y',76.22,71,80,-1.6,20.6,62,'oL.jpg')
    ortho('ref/4a11091u.png',Bc,'y',75.90,79,94.6,-1.6,11.5,70,'oC1.jpg'); ortho('ref/4a11091u.png',Bc,'y',75.90,79,94.6,10,24.6,70,'oC2.jpg')
    ortho('ref/4a09117u.png',A,'x',55.64,73.5,99,-1.6,24.5,55,'oWest.jpg',flip=True)
