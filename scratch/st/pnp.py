# compares with the film like video_match.py: a render of the sculpting volume beside the frame, so it belongs on the render machine
from prev import *
import b_statues as bs, figurelib, time
t0=time.time(); f=float(sys.argv[1]) if len(sys.argv)>1 else 1.
S=[surf(g) for g in (bs.pan_volume(.0115*f),bs.pan_head(.0075*f))+bs.pan_hands(.0075*f)]; print([len(s[0]) for s in S],time.time()-t0); shot.h=.0115*f; R='/tmp/claude-0/s/948675706019/scratchpad/refvid/alumni/f_%04d.jpg'; o=[]
def ov(a,b):
    m=(np.abs(b.astype(int)-150).sum(2)>0).astype(np.uint8); e=cv2.findContours(m,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)[0]; a=a.copy(); cv2.drawContours(a,e,-1,(0,0,255),1); return a
a=cv2.imread(R%155)[180:900,350:1450]; F=1400.; d=F/318.; cam=((610-579)/318.,-(.575+d),.87,90,1.7,2*math.degrees(math.atan(360/F))); b=shot(S,cam,1220,720,(-.3,-.5,.8),amb=.55)[:,:1100]; a=(255*(a/255.)**.7).astype(np.uint8); o.append(np.hstack([ov(a,b),b]))
a=cv2.resize(cv2.imread(R%148),(960,540),interpolation=cv2.INTER_AREA); a=(255*(a/255.)**.7).astype(np.uint8); b=shot(S,look((.55,-2.6,1.62),(.50,0,1.53),24),960,540,(-.3,-.5,.8),amb=.55); c=shot(S,look((-3.2,-3.0,2.6),(-.1,0,1.2),32),960,540,(-.3,-.5,.8),amb=.55)
o.append(cv2.resize(np.hstack([a,b]),(2200,619))); cv2.imwrite('p2.jpg',np.vstack(o)); cv2.imwrite('p3.jpg',c); print(time.time()-t0)
