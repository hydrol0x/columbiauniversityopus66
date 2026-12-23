"""trio.py BEFOREDIR AFTERDIR OUT H names...: film | before | after from score.py's pictures, one row each, height H"""
import cv2,sys,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/weather/'; b,a,o,H=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]); P={l.split()[0]:l.split() for l in open(S+'places.txt') if l.strip()}; P.update({k[1:]:v for k,v in list(P.items()) if k[0]=='#'})
def two(d,n):
    i=cv2.imread(f'{S}{d}/{n}.jpg'); p=P[n]; w,h=int(p[4]),int(p[5])
    if w>h*1.3: m=i.shape[0]//2; return i[:m],i[m:]
    m=i.shape[1]//2; return i[:,:m],i[:,m:]
rows=[]
for n in sys.argv[5:]:
    f,x=two(b,n); _,y=two(a,n); r=[cv2.resize(q,(int(q.shape[1]*H/q.shape[0]),H),interpolation=cv2.INTER_AREA if q.shape[0]>H else cv2.INTER_CUBIC) for q in (f,x,y)]; q=np.hstack([r[0],np.zeros((H,6,3),'u1'),r[1],np.zeros((H,6,3),'u1'),r[2]]); cv2.putText(q,n,(6,24),0,.8,(0,255,255),2); rows.append(q)
W=max(r.shape[1] for r in rows); cv2.imwrite(S+o,np.vstack([np.hstack([r,np.zeros((H,W-r.shape[1],3),'u1')]) for r in rows]),[1,90])
