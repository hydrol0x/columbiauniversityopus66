import sys,json,math,numpy as np
sys.path.insert(0,'tools'); import video_match as V
from scipy.optimize import least_squares
def fit(P,uv,c0,free=(1,1,1,1,1,1),zfix=None):
    P=np.array(P,float); uv=np.array(uv,float); c0=np.array(c0,float); idx=[i for i,f in zip((0,1,2,3,4,6),free) if f]
    def F(p):
        c=c0.copy(); c[idx]=p; q,z=V.project(P,c); r=(q-uv).ravel(); return np.append(r, [ (c[2]-c0[2])*ZW, c[6]*1.0, 0])
    s=least_squares(F,c0[idx],loss='soft_l1',f_scale=3); c=c0.copy(); c[idx]=s.x; q,z=V.project(P,c); return c,q-uv
ZW=8
mx=lambda k:74.67+3.357*(k-10.5)
if __name__=='__main__':
    yS=173.42; P=[];U=[]
    def a(x,y,z,u,v): P.append((x,y,z)); U.append((u/2.4,v/2.4))
    for k,(l,r) in {0:(1145,1228),1:(1373,1455)}.items(): a(mx(k)-.64,yS,57.0,l,165 if k==0 else 158); a(mx(k)+.64,yS,57.0,r,162 if k==0 else 155)
    a(mx(0)-.64,yS,55.15,1155,258); a(mx(0)+.64,yS,55.15,1242,258)
    a(mx(0)-.64,yS,58.85,1113,75); a(mx(0)+.64,yS,58.85,1193,75); a(mx(1)-.64,yS,58.85,1322,70); a(mx(1)+.64,yS,58.85,1405,68)
    a(28.0,170.0,53.75,290,297); a(27.5,170.5,53.3,280,325); a(27.5,184.5,53.3,590,600-55)
    c,r=fit(P,U,[33.9,162.9,47.8,95.4,24.2,55.5,0]); print(np.round(c,3)); print(np.round(r,1).tolist())
    json.dump(c.tolist(),open('/tmp/claude-0/s/948675706019/scratchpad/mudd/c590.json','w'))
    # rays through pavilion marks → cylinder
    C=np.array([44.0,172.5]); R=7.75
    def cyl(u,v):
        d=(np.array([(u/2.4-320)/V.focal(55.5),(v/2.4-180)/V.focal(55.5),1])@V.basis(c[3],c[4],c[6])); o=c[:3]; A=d[0]**2+d[1]**2; e=o[:2]-C; B=2*(e@d[:2]); K=e@e-R*R; D=B*B-4*A*K
        if D<0: return None
        t=(-B-math.sqrt(D))/(2*A); p=o+d*t; return round(math.degrees(math.atan2(p[1]-C[1],p[0]-C[0]))%360,1),round(p[2],2)
    for n,u,v in [('win UL',1280,490),('win UR',1380,447),('win LL',1300,600),('win LR',1405,577),('bay TL',1203,665),('bay top mid',1480,607),('narrow bay TL',1115,697),('narrow TR',1150,685),('rim near silh',1100,460),('rim',1300,290),('rim',1500,205),('mull1',1310,645),('mull2',1385,625)]: print(n,cyl(u,v))
