import sys,os,json,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path[:0]=['/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/tools']
import video_match as v
from scipy.optimize import least_squares
O=np.array([-.15,-52.645,45.249]); v.W,v.H=640,360
P254=[((-.9076,-.8157,1.2749),(1360,1766)),((.9076,-.8157,1.2749),(2331,1783)),((-.9076,-.8157,1.5896),(1373,1600)),((.9076,-.8157,1.5896),(2324,1606)),((-.9807,-.9304,1.2749),(1298,1772)),((.9807,-.9304,1.2749),(2391,1781)),((-.626,-.9304,.838),(1488,2041)),((.628,-.9304,.838),(2201,2045)),((-.668,-.9304,1.2749),(1478,1770)),((.668,-.9304,1.2749),(2219,1779))]
# second 240 from s240.jpg (raw = 520+x/.8, 1240+y/.8)
q=lambda x,y:(520+x/.8,1240+y/.8)
P240=[((-.9807,-.9304,1.2749),q(383,37)),((.9807,-.9304,1.2749),q(1553,57)),((-.9807,-.9304,.4515),q(386,531)),((.9807,-.9304,.4515),q(1548,527)),((-1.3479,-1.2948,.4515),q(45,617)),((1.3479,-1.2948,.4515),q(1862,605)),((-.626,-.9304,.838),q(598,318)),((.628,-.9304,.838),q(1348,320)),((-.668,-.9304,1.2749),q(577,37)),((.668,-.9304,1.2749),q(1379,52)),((.9076,-.8157,1.2749),q(1491,47))]
def raw(c,X):
    uv=np.atleast_2d(v.project(np.array(X)+O,c)[0]); f=v.focal(c[5]); p=(uv-[320,180])/f; d=v.distort(p,v.K1)*f; return (d+[320,180])*6
J=json.load(open(S+'refvid/tour.poses.json'))
for n,D in (('254',P254),('240',P240)):
    X=[a for a,b in D]; Y=np.array([b for a,b in D],float); c0=np.array(J[n],float)
    try: print(n,'given',np.round(np.abs(raw(c0,X)-Y).mean(0),1))
    except Exception as e: print(e)
    fun=lambda t:np.r_[(raw([t[0],t[1],t[2],t[3],t[4],c0[5],t[5]],X)-Y).ravel()/6]
    r=least_squares(fun,np.r_[c0[:5],c0[6]],x_scale=[.1,.1,.1,1,1,1],loss='soft_l1'); t=r.x; print(n,np.round(t,3).tolist(),'rms px4k',np.sqrt(np.mean((fun(t)*6)**2)).round(1),np.round(fun(t).reshape(-1,2)*6,0).tolist())
