"""tr.py OUT cols SEC...: film frames with our trunks (0 to 4 m) drawn from the solved pose"""
import sys; from geo import *
o,c,*S=sys.argv[1:]; c=int(c); F_=json.load(open(B+'/features_t.json'))['trees']; I=[]
for s in S:
    s=float(s); im=cv2.resize(frame(s),None,fx=2,fy=2) if s in PS else np.zeros((720,1280,3),np.uint8); C=PS[s][0]
    for t in F_:
        d=np.hypot(t[0]-C[0],t[1]-C[1])
        if d>60: continue
        p,z=proj(s,[[t[0],t[1],t[4]],[t[0],t[1],t[4]+4]])
        if min(z)<.5 or p[0,0]<-300 or p[0,0]>940: continue
        w=max(1,int(t[2]*.0254*F/z[0]*2)); q=p*2; a,b=q[0],q[1]; n=np.array([w/2,0]); col=(0,0,255) if d<30 else (0,160,255)
        cv2.line(im,tuple(int(k) for k in a-n),tuple(int(k) for k in b-n*.8),col,1); cv2.line(im,tuple(int(k) for k in a+n),tuple(int(k) for k in b+n*.8),col,1); cv2.putText(im,'%s %d %.0f,%.0f'%(t[3][:9],t[2],t[0],t[1]),(int(a[0]-30),int(a[1]+10+ (int(t[1])%4)*9)),0,.33,(0,255,255),1)
    cv2.putText(im,'%g'%s,(6,40),0,1.,(255,0,255),2); I.append(cv2.resize(im,None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA))
while len(I)%c: I.append(I[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]),[1,88])
