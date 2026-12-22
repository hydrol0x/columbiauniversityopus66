import sys,json,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
from scipy.optimize import least_squares
P0=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/poses_pool.json'))
E=float(sys.argv[1]) if len(sys.argv)>1 else 0.
R=.09; import scipy.linalg as SL
# plan (wall planes), inset E from the survey outline
xw,x1,xa,xb,x2,xe='xw','x1','xa','xb','x2','xe'; ys,y1,yw0,yw1,y2,yn='ys','y1','yw0','yw1','y2','yn'
FP=dict(xw=46.78+E,x1=48.9+E,xa=54.5+E,xb=61.62-E,x2=67.33-E,xe=69.8-E,ys=-43.32+E,y1=-42.1+E,yw0=-37.46+E,yw1=-29.4-E,y2=-24.85-E,yn=-23.48-E)
U=dict(FP)      # unknowns
def un(n,x0): U.setdefault(n,x0); return n
Z=dict(zE=54.3,z2t=53.3,z2b=51.1,z1t=49.3,z1b=46.8,zB=50.6)
for k,a in Z.items(): U[k]=a
O=[]      # (frame,u,v,x,y,z)
def pt(f,u,vv,x,y,z,w=1.): O.append((f,u,vv,x,y,z,w))
def winW(f,nm,tl,tr,bl,br,fl,x):      # facing west: left edge = north (larger y)
    t,b=('z2t','z2b') if fl==2 else ('z1t','z1b')
    if nm in('Wk','Wm') and fl==2: b='z2k'
    if nm in('Wk','Wm') and fl==1: t='z1k'
    a,c=nm+'N',nm+'S'
    for q,Y,z in ((tl,a,t),(tr,c,t),(bl,a,b),(br,c,b)):
        if q: pt(f,*q,(x,R),Y,z)
def winN(f,nm,tl,tr,bl,br,fl,y,t=None,b=None):      # facing north: left edge = east (larger x)
    t0,b0=('z2t','z2b') if fl==2 else ('z1t','z1b'); t=t or t0; b=b or b0; a,c=nm+'E',nm+'W'
    for q,X,z in ((tl,a,t),(tr,c,t),(bl,a,b),(br,c,b)):
        if q: pt(f,*q,X,(y,-R),z)
def winS(f,nm,tl,tr,bl,br,fl,y,t=None,b=None):
    t0,b0=('z2t','z2b') if fl==2 else ('z1t','z1b'); t=t or t0; b=b or b0; a,c=nm+'W',nm+'E'
    for q,X,z in ((tl,a,t),(tr,c,t),(bl,a,b),(br,c,b)):
        if q: pt(f,*q,X,(y,R),z)
def winE(f,nm,tl,tr,bl,br,fl,x):      # facing east: left = south
    t,b=('z2t','z2b') if fl==2 else ('z1t','z1b'); a,c=nm+'S',nm+'N'
    for q,Y,z in ((tl,a,t),(tr,c,t),(bl,a,b),(br,c,b)):
        if q: pt(f,*q,(x,-R),Y,z)
