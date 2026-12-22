"""distance between the model's outline and the statue's edge against the open sky in the film: sil2.py SEC:MAT:dmin:dmax ..."""
import sys,cv2,numpy as np
from scipy.ndimage import distance_transform_edt as edt
T=[]
for a in sys.argv[1:]:
    s,mt,d0,d1=a.split(':'); q=np.load('w_%s.npz'%s); f=q['film'].astype(np.float32); m=(q['id'][...,0]==int(mt))&(q['z']>float(d0))&(q['z']<float(d1)); n,l,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8)); m=l==1+np.argmax(st[1:,4]); g=cv2.GaussianBlur(f.mean(2),(0,0),.8)
    di=edt(~m); do=edt(m); sd=di-do; gx=cv2.Sobel(cv2.GaussianBlur(sd.astype(np.float32),(0,0),1.5),cv2.CV_32F,1,0); gy=cv2.Sobel(cv2.GaussianBlur(sd.astype(np.float32),(0,0),1.5),cv2.CV_32F,0,1); L=np.hypot(gx,gy)+1e-6; gx/=L; gy/=L; ys,xs=np.nonzero((di>0)&(di<=1.01)); t=np.arange(-14,15,.5); R=[]; o=q['film'].copy()
    for y,x in zip(ys,xs):
        px=x+gx[y,x]*t; py=y+gy[y,x]*t
        if px.min()<1 or py.min()<1 or px.max()>638 or py.max()>358: continue
        v=cv2.remap(g,px.astype(np.float32)[None],py.astype(np.float32)[None],cv2.INTER_LINEAR)[0]; hi=np.median(v[t>9]); lo=np.median(v[t<-7])
        if hi<150 or v[t>9].min()<.85*hi or lo>.62*hi: continue        # open sky outside, dark metal inside
        th=(hi+lo)/2; k=np.nonzero((v[1:]>=th)&(v[:-1]<th))[0]
        if not len(k): continue
        e=t[k[np.argmin(np.abs(t[k]))]]+.25-.5; R.append(e); cv2.circle(o,(int(round(px[0]+(e+14)*gx[y,x])),int(round(py[0]+(e+14)*gy[y,x]))),0,(0,255,0),-1); o[y,x]=(0,0,255)
    R=np.array(R); print(s,'outline points against the sky',len(R),'mean |d| %.1f px, median %.1f, signed %.1f (+: film larger), 90%% within %.1f px; statue %d px high'%(np.abs(R).mean(),np.median(np.abs(R)),R.mean(),np.percentile(np.abs(R),90),np.ptp(np.nonzero(m)[0])) if len(R) else ''); T.append(o)
cv2.imwrite('sil2.jpg',np.vstack(T))
