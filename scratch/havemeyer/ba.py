import numpy as np
from scipy.optimize import least_squares
X0,X1,Y0=-117.77,-54.74,73.95
CU={'A':{'SW':926,'Wp':1290,'Wr':1404,'Ep':2154,'SE':3036,'NE':4085},'B':{'SW':469,'Wp':715,'Wr':881,'Ep':1345,'SE':2074,'NE':4188}}
V={'A':{'SE':(3045,'E',1536,1945,2669),'NE':(4075,'E',1799,2114,2671),'SW':(933,'S',2107,2328,2716),'Wp':(1298,'R',2013,2264,2708),'Wr':(1396,'R',2023,2271,2707),'Ep':(2164,'S',1771,2103,2688)},
   'B':{'SE':(2080,'E',1405,1997,3050),'NE':(4180,'E',1761,2231,3066),'SW':(473,'S',2313,2594,3093),'Wp':(725,'R',2176,2505,3087),'Wr':(872,'R',2188,2513,3087),'Ep':(1352,'S',1811,2263,3069)}}
SZ={'A':(5144,4031),'B':(5085,4066)}
# params: yn,dr,xw,xe, z1,zm (zl=0) ; per cam: cx,cy,cz,yaw,roll,f,u0,v0
def basis(c): return np.array([np.cos(c[3]),np.sin(c[3])]),np.array([np.sin(c[3]),-np.cos(c[3])])
def ray(c,u,v0=None):
    F,R=basis(c); return F+R*(u-c[6]*1000)/(c[5]*1000)
def hit(c,u,plane,p):
    d=ray(c,u); o=c[:2]
    if plane=='E': t=(X1-o[0])/d[0]
    elif plane=='S': t=(Y0-o[1])/d[1]
    elif plane=='R': t=(p[2]-o[0])/d[0]
    elif plane=='C': t=(Y0+p[1]-o[1])/d[1]
    else: t=(plane[1]-o[0 if plane[0]=='x' else 1])/d[0 if plane[0]=='x' else 1]
    return o+d*t,t     # t = depth along the axis
def uv(c,x,y,z):
    F,R=basis(c); d=np.array([x,y])-c[:2]; dep=d@F; a=c[5]*1000*(d@R)/dep; b=-c[5]*1000*(z-c[2])/dep; return c[6]*1000+a-c[4]*b*0, c[7]*1000+b+c[4]*a
def zof(c,u,v,plane,p): q,t=hit(c,u,plane,p); a=u-c[6]*1000; return c[2]-(v-c[7]*1000-c[4]*a)*t/(c[5]*1000),q
def split(p): return p[:6],[p[6:14],p[14:22]]
def corners(q): yn,dr,xw,xe=q[:4]; return {'SW':(X0,Y0),'SE':(X1,Y0),'Wp':(xw,Y0),'Wr':(xw,Y0+dr),'Ep':(xe,Y0),'NE':(X1-.05,yn)}
def res(p,full=False):
    q,C=split(p); P=corners(q); r=[(q[0]-99)/1.5,(q[1]-2.3)/.3,(q[2]+100.2)/.3,(q[3]+72.1)/.3]; out={}
    Z=(q[4],q[5],0)
    for k,c in zip('AB',C):
        for n,u in CU[k].items(): e=uv(c,*P[n],0)[0]-u; r.append(e/2); out[k,n,'u']=round(float(e),1)
        for n,(u,pl,*vs) in V[k].items():
            pt,_=hit(c,u,pl,q)
            for z,v in zip(Z,vs): e=uv(c,*pt,z)[1]-v; r.append(e/1.); out[k,n,round(float(z),1)]=round(float(e),1)
        r+=[(c[6]-SZ[k][0]/2000)/.15,c[4]/.02]
    return out if full else np.array(r)
if __name__=='__main__':
    o=np.load('cam2.npy'); A=o[4:9];B=o[9:14]
    p0=np.r_[o[:4],15,10,  A[0],A[1],.5,A[2],0,A[3],A[4],2.75, B[0],B[1],.5,B[2],0,B[3],B[4],3.15]
    s=least_squares(res,p0,loss='soft_l1',max_nfev=20000,x_scale=np.r_[1,1,1,1,1,1,[1,1,1,.01,.01,.1,.1,.1]*2]); p=s.x; print(s.cost,p[:6]); 
    for c in split(p)[1]: print([round(float(v),4) for v in c])
    for k,v in res(p,True).items(): print(k,v,end=' | ')
    np.save('ba.npy',p)
