"""col.py IMG ROW "u0 v0 u1 v1 [ru rv]"... mean colour of patch in photo half and render half (render box may be shifted)"""
import cv2,sys,numpy as np
a=cv2.imread(sys.argv[1]); r=int(sys.argv[2]); a=a[r*360:(r+1)*360]
for q in sys.argv[3:]:
    v=[int(float(x)) for x in q.split()]; u0,v0,u1,v1=v[:4]; du,dv=(v[4],v[5]) if len(v)>4 else (0,0)
    p=np.median(a[v0:v1,u0:u1].reshape(-1,3),0)[::-1]; g=np.median(a[v0+dv:v1+dv,640+u0+du:640+u1+du].reshape(-1,3),0)[::-1]; print(q,'photo',p,'render',g,'ratio lin',np.round(((p+1)/(g+1))**2.2,2))
