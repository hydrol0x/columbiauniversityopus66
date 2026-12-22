import sys;sys.path.insert(0,'riverside/scripts')
from ov import *
from shapely.ops import unary_union
import pickle
E=pickle.load(open('riverside/raw/ground_union.pkl','rb'));B=box(-640,-700,-300,700)
hard=unary_union([E[k].buffer(0) for k in('road','sidewalk','curb','brick','parkpath','median','crosswalk','paint') if not E[k].is_empty]).buffer(.02)
v=V(-600,-700,-290,700,2,50)
v.fill(hard,(0,200,0),.35)
for n in('roadbed','sidewalk','median','boardwalk','plazas','parking','openother'):
    for k,(g,p) in enumerate(layer(n)):
        q=g.buffer(0).intersection(B)
        if q.area<3: continue
        cov=q.intersection(hard).area/q.area
        if cov<.9: print(n,k,p.get('sub_code') or p.get('sub_featur'),'area',round(q.area),'cov %.2f'%cov,[round(v) for v in q.bounds],p.get('street_nam') or '');m=q.difference(hard);v.fill(m,{'roadbed':(0,0,255),'sidewalk':(0,255,255),'median':(255,0,255)}.get(n,(255,128,0)),.45)
I=v.I;cv2.imwrite('riverside/tmp/a.jpg',np.hstack([I[:1400],I[1400:]]))
