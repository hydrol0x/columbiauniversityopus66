import sys; sys.argv=['x']; sys.path.insert(0,'.')
from cam import *
def two(k1,p1,k2,p2):
    C=cams(); a,b=np.array(C[k1][:3]),np.array(C[k2][:3]); u=ray(C[k1],[p1])[0]; v=ray(C[k2],[p2])[0]; u/=np.linalg.norm(u); v/=np.linalg.norm(v)
    s=np.linalg.lstsq(np.c_[u,-v],b-a,rcond=None)[0]; p,q=a+u*s[0],b+v*s[1]; return np.round((p+q)/2,3),round(float(np.linalg.norm(p-q)),3)
def pl(k,uv,ax,val): return np.round(onplane(cams()[k],np.array(uv,float),ax,val),3)
