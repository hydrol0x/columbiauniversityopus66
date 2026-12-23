import sys,json,os; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F, numpy as np
from scipy.optimize import least_squares
f,s=F.view('tour:850'); F.size(3840,2160); c=F.cam(f,s); K=1.0368; px=lambda u,v:np.array([u*K+1680,v*K+1050])
pr=lambda P:F.v.project(np.array(P,float),c)[0]
def r(p):
    xf,yl,yr,zk,cl,cr,zt=p; return (pr([[xf,yl,zk],[xf,yr,zk],[xf,yl,46.1],[99.6,cl,zt],[99.6,cr,zt]])-np.array([px(95,845),px(1635,990),px(100,957),px(620,235),px(1110,210)])).ravel()
q=least_squares(r,[96.5,43.5,37.3,46.6,41.5,39,49.8]); print(np.round(q.x,2),np.round(q.fun,1))
xf,yl,yr,zk,cl,cr,zt=q.x
# horizontal bar height share, wavy edge share: at x px 890 columns
from scipy.optimize import brentq
A=np.array([xf,(yl+yr)/2,zk]); D=np.array([99.6,(cl+cr)/2,zt]); 
for n,v in (('bar',505),('wave',468),('front white top',800)): print(n,brentq(lambda t:pr([A+(D-A)*t])[0][1]-(v*K+1050),0,1))
