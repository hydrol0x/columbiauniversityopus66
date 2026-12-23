import sys,json,numpy as np
from scipy.optimize import least_squares
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F; v=F.v
P=[p for p in json.load(open('a54.json')) if 160<p[1]<200]; c0=np.array(json.load(open('p54u.json'))); X=np.array([p[:3] for p in P]); Q=np.array([p[3:5] for p in P]); print(len(P),'on facades y>160')
def cam(c,P): q=(np.asarray(P,float)-c[:3])@v.basis(c[3],c[4],c[5]).T; return np.stack([q[...,0]/q[...,2]*c[6]+1000,q[...,1]/q[...,2]*c[6]+562.5],-1)
def gr(c,p,z): d=np.array([(p[0]-1000)/c[6],(p[1]-562.5)/c[6],1.])@v.basis(c[3],c[4],c[5]); return (np.array(c[:3])+d*(z-c[2])/d[2]).round(2).tolist()[:2]
full=lambda u,w:(u/.55*2000/4096,(1450+w/.55)*2000/4096)
for zc in (None,48.3,48.45,48.6):
    for fr in (0,1):
        def res(c): r=((cam(c,X)-Q)).ravel(); e=[(c[6]-1382.1)/(2 if not fr else 60)]; e+= [(c[2]-zc)*100] if zc else [(c[2]-48.45)/.15*1.]; return np.r_[r,e]
        s=least_squares(res,c0,loss='soft_l1',f_scale=2,x_scale=[1,1,.2,.5,.5,.5,50]); c=s.x; d=np.hypot(*(cam(c,X)-Q).T)
        print('zc',zc,'free f' if fr else 'fixed f',c.round(2).tolist(),'median err',np.median(d).round(2),'inl',int((d<3).sum()))
        print('   bedSW',gr(c,full(941,80),47.03),'bedSE',gr(c,full(1695,82),47.0),'lamp',gr(c,full(1422,157),47.0),'turn',gr(c,full(1290,243),47.0),'plateN',gr(c,full(1088,393),47.0),'white',gr(c,full(780,470),46.97))
