import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/mudd'); import fit as F, numpy as np, math
V=F.V; mx=F.mx; yS=173.42
F.ZW=60
def run(z0,led,row=0):
    P=[];U=[]
    def a(x,y,z,u,v): P.append((x,y,z)); U.append((u/2.4,v/2.4))
    S=[51.45,55.15,58.85,62.5]; s1,s2=S[1+row],S[2+row]; h=1.85
    for k,(l,r) in {0:(1145,1228),1:(1373,1455)}.items(): a(mx(k)-.64,yS,s1+h,l,165 if k==0 else 158); a(mx(k)+.64,yS,s1+h,r,162 if k==0 else 155)
    a(mx(0)-.64,yS,s1,1155,258); a(mx(0)+.64,yS,s1,1242,258)
    a(mx(0)-.64,yS,s2,1113,75); a(mx(0)+.64,yS,s2,1193,75); a(mx(1)-.64,yS,s2,1322,70); a(mx(1)+.64,yS,s2,1405,68)
    if led: a(28.0,170.0,53.75,290,297); a(27.5,170.5,53.3,280,325); a(27.5,170.5,55.5,355,185)
    c,r=F.fit(P,U,[33.9,162.9,z0,95.4,24.2,55.5,0]); print(z0,led,row,np.round(c,2),'rms %.1f'%np.sqrt((r**2).mean())); print(np.round(r,1).tolist())
    C=np.array([44.0,172.5]); R=7.75
    def cyl(u,v):
        d=(np.array([(u/2.4-320)/V.focal(55.5),(v/2.4-180)/V.focal(55.5),1])@V.basis(c[3],c[4],c[6])); o=c[:3]; A=d[0]**2+d[1]**2; e=o[:2]-C; B=2*(e@d[:2]); K=e@e-R*R; D=B*B-4*A*K
        if D<0: return None
        t=(-B-math.sqrt(D))/(2*A); p=o+d*t; return round(math.degrees(math.atan2(p[1]-C[1],p[0]-C[0]))%360,1),round(float(p[2]),2)
    print([ (n,cyl(u,v)) for n,u,v in [('wUL',1280,490),('wUR',1380,447),('wLL',1300,600),('wLR',1405,577),('bayTL',1203,665),('nTL',1115,697),('nTR',1150,685),('rim',1100,460),('rim',1300,290),('rim',1500,205)]])
run(47.85,0); run(47.85,1); run(47.85,1,1); run(47.85,0,1)
