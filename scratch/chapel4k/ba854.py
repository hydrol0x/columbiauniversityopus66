import sys,numpy as np,json; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v; F.lens('tour'); F.size(3840,2160)
from scipy.optimize import least_squares
pj=json.load(open(S+'refvid/tour.poses.json')); p0=np.array(pj['854'])[[0,1,2,3,4,6]]; print(p0)
yN=12.32; m=86.455; L=92.37; R=80.54
K=[((997,1180),(L+.05,yN+.05,57.56)),((1960,1263),(R-.05,yN+.05,57.56)),((1253,1268),(m+2.94,yN-.12,56.86)),((1735,1303),(m-2.94,yN-.12,56.86)),((1525,1060),(m,yN-.12,59.80))]
P=np.array([k[1] for k in K]); U=np.array([k[0] for k in K],float); cam=lambda p:[p[0],p[1],p[2],p[3],p[4],55.5,p[5]]
s=least_squares(lambda p:np.concatenate([((v.project(P,cam(p))[0]-U)/4).ravel(),(p-p0)/[.5,.5,.15,1,1,1]]),p0,loss='soft_l1'); c=cam(s.x); print(s.x.round(2)); print((v.project(P,c)[0]-U).round(0).tolist())
C=np.array(c[:3])
for n,u,w,y in [('stringL',1051,902,yN+.03),('stringR',1967,1010,yN+.03),('apexBrick',1560,778,yN-.08),('apexStoneTop',1565,718,yN+.5),('ringCrownOut',1507,943,yN),('ringCrownIn',1510,995,yN),('capTopL',1044,835,yN+.45),('capInnerL',1199,847,yN+.45),('capInnerR',1860,934,yN+.45),('capOuterR',1990,945,yN+.45),('rakeTipR',2002,936,yN+.5),('strip inL',1165,900,yN),('strip inR',1874,980,yN),('capBotL',1055,868,yN+.05),('ringOutL',1140,1185,yN),('ringOutR',1855,1255,yN),('ringInL',1195,1200,yN),('ringInR',1795,1250,yN),('eaveTopApex',1565,718,yN+.5)]:
    p=v.unproject(np.array([[u,w]],float),np.array([1.]),c)[0]; d=p-C; t=(y-C[1])/d[1]; q=C+d*t; print(f'{n:14}',(q[0]-m).round(2),q[2].round(2))