for n,a in dict(aN=-31.1,aS=-32.0,pN=-32.7,pS=-34.3,cN=-35.0,cS=-36,kN=-26.7,kS=-27.6,mN=-39.3,mS=-40.3).items(): U['W'+n]=a
for n,a in dict(eE=60.9,eW=59.9,cE=58.6,cW=57.5,wE=56.2,wW=55.2,qE=65.3,qW=63.7,rE=52.4,rW=50.8).items(): U['N'+n]=a
for n,a in dict(eE=60.9,eW=59.9,cE=58.6,cW=57.5,wE=56.2,wW=55.2,qE=65.3,qW=63.7,rE=52.4,rW=50.8).items(): U['S'+n]=a
for n,a in dict(aN=-31.1,aS=-32.0,pN=-32.7,pS=-34.3,cN=-35.0,cS=-36).items(): U['E'+n]=a
U['z2c']=50.8; U['z2k']=50.7; U['z1k']=49.2; U['zNb']=46.7; U['z2p']=53.25; U['z2pb']=51.1; U['z1sp']=46.85
# 912
f=912; pt(f,155,111,x2,y2,'zE'); pt(f,303,89,xb,yn,'zE'); pt(f,525,94,xa,yn,'zE'); pt(f,632,121,x1,y2,'zE'); pt(f,302,111,xb,y2,'zE')
winN(f,'Ne',(325,119),(357,120),(325,184),(360,184),2,yn); winN(f,'Nc',(402,120),(437,120),(410,199),(447,199),2,yn,b='z2c'); winN(f,'Nw',(479,121),(509,121),None,None,2,yn)
winN(f,'Ne',(326,247),(365,247),(327,340),(369,338),1,yn); winN(f,'Nw',(503,247),(537,247),None,(549,333),1,yn)
winN(f,'Nq',(203,137),(253,137),(196,197),(248,197),2,y2); winN(f,'Nq',(187,255),(244,256),(178,330),(239,334),1,y2); winN(f,'Nr',(557,144),(597,144),(572,200),(612,200),2,y2); winN(f,'Nr',(585,251),(632,251),(602,328),None,1,y2)
f=910; pt(f,38,32,x2,y2,'zE'); pt(f,188,22,xb,yn,'zE'); pt(f,388,47,xa,yn,'zE'); pt(f,483,72,x1,y2,'zE')
winN(f,'Ne',(207,53),(239,57),(205,115),(236,118),2,yn); winN(f,'Nc',(279,62),(310,65),(277,135),(308,137),2,yn,b='z2c'); winN(f,'Nw',(346,68),(372,72),None,(373,124),2,yn)
winN(f,'Ne',(202,175),(236,175),(200,248),(233,248),1,yn); winN(f,'Nw',(347,179),(375,181),None,None,1,yn)
winN(f,'Nq',(90,63),(140,64),(86,121),(135,123),2,y2); winN(f,'Nq',(79,175),(130,177),(73,245),(127,246),1,y2); winN(f,'Nr',(414,92),(449,95),(415,143),(453,146),2,y2); winN(f,'Nr',(418,186),(455,187),(421,243),(458,243),1,y2)
f=902; pt(f,204,90,xb,yn,'zE')
winN(f,'Ne',(214,110),(231,110),(213,141),(230,142),2,yn); winN(f,'Nc',(254,111),(272,112),(252,150),(271,150),2,yn,b='z2c'); winN(f,'Ne',(212,173),(230,173),None,(229,209),1,yn); winN(f,'Nw',(292,174),(307,174),(291,208),None,1,yn)
winN(f,'Nq',(145,107),(175,108),(143,142),(173,142),2,y2); winN(f,'Nq',(142,173),(171,173),(140,210),(169,210),1,y2)
f=300; pt(f,408,64,x1,y2,'zE'); pt(f,500,40,xw,yw1,'zE')
winW(f,'Wa',(522,60),(544,60),(524,107),(546,107),2,xw); winW(f,'Wa',(523,147),(547,147),(524,198),None,1,xw); winW(f,'Wp',(576,57),(614,57),(578,106),(617,106),2,xw); winW(f,'Wp',(578,146),(617,146),(578,198),(616,198),1,xw)
winW(f,'Wk',(441,79),(463,79),(441,128),(463,128),2,x1); winW(f,'Wk',(441,152),(464,151),(442,198),None,1,x1)
f=306; pt(f,431,59,xw,yw0,'zE')
winW(f,'Wk',(155,31),(192,38),(150,108),(187,114),2,x1); winW(f,'Wk',(149,150),(186,152),(145,227),(183,231),1,x1)
winW(f,'Wa',(288,31),(315,38),(286,97),(313,104),2,xw); winW(f,'Wa',(287,155),(314,158),(285,226),(313,226),1,xw); winW(f,'Wp',(345,51),(381,62),(345,109),(379,119),2,xw); winW(f,'Wp',(346,160),(381,163),(345,224),(380,225),1,xw); winW(f,'Wc',(404,71),(421,78),(403,122),(420,128),2,xw); winW(f,'Wc',(406,169),(424,170),(405,224),(422,224),1,xw)
f=286; pt(f,412,114,xw,yw0,'zE'); pt(f,488,117,x1,y1,'zE')
winW(f,'Wa',(325,144),(336,145),(325,168),(336,168),2,xw); winW(f,'Wp',(351,136),(372,134),(351,167),(372,166),2,xw); winW(f,'Wc',(389,134),(403,132),(389,164),(402,163),2,xw); winW(f,'Wa',(325,192),(336,192),(325,221),(336,221),1,xw); winW(f,'Wk',(306,151),(316,151),(306,180),(316,180),2,x1)
f=278; pt(f,478,140,xw,yw0,'zE'); pt(f,542,139,x1,y1,'zE'); pt(f,553,144,x1,y1,'zE',0.) if 0 else None
winW(f,'Wa',(412,161),(421,161),(412,178),(421,179),2,xw); winW(f,'Wp',(432,153),(449,153),(432,177),(448,177),2,xw); winW(f,'Wc',(463,152),(473,152),(462,175),(472,175),2,xw); winW(f,'Wk',(396,165),(404,165),(396,187),(404,187),2,x1); winW(f,'Wa',(412,197),(421,197),None,None,1,xw); winW(f,'Wc',(463,197),(473,197),None,None,1,xw); winW(f,'Wm',(509,152),(520,152),(510,179),None,2,x1)
f=930; pt(f,231,118,xe,yw1,'zE'); pt(f,163,147,xe,yw0,'zE'); pt(f,326,108,x2,y2,'zE')
winE(f,'Ea',(211,139),(221,139),(209,182),(219,180),2,xe); winE(f,'Ep',(186,153),(196,150),(183,188),(195,185),2,xe); winE(f,'Ea',(207,216),None,(204,261),(213,261),1,xe); winE(f,'Ep',(178,219),(189,218),(175,262),(187,261),1,xe); winE(f,'Ec',(160,223),None,(157,262),None,1,xe)
winN(f,'Nq',(358,215),(376,217),(356,261),(374,262),1,y2); winN(f,'Nq',(361,140),None,(360,180),(376,180),2,y2)
f=1240; pt(f,489,159,xb,ys,'zE'); pt(f,396,171,xa,ys,'zE'); pt(f,580,147,x2,y1,'zE')
winS(f,'Se',(465,175),(482,172),(467,205),(483,203),2,ys); winS(f,'Sc',(432,179),(447,177),None,None,2,ys); winS(f,'Sw',(402,184),(416,181),None,None,2,ys); winS(f,'Sq',(521,170),(549,166),(523,201),(551,198),2,y1); winS(f,'Sq',(528,229),(555,227),(528,264),(557,263),1,y1); winS(f,'Sr',(363,192),(384,189),None,None,2,y1)
G={}
SP=8.
GZ=json.load(open('gz.json')); GZ={int(k):a for k,a in GZ.items()}
for k in ('300','912'): G[int(k)]=P0[k]
G[306]=[35,-29,48.1,-5,6,55.5,0]; G[286]=[22,-43,48.1,15,5,55.5,0]; G[278]=[17,-48,47.9,25,6,55.5,0]; G[910]=[62,-10,48.0,-90,8,55.5,0]; G[902]=[62,-4,47.9,-85,8,55.5,0]; G[930]=[73,-12,47.6,-125,8,55.5,0]; G[1240]=[68,-66,47.6,115,6,55.5,0]
F=sorted(G); names=sorted(U); X0=np.array([U[n] for n in names]+[c for f in F for c in (G[f][:5]+[G[f][6]])]); nu=len(names); ix={n:i for i,n in enumerate(names)}
fr=np.array([F.index(o[0]) for o in O]); uv=np.array([[o[1],o[2]] for o in O],float)
def enc(q):
    return (ix[q],0.) if isinstance(q,str) else (ix[q[0]],q[1]) if isinstance(q,tuple) else (-1,q)
