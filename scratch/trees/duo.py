"""3D course of a limb from two frames: for points along the line in one, the best-meeting points along the line in the other (monotone)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/trees')
from geo import *
import numpy as np
def dens(c,n=60):
    c=np.array(c,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]; t=np.linspace(0,s[-1],n); return np.c_[np.interp(t,s,c[:,0]),np.interp(t,s,c[:,1])]
def duo(s1,c1,s2,c2,n=60,show=True,free=True):
    a=dens(c1,n); b=dens(c2,n); A=[ray(s1,*p) for p in a]; B=[ray(s2,*p) for p in b]
    P=np.zeros((n,n,3)); D=np.zeros((n,n))
    for i in range(n):
        for j in range(n):
            o1,d1=A[i][-2:]; o2,d2=B[j][-2:]; w=o1-o2; d12=d1@d2; den=1-d12*d12; t=(d12*(d2@w)-(d1@w))/den; u=((d2@w)-d12*(d1@w))/den; p,q=o1+t*d1,o2+u*d2; P[i,j]=(p+q)/2; D[i,j]=np.linalg.norm(p-q)+(5 if t<0 or u<0 else 0)
    C=np.full((n,n),1e9); F=np.zeros((n,n),int); C[0,:]=D[0]+(0 if free else 1)*np.arange(n)*.02
    if not free: C[0,1:]+=.05*np.arange(1,n)
    for i in range(1,n):
        for j in range(n):
            lo=max(0,j-4); k=lo+int(np.argmin(C[i-1,lo:j+1]+.01*abs(j-np.arange(lo,j+1)-1))); C[i,j]=C[i-1,k]+D[i,j]; F[i,j]=k
    j=int(np.argmin(C[-1])); path=[j]
    for i in range(n-1,0,-1): j=F[i,j]; path.append(j)
    path=path[::-1]; X=np.array([P[i,j] for i,j in enumerate(path)]); r=np.array([D[i,j] for i,j in enumerate(path)])
    if show: print(s1,s2,'mean gap %.2f max %.2f'%(r.mean(),r.max()),'second line used',b[path[0]].round(),b[path[-1]].round())
    return X,r,path
