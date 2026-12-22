import cv2,numpy as np
from bstat import *
from per import *
def prof(p,c,nm):
    r=stats(p,c); l=lin(p); Y=l@[.0722,.7152,.2126]; m=cv2.GaussianBlur(Y,(0,0),c*3); y=Y/m; lo,hi=np.percentile(y,[25,93]); mk=y>hi; bk=y<np.percentile(y,60); mc=l[mk].mean(0)[::-1]; bc=l[bk].mean(0)[::-1]
    print(nm,{k:float(r[k]) for k in ('loc','course','unit','rgsd','bgsd')},r['pct'],'joint/brick lum %.2f'%(y[mk].mean()/y[bk].mean()),'mortar rgb/g',(mc/mc[1]).round(2),'brick rgb/g',(bc/bc[1]).round(2))
S='../refvid/feb21/f_%04d.jpg'; g=lambda n,x0,x1,y0,y1:cv2.imread(S%n)[y0:y1,x0:x1]
a=g(436,2620,2930,900,1290); prof(a,18.5,'4K chapel 436'); prof(cv2.imread(S%436)[500:900,900:1500],18.5,'4K chapel 436 left'); prof(g(481,650,1040,920,1180),18.5,'4K chapel porch 481')
b=cv2.imread('a2/ch1.jpg'); print(b.shape); s=18.5/43.; b2=cv2.resize(b[60:1000,150:900],None,fx=s,fy=s,interpolation=cv2.INTER_AREA); prof(b2,18.5,'ours ch1 shade'); b3=cv2.resize(b[20:1060,1300:1820],None,fx=18.5/58,fy=18.5/58,interpolation=cv2.INTER_AREA); prof(b3,18.5,'ours ch1 light')
o=cv2.imread('b0/ch1.jpg'); prof(cv2.resize(o[60:1000,150:900],None,fx=s,fy=s,interpolation=cv2.INTER_AREA),18.5,'old ch1')
h=min(x.shape[0] for x in (a,b2)); cv2.imwrite('chk.jpg',np.hstack([cv2.resize(x[:300,:300],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC) for x in (a,b2,b3 if b3.shape[1]>=150 else b2)]))
print('----')
def ratio(p,c,nm):
    l=lin(p)@[.0722,.7152,.2126]; l=l/cv2.GaussianBlur(l,(0,0),c*2); h,w=l.shape; W=np.outer(np.hanning(h),np.hanning(w)); F=np.abs(np.fft.fft2((l-l.mean())*W,(2048,2048))); fy=np.fft.fftfreq(2048); 
    row=F[:,:3].max(1); k=(fy>1/(c*1.25))&(fy<1/(c*.8)); C=1/fy[k][row[k].argmax()]
    # joints of the pair: third harmonic along x at half course frequency
    best=[]; fx=fy
    for n,lo,hi in ((1,3.6,5.4),(3,3.6,5.4)):
        kx=(fx>n/(C*hi))&(fx<n/(C*lo)); ky=np.abs(np.abs(fy)-.5/C*(n%2))<.12/C; B=F[np.ix_(ky,kx)].max(0); best.append((n,round(n/fx[kx][B.argmax()]/C,2),round(float(B.max()/F[1:].max()),2)))
    print(nm,'course px %.2f'%C,'pitch/course',best)
im=cv2.imread(S%436); ratio(im[900:1290,2620:2930],20,'436 right'); ratio(im[480:900,2700:3150],20,'436 right up'); ratio(im[500:900,700:1300],17,'436 left')
im=cv2.imread(S%481); ratio(im[300:900,300:640],19,'481 porch'); ratio(im[1150:1500,1000:1220],19,'481 pier')
im=cv2.imread(S%421); 
for y,x,h,w in ((1100,1500,250,300),(1200,1950,200,300),(780,800,160,250)): ratio(im[y:y+h,x:x+w],9,f'421 {y},{x}'); prof(im[y:y+h,x:x+w],9,'  avery 4K')
for n in range(405,440,3): pass
