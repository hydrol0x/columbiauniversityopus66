import numpy as np,json,shapely
from shapely.ops import unary_union
A=np.load('riverside/raw/pts.npy',mmap_mode='r');H=np.load('riverside/raw/hag.npy',mmap_mode='r');P=[]
for a in range(0,len(A),4000000):
    q=np.array(A[a:a+4000000]);h=np.array(H[a:a+4000000]);m=(q[:,0]>-568)&(q[:,0]<-486)&(h>.4)&(h<1.05)&(q[:,3]!=7)&(abs(q[:,1])<700);P.append(np.c_[q[m][:,:2],h[m]])
P=np.concatenate(P);o=np.argsort(P[:,1]);P=P[o]
R=json.load(open('riverside/out/riverside.json'));pk={p['name']:unary_union([shapely.Polygon(r[0],r[1:]) for r in p['polys']]) for p in R['parkway']}
W,E_,Rm=pk['Henry Hudson Parkway northbound'],pk['Henry Hudson Parkway southbound'],pk['exit ramp to W 125th St']
def ed(g,y):
    q=g.intersection(shapely.LineString([(-640,y),(-300,y)]));return None if q.is_empty else (q.bounds[0],q.bounds[2])
for nm,g,s in(('west cw W edge',W,0),('west cw E edge',W,1),('east cw W edge',E_,0),('east cw E edge',E_,1),('ramp W',Rm,0),('ramp E',Rm,1)):
    print(nm)
    for y0 in range(-700,700,100):
        pro=np.zeros(24);nb=0
        for y in np.arange(y0,y0+100,1.):
            e=ed(g,y)
            if e is None: continue
            nb+=1;a,b=np.searchsorted(P[:,1],(y,y+1));d=(P[a:b,0]-e[s]);k=((d+3)/.25).astype(int);k=k[(d>-3)&(d<3)];pro[np.unique(k)]+=1
        if nb>30: print('  ',y0,' '.join('%2d'%(9.9*v/nb) for v in pro))
