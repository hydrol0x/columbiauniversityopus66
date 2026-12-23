from kidfit import *
a=lambda u,w:((1050+u/3.397)*1.92,(600+w/3.397)*1.92)
c=lambda u,w:((555+u*1.263/4)*1.92,(520+w*1.263/4)*1.92)
x=-117.77; p=[]
def win(q,hw,z0,z1,u0,u1,w1,w0):
    p.extend([((x,q+hw,z1),a(u0,w1)),((x,q-hw,z1),a(u1,w1)),((x,q+hw,z0),a(u0,w0)),((x,q-hw,z0),a(u1,w0))])
win(93.32,.75,59.34,62.27,577,660,966,1121); win(79.29,.75,59.34,62.27,1350,1433,960,1119); win(86.30,.75,53.82,57.17,963,1057,1246,1427); win(86.30,.75,47.80,51.47,968,1067,1549,1757)
p+=[((x,73.95,63.0),a(1692,914)),((x,98.64,63.0),a(326,916)),((x,93.32,65.35),a(615,789)),((x,79.29,65.35),a(1388,782)),((-118.36,73.37,67.48),a(1727,690))]
n=len(p); q=[]
# Chandler: window (bay, storey) edges
SZ=(47.72,52.68,57.32,60.86,64.30); HZ=(51.10,55.82,59.56,63.02,66.02)
W={(1,4):(325,395,971,1054),(7,4):(1322,1396,952,1040),(1,3):(326,401,1121,1226),(7,3):(1326,1398,1104,1210),(1,2):(328,401,1302,1414),(7,2):(1330,1401,1285,1395),(1,1):(330,403,1495,1657),(7,1):(1333,1405,1478,1640),(4,1):(832,903,1486,1646),(4,3):(824,901,1112,1217)}
P=np.array([k[0] for k in p],float); U=np.array([k[1] for k in p],float)
def pr(A,C,kk):
    r=(A-np.array(C[:3]))@v.basis(C[3],C[4],C[6]).T; z=r[:,2]; xy=r[:,:2]/np.maximum(z,1e-3)[:,None]; r2=(xy**2).sum(-1,keepdims=True); return xy*(1+kk*r2)*v.focal(C[5])+[1920,1080]
def cc(s): return [s[0],s[1],s[2],s[3]*10,s[4]*10,s[6]*10,s[5]*10]
def res(s,full=False):
    ax,pi,xp,hw=s[8:12]; dz=s[12]; r=[pr(P,cc(s),s[7])-U]
    for (b,t),(u0,u1,w1,w0) in W.items():
        y=ax-(b-4)*pi; A=np.array([(xp,y+hw,HZ[t]+dz),(xp,y-hw,HZ[t]+dz),(xp,y+hw,SZ[t]+dz),(xp,y-hw,SZ[t]+dz)]); r.append(pr(A,cc(s),s[7])-np.array([c(u0,w1),c(u1,w1),c(u0,w0),c(u1,w0)]))
    return r if full else np.concatenate([np.array(r).ravel() if 0 else np.concatenate([k.ravel() for k in r]),[ (s[10]+117.8)*30]])/5
s0=[-171.8,104.6,80.3,.313,.234,.07,6.73,-.025,118.25,3.23,-117.8,.72,0]
s=least_squares(res,s0,loss='soft_l1'); print('cam',[round(float(k),3) for k in cc(s.x)],'k',round(s.x[7],4),'axis',s.x[8:13].round(3),'cost',s.cost); 
for r in res(s.x,True): print(r.round(0).tolist())
C=cc(s.x)
# where things of Chandler land: solve y,z on planes from picture points
def ray(u,w):
    xy=(np.array([u,w])-[1920,1080])/v.focal(C[5]); q=xy.copy()
    for _ in range(20): q=xy/(1+s.x[7]*(q@q))
    B=v.basis(C[3],C[4],C[6]); d=q[0]*B[0]+q[1]*B[1]+B[2]; return np.array(C[:3]),d
def at(u,w,X): o,d=ray(*c(u,w)); t=(X-o[0])/d[0]; g=o+d*t; return round(g[1],2),round(g[2],2)
import pickle; pickle.dump((C,float(s.x[7])),open('ph2.pkl','wb'))
for n,u,w,X in [('low N corner',69,1200,-117.84),('low S corner',1666,1200,-117.84),('pier1 r',124,1200,-117.84),('pier2 l',258,1200,-117.84),('pier2 r',312,1200,-117.84),('pier3 l',1414,1200,-117.84),('pier3 r',1468,1200,-117.84),('pier4 l',1600,1200,-117.84),
 ('eave N tip',60,488,-118.0),('eave S tip',1638,470,-118.0),('gutter N',22,925,-118.35),('gutter S',1680,905,-118.35),('crest top',960,868,-118.3),('gutter bottom',960,925,-118.35),('up pil1 l',84,700,-117.5),('up pil1 r',124,700,-117.5),('up pil2 l',248,700,-117.5),('up pil2 r',292,700,-117.5),('up pil3 l',1413,700,-117.5),('up pil3 r',1458,700,-117.5),('up pil4 l',1580,700,-117.5),('up pil4 r',1624,700,-117.5),
 ('string top',960,1068,-117.9),('string bot',960,1100,-117.8),('arch top',854,560,-117.3),('arch spr',854,600,-117.3),('sash bottom upper',854,690,-117.3),('spandrel bottom',854,762,-117.3),('sill arcade',854,862,-117.3),('eave top',854,468,-118.0),('eave bot copper',854,478,-118),('frieze bot',935,520,-117.6),('imp',935,606,-117.5),('disc',935,553,-117.5),('disc l',918,553,-117.5),('disc r',953,553,-117.5),('hole l',832,497,-117.6),('hole r',876,497,-117.6),('hole t',854,488,-117.6),('hole b',854,507,-117.6),('loz0',867,1690,-117.7),('loz1',865,1442,-117.7),('loz2',861,1257,-117.7),('loz l',850,1690,-117.7),('loz r',886,1690,-117.7)]: print(n,at(u,w,X))
