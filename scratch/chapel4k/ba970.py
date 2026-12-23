import sys,numpy as np,json; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v; F.lens('tour'); F.size(3840,2160)
from scipy.optimize import least_squares
pj=json.load(open(S+'refvid/tour.poses.json')); p0=np.array(pj['970'])[[0,1,2,3,4,6]]; print(p0)
o=np.array([1000,950])
# z2 picture coordinates: bottom of the stone band (z=ZB 54.60) at corners, cornice, string
K=[((383,577),(92.37,-12.92,54.60)),((645,590),(92.37,-9.60,54.60)),((693,557),(95.03,-9.60,54.60)),((790,552),(95.75,-8.37,54.60)),((988,424),(102.74,-8.37,54.60)),((427,128),(92.37,-12.92,61.32)),((668,160),(92.37,-9.60,61.32)),((712,95),(95.03,-9.60,61.32))]
P=np.array([k[1] for k in K]); U=np.array([k[0] for k in K],float)+o; cam=lambda p:[p[0],p[1],p[2],p[3],p[4],55.5,p[5]]
print('solver',(v.project(P,cam(p0))[0]-U).round(0).tolist())
s=least_squares(lambda p:np.concatenate([((v.project(P,cam(p))[0]-U)/4).ravel(),(p-p0)/[3,3,1,3,3,1]]),p0,loss='soft_l1'); c=cam(s.x); print(s.x.round(2)); print((v.project(P,c)[0]-U).round(0).tolist())
C=np.array(c[:3])
for n,u,w,ax,val in [('lozenge',468,507,0,92.37),('pipe',476,530,0,92.45),('square',556,512,0,92.37),('pipeUp',498,300,0,92.45),('headTop',513,130,0,92.45),('headBot',510,175,0,92.45),('stringT',560,142,0,92.37),('corniceTop',560,72,0,92.8),('corniceBot',560,100,0,92.4),('ringTop',395,235,1,-12.75),('ringOut',375,400,1,-12.75),('choirpipe',935,500,1,-8.45),('choirhead',932,310,1,-8.45),('blockTop',560,392,0,92.42)]:
    p=v.unproject(np.array([[u+o[0],w+o[1]]],float),np.array([1.]),c)[0]; d=p-C; t=(val-C[ax])/d[ax]; q=C+d*t; print(f'{n:14}',q.round(2))
