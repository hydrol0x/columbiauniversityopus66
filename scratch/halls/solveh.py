"""camera from world points: solveh.py VIEW file.txt  (lines: fu fv X Y Z  in displayed px of pair.jpg; k = full px per displayed px)"""
from pnp import *
import json
V=sys.argv[1]; k=float(sys.argv[3]); L=[[float(q) for q in l.split()[:5]] for l in open(sys.argv[2]) if l.strip() and l[0]!='#']; px=np.array([l[:2] for l in L])*k; P=np.array([l[2:] for l in L]); f,s=F.view(V); c0=np.array(F.poses(f)[s][:7],float)
w=np.array([1,1,1,2,2,8,3]); r=least_squares(lambda d:np.concatenate([(proj(P,c0+d)-px).ravel()/4,d*w*.3]),np.zeros(7),loss='soft_l1'); c=c0+r.x; print(V,'offset',r.x.round(2)); print('resid',(proj(P,c)-px).round(0).astype(int).tolist()); print(c.round(3).tolist())
if f=='tour': m=json.load(open(S+'halls/mypose.json')); m[s]=c.tolist(); json.dump(m,open(S+'halls/mypose.json','w'))
