"""pick.py VIEW DIR PLANE pairs fu,fv,ou,ov ... : solve the camera of VIEW from pairs of pixels (film, ours) where ours is read off DIR/z.npy + cam.json; writes DIR/cs.json and mypose.json"""
from pnp import *
import json,os
V,D=sys.argv[1:3]; z=np.load(D+'/z.npy'); c0=np.array(json.load(open(D+'/cam.json'))); P=[];px=[]
for a in sys.argv[3:]:
    fu,fv,ou,ov=[float(q) for q in a.split(',')]; zz=float(z[int(ov),int(ou)]); p=v.unproject(np.array([[ou,ov]]),np.array([zz]),list(c0))[0]; P.append(p); px.append((fu,fv))
P=np.array(P); px=np.array(px); w=np.array([1,1,1,2,2,8,3])
r=least_squares(lambda d:np.concatenate([(proj(P,c0+d)-px).ravel()/4,d*w*.3]),np.zeros(7),loss='soft_l1'); c=c0+r.x; print('offset',r.x.round(2)); print('resid',(proj(P,c)-px).round(0).tolist()); print(c.round(3).tolist())
f,s=F.view(V); json.dump(c.tolist(),open(D+'/cs.json','w'))
if f=='tour': m=json.load(open(S+'halls/mypose.json')); m[s]=c.tolist(); json.dump(m,open(S+'halls/mypose.json','w'))
