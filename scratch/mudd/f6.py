import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/mudd'); import fit as F, numpy as np, math
V=F.V; F.ZW=40; P=[];U=[]
def a(x,y,z,u,v=None): P.append((x,y,z)); U.append((u/2.4,v/2.4))
a(20.49,190.6,47.98,97,393); a(30.85,198.2,47.26,782,612); a(20.49,194.65,47.98,387,395); a(16.24,194.65,47.98,462,398); a(16.24,195.11,53.05,462,185); a(-19.7,194.65,53.05,583,310); a(-19.7,194.65,47.98,583,405)
c,r=F.fit(P,U,[31,196.5,47.8,170,0,55.5,0]); print(np.round(c,2)); print(np.round(r,1).tolist())
def plane(u,v,y):
    d=(np.array([(u/2.4-320)/V.focal(55.5),(v/2.4-180)/V.focal(55.5),1])@V.basis(c[3],c[4],c[6])); t=(y-c[1])/d[1]; p=c[:3]+d*t; return np.round(p[[0,2]],2).tolist()
print('wing window',[plane(u,v,190.6) for u,v in ((165,215),(275,212),(170,378),(272,380),(165,297),(155,122),(275,122))])
# crop 632: px = 150+X*120/900, py=150+Y*140/1050 ; undistorted approx
def planex(u,v,x):
    d=(np.array([(u/2.4-320)/V.focal(55.5),(v/2.4-180)/V.focal(55.5),1])@V.basis(c[3],c[4],c[6])); t=(x-c[0])/d[0]; p=c[:3]+d*t; return np.round(p[[1,2]],2).tolist()
print('return window',[planex(u,v,20.49) for u,v in ((165,215),(275,212),(170,378),(272,380),(165,297),(155,122),(275,122),(97,82),(387,60))])
def cr(X,Y):
    q=np.array([[150+X*120/900,150+Y*140/1050]]); f=V.focal(55.5); k=(q-[320,180])/f; w=k.copy()
    for _ in range(20): w=k*(w/np.maximum(np.abs(V.distort(w,V.K1)),1e-9)*0+1)*0+ w-(V.distort(w,V.K1)-k)
    return (w*f+[320,180])[0]*2.4
for n,X,Y in [('w1 L top',190,640),('w1 R top',300,590),('w1 R bot',300,870),('w2 L',328,560),('w2 R top',402,512),('w2 bot',402,825),('w3 L',440,490),('w3 R',482,460),('w3 bot',482,730),('w4 L',502,440),('w4 R',527,420),('w4 bot',527,660),('w5',555,430),('w5 r bot',570,555),('w6',588,370),('w6r bot',607,555),('w7',636,340),('w8',658,330),('w9',690,310),('low L top',600,660),('low R top',640,645),('lamp',683,640),('frieze bot x300',300,490),('roll bot',300,365),('frieze bot 0',10,620)]:
    print(n,plane(*cr(X,Y),194.66),end=' | ')
print()
