# plan.py OUT X0 Y0 X1 Y1 Z PXM GRID SEC...: the film laid on the level Z seen from above, north up, one panel per second
import sys,cv2,numpy as np; from g4 import *
def warp(s,x0,y0,x1,y1,z,k,tag='film',far=30):
    im=cv2.imread(f'k4/tour_{s}_{tag}.jpg'); c=PT[str(s)]; W,H=int((x1-x0)*k),int((y1-y0)*k); X,Y=np.meshgrid(x0+(np.arange(W)+.5)/k,y1-(np.arange(H)+.5)/k); z=z(X,Y) if callable(z) else z+0*X
    q=np.stack([X-c[0],Y-c[1],z-c[2]],-1)@v.basis(c[3],c[4],c[6]).T; d=q[...,2]; u=np.where(d>.3,q[...,0]/np.maximum(d,.3)*F4+1920,-9).astype('f4'); w=np.where(d>.3,q[...,1]/np.maximum(d,.3)*F4+1080,-9).astype('f4'); u[d>far]=-9
    return cv2.remap(im,u,w,cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderValue=(30,30,30))
if __name__=='__main__':
    a=sys.argv; x0,y0,x1,y1,z,k,g=map(float,a[2:9]); R=[]
    for s in a[9:]:
        t='film'
        if ':' in s: s,t=s.split(':')
        o=warp(s,x0,y0,x1,y1,z,k,t); cv2.putText(o,s+' '+t,(6,18),0,.6,(0,255,255),2)
        if g>0:
            for x in np.arange(np.ceil(x0/g)*g,x1,g): u=int((x-x0)*k); cv2.line(o,(u,0),(u,8),(0,255,255),1); cv2.putText(o,f'{x:.0f}',(u+2,o.shape[0]-4),0,.4,(0,255,255),1)
            for y in np.arange(np.ceil(y0/g)*g,y1,g): w=int((y1-y)*k); cv2.line(o,(0,w),(8,w),(0,255,255),1); cv2.putText(o,f'{y:.0f}',(10,w+4),0,.4,(0,255,255),1)
        R.append(o); R.append(np.full((4,o.shape[1],3),255,'u1'))
    cv2.imwrite(a[1],np.vstack(R),[1,92]); print(R[0].shape)
