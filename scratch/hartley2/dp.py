# world point of preview pixel (640 units) from pv_/SEC.dep with the pose of PJ
import numpy as np,os,ray as R
def wp(sec,u,v):
    d=np.fromfile(f'pv_/{sec}.dep',np.float32); n=int((d.size*9/16)**.5+.5); d=d.reshape(n,-1); k=d.shape[1]/640
    c=R.P[sec]; z=d[int(v*k),int(u*k)]; F=180/np.tan(np.radians(c[5])/2); x=np.array([(u-320)/F,(v-180)/F,1])*z   # preview is undistorted
    return np.array(c[:3])+x@R.basis(c[3],c[4],c[6])
