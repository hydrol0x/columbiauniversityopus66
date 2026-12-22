import sys; from ob import *
# jo.py OUT q ax val a0 a1 b0 b1 ppm : contrast-stretched ortho with ruler ticks
o=sys.argv[1]; q,ax=sys.argv[2:4]; val,a0,a1,b0,b1,ppm=map(float,sys.argv[4:10]); fl=len(sys.argv)>10
i=ortho(q,ax,val,a0,a1,b0,b1,ppm,grid=0); g=cv2.cvtColor(i,cv2.COLOR_BGR2LAB); g[...,0]=cv2.createCLAHE(4.,(6,6)).apply(g[...,0]); i=cv2.cvtColor(g,cv2.COLOR_LAB2BGR); H,W=i.shape[:2]
if fl: i=i[:,::-1].copy()
X=lambda a: int((a1-a if fl else a-a0)*ppm)
for a in np.arange(np.ceil(a0*2)/2,a1,.5): cv2.line(i,(X(a),0),(X(a),14 if a%1==0 else 7),(0,0,255),2); a%1==0 and cv2.putText(i,f'{a:g}',(X(a)+2,24),0,.4,(0,0,255),1)
for b in np.arange(np.ceil(b0*2)/2,b1,.5): y=int((b1-b)*ppm); cv2.line(i,(0,y),(14 if b%1==0 else 7,y),(0,0,255),2); b%1==0 and cv2.putText(i,f'{b:g}',(16,y+4),0,.4,(0,0,255),1)
cv2.imwrite(o,i,[1,92])
