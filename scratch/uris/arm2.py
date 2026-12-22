import json,numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
from orth import v
old={"372":[22.43,40.69,48.09,128.04,7.96,55.5,-.42],"374":[19.65,40.47,48.01,141.77,6.37,55.5,-.62],"380":[11.58,40.16,48.19,100.74,21.67,55.5,-1.17],"382":[8.5,39.93,48.03,138.66,8.99,55.5,-.82]}
new=json.load(open('poses5.json')); C={int(k):((np.array(old[k])+np.array(new[k]))/2).tolist() for k in old}; json.dump({str(k):[round(a,3) for a in c] for k,c in C.items()},open('poses6.json','w'))
pt={'A':{372:(136.5,205),374:(248,195),380:(43,261.5),382:(355,204)},'B':{372:(126,212),374:(240,198),380:(20,268),382:(341,200)},'C':{380:(12,297),382:(330,229)}}
ln=[('A',372,(160,218)),('A',374,(271,209.5)),('A',380,(80,292)),('A',382,(388,223)),('D',380,(75,318)),('D',382,(385,250)),('C',380,(35,315)),('C',380,(60,335)),('C',382,(350,243)),('C',382,(373,262))]
P=lambda X,s: v.project(np.atleast_2d(X),C[s],v.K1)[0]
def geo(q):
    R=Ro.from_euler('zyx',q[3:6]).as_matrix(); E=q[:3]; ax,u,w=R[:,0],R[:,1],R[:,2]; h=q[6]/2
    return dict(A=E+h*(u+w),B=E+h*(-u+w),C=E+h*(-u-w),D=E+h*(u-w)),ax
def res(q,full=False):
    c,ax=geo(q); r=[]
    for k,o in pt.items():
        for s,uv in o.items(): r+=list((P(c[k],s)[0]-uv)*(1 if k!='C' else .7))
    for k,s,uv in ln:
        a,b=P(np.array([c[k]+ax*.3,c[k]+ax*2]),s); d=(b-a)/np.linalg.norm(b-a); r.append(d[0]*(uv[1]-a[1])-d[1]*(uv[0]-a[0]))
    return np.r_[r,(q[6]-1.25)/.05,(q[0]+3.2)/.5,(q[1]-52)/.7,(q[3]-.35)/.25,(q[4]-.6)/.3]
best=None
for y in (.35,):
    for p in (.3,.7):
        for ro in (-1.2,-.6,0,.6,1.2,2,-2,3):
            for order in (0,):
                s=least_squares(res,[-3.2,51.8,48.8,y,p,ro,1.25],loss='soft_l1',f_scale=1.5,max_nfev=80)
                if best is None or s.cost<best.cost: best=s
c,ax=geo(best.x); print('cost',best.cost,'q',np.round(best.x,2),'axis',np.round(ax,2)); print({k:np.round(a,2).tolist() for k,a in c.items()}); print(np.round(res(best.x),1))
