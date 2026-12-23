import sys; sys.argv=['x']
from ob import *
S='/tmp/claude-0/s/948675706019/scratchpad/uris4k/'
P=[[x,y,z] for x in (-4,4.6) for y in (50.8,55.6) for z in (46.3,50.3)]
V=['tour:372','tour:374','tour:376','tour:378','tour:380','tour:382','drone2:388','drone2:394','drone2:396','drone1:222','drone2:386','kid:1284']
out={}; rows=[]
for q in V:
    c=cam(q); uv,z=proj(P,c); x0,y0=uv.min(0); x1,y1=uv.max(0); cx,cy=(x0+x1)/2,(y0+y1)/2; h=max(x1-x0,(y1-y0)*1.3)*.62
    M=cv2.getAffineTransform(np.float32([[cx-h,cy-h/1.4],[cx+h,cy-h/1.4],[cx-h,cy+h/1.4]]),np.float32([[0,0],[504,0],[0,360]])); o=cv2.warpAffine(img(q),M,(504,360),flags=cv2.INTER_AREA,borderValue=(255,0,255))
    f=o.astype(int); L=f.sum(2)/3; b,g,r=f[...,0],f[...,1],f[...,2]
    t={'tour':62,'dron':75,'kid:':50}[q[:4]]; m=((L<t)&(g<=b+1)&(g<=r+9)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); n,lab,st,_=cv2.connectedComponentsWithStats(m)
    k=1+np.argmax(st[1:,4]) if n>1 else 0; m=(lab==k).astype(np.uint8)
    out[q]=(M,m,o); d=o.copy(); d[m>0]=(d[m>0]*.5+np.array([0,0,255])*.5).astype(np.uint8); cv2.putText(d,q,(8,20),0,.6,(0,255,255),2); rows.append(np.hstack([o,d]))
import pickle; pickle.dump({q:(a,b,cam(q)) for q,(a,b,_) in out.items()},open('/tmp/claude-0/s/948675706019/scratchpad/uris4k_t/masks.pkl','wb'))
cv2.imwrite(S+'v1.jpg',np.vstack([np.hstack(rows[k:k+2]) for k in range(0,len(rows),2)]))
