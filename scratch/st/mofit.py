from moc import *
from scipy.optimize import least_squares
def ray(n,X,Y,side=700,m=3.6):
    c=P[n]; d=T-np.array(c[:3]); B=v.basis(c[3],c[4],c[6]); q=B@d; f=v.focal(c[5]); p=v.distort((q[:2]/q[2])[None],v.K1)[0]*f+[320,180]; r=m/2/np.linalg.norm(d)*f; e=(p+(np.array([X,Y])-side/2)*2*r/side-[320,180])/f; u=e.copy()
    for _ in range(20): u=u-(v.distort(u[None],v.K1)[0]-e)
    w=np.r_[u,1]@B; return np.array(c[:3]),w/np.linalg.norm(w)
E={'956':(225,688,598),'988':(148,632,505),'1138':(105,598,492),'1146':(132,668,505),'1154':(257,None,520),'1082':(357,None,478),'992':(100,620,500),'1008':(100,655,510),'984':(232,None,520),'1148':(108,None,512)}
if __name__=='__main__':
    def res(p,full=False):
        x,y,R=p; o=[]
        for n,(l,r,z) in E.items():
            for s,X in ((1,l),(-1,r)):
                if X is None: continue
                c,w=ray(n,X,z); a=np.arctan2(w[1],w[0]); d=np.array([x,y])-c[:2]; D=np.hypot(*d); b=np.arctan2(d[1],d[0])+s*np.arcsin(R/D); e=(a-b+np.pi)%(2*np.pi)-np.pi; o.append(e*D)      # metres
                if full: print(n,'LR'[s<0],'%.2f m at %.1f'%(e*D,D))
        return np.array(o)
    s=least_squares(res,[140.4,-19,1.3],loss='soft_l1',f_scale=.2); print(s.x); res(s.x,True)
    for n,(l,r,z) in E.items():
        c,w=ray(n,(l+(r or l+500))/2,z); d=np.hypot(s.x[0]-c[0],s.x[1]-c[1]); print(n,'z of the drum top',round(c[2]+w[2]/np.hypot(*w[:2])*d,2))
