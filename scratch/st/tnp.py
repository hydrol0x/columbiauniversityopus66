# compares with the film like video_match.py: a render of the sculpting volume beside the frame, so it belongs on the render machine
from prev import *
import b_statues as bs, figurelib, time
t0=time.time(); f=float(sys.argv[1]) if len(sys.argv)>1 else 1.; G,(n,wrR,wrL)=bs.thinker_volume(.0105*f); H,hd=bs.thinker_head(.0055*f); M1,M2=bs.thinker_hands(.0065*f)
S=[surf(g) for g in (G,H,M1,M2)]; print([len(s[0]) for s in S],time.time()-t0); shot.h=.0105*f; R='/tmp/claude-0/s/948675706019/scratchpad/refvid/alumni/f_%04d.jpg'; o=[]; C=np.load('tba.npy'); th=math.radians(9.5); r=np.array([[math.cos(th),math.sin(th),0],[-math.sin(th),math.cos(th),0],[0,0,1]]); A_=np.array([0,-.1,1.0]); W,Hh=960,540
for j,(fr,sun) in enumerate(((78,(.9,.1,.7)),(80,(.9,.0,.7)),(84,(-.4,-.4,.8)),(88,(-.5,.2,.8)),(91,(.3,-.6,.8)))):
    c=C[j]; d=A_-c[:3]; yaw=math.degrees(math.atan2(d[1],d[0])+c[3]-th); pit=math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))+c[4]); cam=tuple(r@c[:3])+(yaw,pit,2*math.degrees(math.atan(540/c[5]))); a=cv2.resize(cv2.imread(R%fr),(W,Hh),interpolation=cv2.INTER_AREA); a=(255*(a/255.)**.7).astype(np.uint8); b=shot(S,cam,W,Hh,sun,amb=.5); m=(np.abs(b.astype(int)-150).sum(2)>0).astype(np.uint8); e=cv2.findContours(m,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)[0]; cv2.drawContours(a,e,-1,(0,0,255),1); o.append((a,b))
cv2.imwrite('t2.jpg',np.vstack([np.hstack(o[0][:]),np.hstack(o[1]),np.hstack(o[2])])); cv2.imwrite('t2b.jpg',np.vstack([np.hstack(o[3]),np.hstack(o[4])])); print(time.time()-t0)