EI=np.array([[enc(q)[0] for q in o[3:6]] for o in O]); EO=np.array([[enc(q)[1] for q in o[3:6]] for o in O]); MS=[np.where(fr==i)[0] for i in range(len(F))]
NC=6*len(F); XF0=X0.copy()
def pts(X): return np.where(EI>=0,X[EI],0.)+EO
def proj(P,X):
    r=np.zeros((len(O),2))
    for i,f in enumerate(F): c=X[nu+6*i:nu+6*i+6]; m=MS[i]; r[m]=v.project(P[m],[c[0],c[1],c[2],c[3],c[4],55.5,c[5]],v.K1)[0]
    return r
PR=[]      # priors: (index, target, weight)
for i,f in enumerate(F):
    k=nu+6*i; PR+=[(k+5,0.,.3),(k+2,GZ[f]+1.68,8.)]
    if str(f) in P0: PR+=[(k,P0[str(f)][0],.5),(k+1,P0[str(f)][1],.5)]
PR+=[(ix[n],FP[n],SP) for n in FP]+[(ix[n],U[n],.05) for n in names if n not in FP]
pi=np.array([p[0] for p in PR]); pt_=np.array([p[1] for p in PR]); pw=np.array([p[2] for p in PR])
def cost(X): r=proj(pts(X),X)-uv; q=(r**2).sum(1); return (np.log1p(q/SC**2)*SC**2).sum()+((pw*(X[pi]-pt_))**2).sum(),r
X=X0.copy(); lam=1e-2; SC=20.; IT=int(sys.argv[2]) if len(sys.argv)>2 else 150
for it in range(IT):
    SC=max(2.,20*.85**it); c0,r=cost(X); w=1/(1+(r**2).sum(1)/SC**2); P=pts(X); b0=r+uv; J=np.zeros((len(O),2,len(X)))
    for a in range(3):
        Q=P.copy(); Q[:,a]+=.01; d=(proj(Q,X)-b0)/.01; m=EI[:,a]>=0; J[np.where(m)[0],:,EI[m,a]]+=d[m]
    for a in range(6):
        Y=X.copy(); h=.01; Y[nu+a::6]+=h; d=(proj(P,Y)-b0)/h
        for i in range(len(F)): J[MS[i],:,nu+6*i+a]=d[MS[i]]
    q_=np.sqrt(w); Jw=(J*q_[:,None,None]).reshape(-1,len(X)); A=Jw.T@Jw; g=Jw.T@(r*q_[:,None]).ravel(); np.add.at(A,(pi,pi),pw**2); np.add.at(g,pi,pw**2*(X[pi]-pt_))
    for _ in range(8):
        Y=X-SL.cho_solve(SL.cho_factor(A+lam*np.diag(np.diag(A)+1e-6)),g)
        if cost(Y)[0]<c0: X=Y; lam=max(lam*.3,1e-7); break
        lam*=5
r=proj(pts(X),X)-uv; d=np.linalg.norm(r,axis=1)
class s: cost=cost(X)[0]
print('E',E,'cost',round(s.cost,1),'median px',round(float(np.median(d)),2),'rms',round(float(np.sqrt((d**2).mean())),2))
for n in names: print(n,round(X[ix[n]],2),end='  ')
print()
C=dict(json.load(open('poses_b.json'))) if 0 else {}
for i,f in enumerate(F): c=X[nu+6*i:nu+6*i+6]; C[str(f)]=[round(float(q),3) for q in (c[0],c[1],c[2],c[3],c[4],55.5,c[5])]; print(f,C[str(f)],'med',round(float(np.median(d[fr==i])),2))
json.dump(C,open('poses_b.json','w'))
for k in np.argsort(-d)[:14]: print(O[k][0],O[k][1:3],O[k][3:6],np.round(r[k],1))
