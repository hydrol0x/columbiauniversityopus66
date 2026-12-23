# sheets.py N: the final sheets for the owner from the pictures in edge/fN and edge/m4
import sys,cv2,numpy as np
N=sys.argv[1]; S='/tmp/claude-0/s/948675706019/scratchpad/'
src=open(S+'day_private/sheet.py').read().split('R=[]')[0].replace("sys.argv[2].split(',')","[]").replace("sys.argv[3].split(',')","[]"); exec(src)
now=lambda n:cv2.imread(S+'edge/f%s/%s.jpg'%(N,n)); old=lambda n:cv2.imread(S+'edge/day/v0/%s.jpg'%n); m4=lambda n:cv2.imread(S+'edge/m4/tour_%04d.jpg'%n)
def lab(x,t): x=x.copy(); w=cv2.getTextSize(t,0,.8,2)[0][0]; cv2.rectangle(x,(0,0),(w+20,36),(20,20,20),-1); cv2.putText(x,t,(10,26),0,.8,(240,240,240),2,cv2.LINE_AA); return x
fit=lambda x,w=960,h=540:cv2.resize(x,(w,h),interpolation=cv2.INTER_AREA)
grid=lambda rows:np.vstack([np.hstack([fit(x) for x in r]) for r in rows])
out=S+'edge/out/'; import os; os.makedirs(out,exist_ok=True)
cv2.imwrite(out+'daylight.jpg',grid([[lab(photo(i),'your photo'),lab(old('p%d'%i),'before'),lab(now('p%d'%i),'now')] for i in (0,14,61,36)]),[1,90])
half=lambda p,k:p[:p.shape[0]//2] if k==0 else p[p.shape[0]//2:]
rd=lambda p:cv2.imread(S+p)
crop=lambda x,b:x[int(b[1]*x.shape[0]):int(b[3]*x.shape[0]),int(b[0]*x.shape[1]):int(b[2]*x.shape[1])]
b=rd('earl2/final_court.jpg')[:562]; ef,eo=b[:,:1000],b[:,2000:]
W=np.array([.0722,.7152,.2126],np.float32)
rows=[[lab(fit(ef),'film'),lab(fit(eo),'before'),lab(now('c294'),'now')]]
c0=rd('edge/bn1/tour_0900.jpg'); c1=m4(900); rows.append([lab(fit(half(c1,0)),'film'),lab(fit(half(c0,1)),'before'),lab(fit(half(c1,1)),'now')])
c0=rd('edge/f/tour_0240.jpg'); c1=m4(240); B=(0,0,.86,.50); rows.append([lab(cv2.resize(crop(half(x,k),B),(960,320),interpolation=3),t) for x,k,t in ((c1,0,'film'),(c0,1,'before'),(c1,1,'now'))])
cv2.imwrite(out+'shade.jpg',np.vstack([np.hstack([x if x.shape[1]==960 else fit(x) for x in r]) for r in rows]),[1,90])
B=(.42,.30,1,.92); cv2.imwrite(out+'steps.jpg',np.hstack([lab(cv2.resize(crop(half(x,k),B),(960,577),interpolation=3),t) for x,k,t in ((c1,0,'film'),(c0,1,'before'),(c1,1,'now'))]),[1,90])
g=m4(420); cv2.imwrite(out+'grass.jpg',grid([[lab(half(g,0),'film'),lab(half(g,1),'now, the same view')],[lab(now('a1'),'now, June noon'),lab(now('a5'),'now, April, 50 cm above the ground')]]),[1,92])
