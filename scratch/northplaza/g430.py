import sys,numpy as np; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v
f,s=F.view('tour:430'); c=F.cam(f,s); f0=1080/np.tan(np.radians(c[5]/2)); B=v.basis(c[3],c[4],c[6])
def gr(u,w,z=46.26): d=np.array([(u-1920)/f0,(w-1080)/f0,1.])@B; return (np.array(c[:3])+d*(z-c[2])/d[2])
A=lambda x,y:(1700+x,1040+y); C=lambda x,y:(2900+x/1.1702,1200+y/1.1702) if 0 else (2900+x/1.17021,1200+(y-440)/1.17)
P=dict(p1a=A(823,393),p1b=A(930,401),p1c=A(977,397),p2a=A(433,346),p2b=A(535,346),p3a=A(201,317),p3b=A(287,305),t1=A(632,372),t2=A(316,330),t3=A(100,303),band_a=A(1100,405),band_b=A(560,440),wall_foot1=A(1100,395),c1a=C(143,735),c1b=C(268,742),c1c=C(353,725),b1=C(528,697),b2=C(650,687),c2a=C(748,665),c2b=C(850,670),c2c=C(900,662),c3a=C(1018,643),pad1=C(355,730),pad2=C(445,745),pad3=C(830,680))
for k,p in P.items(): print(k,np.round(p).tolist(),gr(*p).round(2).tolist()[:2])
for n,p,q in (('p1 h',(823,393),(805,280)),('t1 h',(632,372),(632,289))):
    g=gr(*A(*p)); D=np.linalg.norm(g[:2]-np.array(c[:2])); print(n,'dist',D.round(2),'height~',((p[1]-q[1])/f0*D).round(2))
