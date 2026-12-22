import numpy as np
from scipy.ndimage import uniform_filter,label
A=np.load('riverside/raw/pts.npy',mmap_mode='r');H=np.load('riverside/raw/hag.npy',mmap_mode='r');P=[]
for a in range(0,len(A),4000000):
    q=np.array(A[a:a+4000000]);h=np.array(H[a:a+4000000]);m=(q[:,0]>-568)&(q[:,0]<-486)&(h>6.5)&(h<14)&(q[:,3]!=7)&(abs(q[:,1])<700);P.append(np.c_[q[m][:,:2],h[m]])
P=np.concatenate(P);print(len(P));r=.4;i=((P[:,1]+702)/r).astype(int);j=((P[:,0]+570)/r).astype(int)
N=np.zeros((3520,215),np.float32);np.add.at(N,(i,j),1);O=(N>0).astype(np.float32)
big=uniform_filter(O,21)*441;sm=uniform_filter(O,(7,11))*77;ok=(O>0)&(big<26)&(sm>=2)
L,n=label(uniform_filter(ok.astype(np.float32),5)>0);out=[]
l=L[i,j]*(ok[i,j]);
for c in range(1,n+1):
    q=P[l==c]
    if len(q)>=3 and np.ptp(q[:,1])<3: out.append((round(float(q[:,1].mean())),round(float(q[:,0].min()),1),round(float(q[:,0].max()),1),round(float(q[:,2].max()),1),len(q)))
out.sort();print(len(out));print(out)
