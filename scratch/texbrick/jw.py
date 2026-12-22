import cv2,numpy as np
from bstat import lin
S='../refvid/feb21/f_%04d.jpg'
def run(n,box,cguess,nm,k=3):
    x0,x1,y0,y1=box; p=cv2.imread(S%n)[y0:y1,x0:x1] if isinstance(n,int) else n[y0:y1,x0:x1]
    # find shear (slope of courses) and the head joint lean by maximising the row/col spectrum
    L=lin(p)@[.0722,.7152,.2126]; L=L/cv2.GaussianBlur(L,(0,0),cguess*2); h,w=L.shape; best=(0,)
    for sl in np.linspace(-.45,.45,181):
        M=np.float32([[1,0,0],[-sl,1,sl*w/2]]); q=cv2.warpAffine(L.astype(np.float32),M,(w,h),borderMode=cv2.BORDER_REFLECT); r=q[h//5:-h//5,w//6:-w//6].mean(1); v=r.std()
        if v>best[0]: best=(v,sl,M)
    _,sl,M=best; q=cv2.warpAffine(L.astype(np.float32),M,(w,h),borderMode=cv2.BORDER_REFLECT)[h//6:-h//6,w//8:-w//8]; Q=cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
    # bed joints: per narrow strip, find bright runs along y
    W=[];P=[];R=[]
    for c0 in range(0,Q.shape[1]-6*k,6*k):
        s=Q[:,c0:c0+6*k].mean(1); lo,hi=np.percentile(s,40),np.percentile(s,96); t=(lo+hi)/2; b=(s>t).astype(int); d=np.diff(b); u=np.where(d==1)[0]; e=np.where(d==-1)[0]
        for a in u:
            z=e[e>a]
            if len(z) and z[0]-a<cguess*k*.5: W.append((z[0]-a)/k); P.append(a/k)
        R.append(hi/lo)
        pu=np.diff(u)/k; pu=pu[(pu>cguess*.75)&(pu<cguess*1.25)]; 
        if len(pu): R[-1]=hi/lo; P.append(np.nan); run.p.extend(pu)
    c=np.median(run.p); run.p.clear(); print(f'{nm:26} slope {sl:+.2f} course {c:.1f} px  bed joint FWHM {np.median(W):.1f} px = {np.median(W)/c:.3f} of a course (={np.median(W)/c*64:.1f} mm at 64)  joint:brick luminance {np.median(R):.1f}')
run.p=[]
run(430,(850,1180,880,1300),33,'Fayerweather'); run(436,(2630,2930,900,1280),20,'chapel'); run(436,(900,1400,500,900),16,'chapel far'); run(536,(2420,2640,560,900),17,'Philosophy side'); run(540,(1100,1300,760,1000),16,'Philosophy'); run(562,(1050,1130,1100,1250),12,'Kent'); run(796,(200,600,350,650),16,'Lerner'); run(361,(650,1100,900,1000),11,'Mudd tower'); run(396,(2900,3080,700,760),17,'Avery')
for f,nm,box,c in (('a2/ch1.jpg','ours chapel now',(150,900,60,1000),43),('b0/ch1.jpg','ours chapel before',(150,900,60,1000),43),('a2/av1.jpg','ours Avery now',(100,1600,60,1000),75),('b0/av1.jpg','ours Avery before',(100,1600,60,1000),78)):
    im=cv2.imread(f); s=20/c; im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); run(im,tuple(int(b*s) for b in box),20,nm)
