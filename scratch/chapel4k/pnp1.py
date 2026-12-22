import sys,numpy as np,json; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v; F.size(3840,2160)
from scipy.optimize import least_squares
Y0=8.80
obs=[((1087.8,1027.),'a','B'),((2373.7,1036.8),'c','B'),((2389.5,1973.5),'c',46.81),((707.4,1027.),0.,'B'),((2806,1612.5),18.2,None),((2822.5,1880),18.2,None),((1037.9,1699),'a',None)]
def un(p): cam=[p[0],p[1],p[2],p[3],p[4],p[5],p[6]]; return cam,p[7],p[8]
def res(p):
    cam,ZB,a=un(p); r=[]
    for (u,w),x,z in obs:
        X={'a':a,'c':18.2-a}.get(x,x)
        if z is None:
            # line constraint: vertical line through X, compare u at row w
            P=np.array([[65.65,Y0-X,46.],[65.65,Y0-X,56.]]); q,_=v.project(P,cam); t=(w-q[0,1])/(q[1,1]-q[0,1]); r.append(q[0,0]+t*(q[1,0]-q[0,0])-u)
        else:
            Z=ZB if z=='B' else z; q,_=v.project(np.array([[65.65,Y0-X,Z]]),cam); r+=[q[0,0]-u,q[0,1]-w]
    r+=[(p[2]-47.2)*30]
    return r
best=None
for f in (40,50,60):
    for x in (40,46): 
        s=least_squares(res,[x,0,47.3,0,12,f,0,54.6,3.48],x_scale=[1,1,1,1,1,2,1,.1,.1]); 
        if best is None or s.cost<best.cost: best=s
print(best.x.round(3),best.cost); print(np.round(best.fun,2))
json.dump({'oct23:1344':list(best.x[:7])},open(S+'chapel4k/poses.json','w'))
