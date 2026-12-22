"""pickd.py VIEW pairs.txt [nosave]: lines 'name fu fv ou ov [w]' in displayed px of o<view>/pair.jpg (ours v already minus the film's height); solves the camera from our z-buffer points"""
from pnp import *
import json
V,T=sys.argv[1:3]; k=2160/1022.; f,s=F.view(V); D=S+'halls/o'+s; z=np.load(D+'/z.npy'); c0=np.array(json.load(open(D+'/cam.json'))); N=[];P=[];px=[];W=[]
for l in open(T):
    a=l.split()
    if not a or a[0][0]=='#': continue
    fu,fv,ou,ov=[float(q)*k for q in a[1:5]]; zz=float(z[int(ov),int(ou)]); P.append(v.unproject(np.array([[ou,ov]]),np.array([zz]),list(c0))[0]); px.append((fu,fv)); N.append(a[0]); W.append(float(a[5]) if len(a)>5 else 1)
P=np.array(P); px=np.array(px); W=np.array(W)[:,None]; w=np.array([1,1,1,2,2,8,3])
r=least_squares(lambda d:np.concatenate([((proj(P,c0+d)-px)*W).ravel()/4,d*w*.3]),np.zeros(7),loss='soft_l1'); c=c0+r.x; print(V,'offset',r.x.round(2)); q=proj(P,c)-px
for n,p,e in zip(N,P,q): print('%-10s'%n,p.round(2),e.round(0))
print(c.round(3).tolist())
if len(sys.argv)<4: json.dump(c.tolist(),open(D+'/cs.json','w')); m=json.load(open(S+'halls/mypose.json')); m[s]=c.tolist(); json.dump(m,open(S+'halls/mypose.json','w'))
