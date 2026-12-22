# joint fit of the four rows of College Walk lamps (west beds) and the cameras of the dusk frames
import numpy as np,post as p,vote as vt; from scipy.optimize import least_squares
v=p.v; FR=[2120,2122,2152,2154,2156,2162,2164,2174,2176]; ROW=[-95.6,-100.6,-109.3,-114.3]; HG=4.88
B={s:[b for b in vt.blobs(s) if b[2]>=6 and b[1]<212 and .3*b[2]+3>0] for s in FR}
def lamps(q):
    o=[]
    for r,y in enumerate(ROW):
        a,sp=q[r],q[4]
        for k in range(-1,6):
            x=a+sp*k
            if -113.5<x<-48.5: o.append((x,y,p.gz(x,y)+HG))
    for x,y in ((-37,-100.5),(-23.4,-95.8),(-10,-100.3),(-37,-114.2),(-23.3,-109.2),(-10.1,-113.9)): o.append((x,y,p.gz(x,y)+HG))
    return np.array(o)
def res(c,s,L,full=False):
    cam=[c[0],c[1],c[2],c[3],c[4],55.5,p.P[str(s)][6]]; uv,z=v.project(L,cam,v.K1); ok=(z>2)&(z<60); r=[]
    for b in B[s]:
        w=min(1,b[2]/12.); d=np.hypot(uv[ok,0]-b[0],(uv[ok,1]-b[1])*1.) if ok.any() else np.array([99.]); r.append(w*min(d.min(),25.)/4.)
    c0=p.P[str(s)]; return np.r_[r,(c[0]-c0[0])/2.5,(c[1]-c0[1])/.8,(c[2]-p.gz(c[0],c[1])-1.68)/.08,(c[3]-c0[3])/2.5,(c[4]-c0[4])/1.]
def pose(s,L):
    c0=p.P[str(s)]; b=None
    for dx in (-3,-1.5,0,1.5,3):
        for dw in (-2,0,2):
            q=least_squares(res,[c0[0]+dx,c0[1],p.gz(c0[0],c0[1])+1.68,c0[3]+dw,c0[4]],args=(s,L),loss='soft_l1',max_nfev=40)
            if b is None or q.cost<b.cost: b=q
    return b
import itertools,sys
best=None; rng=np.random.RandomState(1); init=[-98.1,-109.4,-105.6,-98.0,13.3]
cand=[init]+[[-98.1+rng.uniform(-3,3),-109.4+rng.uniform(-5,5),-105.6+rng.uniform(-3,3),-98.+rng.uniform(-3,3),13.3+rng.uniform(-.7,.7)] for _ in range(int(sys.argv[1]))]
def cost(q): L=lamps(q); return sum(pose(s,L).cost for s in FR)
R=[]
for q in cand: R.append((cost(q),q)); 
R.sort(key=lambda t:t[0]); 
for c,q in R[:6]: print(round(c,1),np.round(q,1))
c,q=R[0]; q=list(q)
for it in range(2):
    for k,st in ((0,.8),(1,.8),(2,.8),(3,.8),(4,.2)):
        for d in (-st,st):
            t=list(q); t[k]+=d; e=cost(t)
            while e<c-.02: c,q=e,t; t=list(q); t[k]+=d; e=cost(t)
print('final',round(c,1),np.round(q,2)); L=lamps(q); print(np.round(L[:,:2],1).tolist())
import json; json.dump(dict(q=list(map(float,q)),pose={s:list(map(float,pose(s,L).x)) for s in FR}),open('cw.json','w'))
for s in FR: b=pose(s,L); print(s,round(b.cost,2),np.round(b.x,1),'n',len(B[s]))
