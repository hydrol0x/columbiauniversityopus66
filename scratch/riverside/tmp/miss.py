import sys;sys.path.insert(0,'riverside/scripts')
from ov import *
from gat import G
from shapely.ops import unary_union
B=box(-640,-700,-300,700);import pickle
E={}
for nm,T in G.items():
    c=T[:,:,:2].mean(1);m=(c[:,0]>-660)&(c[:,0]<-280)&(c[:,1]>-720)&(c[:,1]<720);P=shapely.polygons(T[m][:,:,:2].astype(float));P=P[shapely.is_valid(P)&(shapely.area(P)>1e-4)]
    U=shapely.union_all(shapely.set_precision(P,1e-3)) if len(P) else shapely.Polygon();E[nm]=U;print(nm,len(T),m.sum(),round(U.area),[round(v) for v in U.bounds] if not U.is_empty else '')
pickle.dump(E,open('riverside/raw/ground_union.pkl','wb'))
A=unary_union([g for k,g in E.items() if k not in('lawn',)])
for n in('roadbed','sidewalk','median','boardwalk','plazas','parking','openpark','openother'):
    for k,(g,p) in enumerate(layer(n)):
        q=g.buffer(0).intersection(B)
        if q.area<3: continue
        cov=q.intersection(A).area/q.area
        if cov<.9: print(n,k,p.get('sub_code') or p.get('sub_featur'),'area',round(q.area),'cov %.2f'%cov,[round(v) for v in q.bounds],p.get('street_nam') or p.get('park_name') or p.get('landuse') or '')
