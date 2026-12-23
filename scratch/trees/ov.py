"""ov.py OUT DIR SEC...: outlines of the render's depth on the footage, large"""
import sys,cv2,numpy as np
B='/tmp/claude-0/s/948675706019/scratchpad/trees/'
o,d,*s=sys.argv[1:]; R=[]
for q in s:
    u=cv2.imread(B+'u/%s.png'%q); z=np.load(B+d+'/%s_z.npy'%q).astype(np.float32); z=np.where(z>0,z,5000); l=np.log(z); e=np.zeros(z.shape,np.uint8)
    e[:-1]|=(np.abs(np.diff(l,axis=0))>.03).astype(np.uint8); e[:,:-1]|=(np.abs(np.diff(l,axis=1))>.03).astype(np.uint8)
    k=cv2.resize(u,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); m=cv2.resize(e,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST)>0; k[m]=(k[m]*.45+np.array([60,60,255])*.55).astype(np.uint8); cv2.putText(k,q,(6,30),0,1,(0,255,255),2); R.append(k)
cv2.imwrite(o,np.vstack(R),[1,88])
