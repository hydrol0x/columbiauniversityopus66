import cv2,numpy as np
from rect import west
pp=60; r=west(1114,265.9,48,-24,60,106,pp).astype(float); g=r[...,1]-0.5*r[...,2]-0.35*r[...,0]      # cyan against purple
g=r[...,1]-r[...,2]
Z=lambda z:int((106-z)*pp)
def runs(p,th,lo): 
    m=p>th; e=np.flatnonzero(np.diff(np.concatenate([[0],m.astype(int),[0]]))); return [(48-a/pp,48-b/pp) for a,b in zip(e[::2],e[1::2]) if (b-a)/pp>lo]
rows_w=[96.4+0, 91.1,85.75,80.4,75.1]; rows_s=[94.0,88.6,83.3,77.95,72.65]
for n,R in (('wide',rows_w),('sq',rows_s)):
    P=[]
    for z in R: P.append(g[Z(z+.35):Z(z-.35)].mean(0))
    p=np.median(P,0); print(n,p.min().round(),p.max().round()); 
    for a,b in runs(p,(np.percentile(p,20)+np.percentile(p,95))/2,.2): print('   y %.2f..%.2f  w %.2f  c %.2f'%(a,b,a-b,(a+b)/2))
# rows: vertical profile
cs=[(43.3,41.2),(35.8,33.6),(12,10),(-11,-13.5)]
for n,L in (('wide',[(43.3,41.2),(35.8,33.6),(31.5,29.5),(23.8,22),(11.8,10),(-1,-1.8),(-11.2,-13.5)]),('sq',[(43.6,43.1),(37.8,37.3),(33.7,33.3),(-15,-15.7),(-18.8,-19.4),(-9.4,-9.9),(3.8,4.1)])):
    p=np.median([g[:,int((48-max(a,b))*pp):int((48-min(a,b))*pp)].mean(1) for a,b in L],0); th=(np.percentile(p,20)+np.percentile(p,95))/2; m=p>th; e=np.flatnonzero(np.diff(np.concatenate([[0],m.astype(int),[0]])))
    print(n,[(round(106-b/pp,2),round(106-a/pp,2)) for a,b in zip(e[::2],e[1::2]) if (b-a)/pp>.4])
