import json,math,numpy as np
from ba import ray,raw,proj
C={k:np.array(v) for k,v in json.load(open('/tmp/claude-0/s/948675706019/scratchpad/sipa4k/ba.json'))['c'].items()}
def on(f,u,v,ax,val):
    if f.startswith('oct'): u,v=raw(u,v)
    c=C[f]; d=ray(c,u,v); i='xyz'.index(ax); return np.round(c[:3]+d*(val-c[i])/d[i],2)
def M(*a):
    A=np.zeros((3,3)); b=np.zeros(3); R=[]
    for f,u,v in a:
        if f.startswith('oct'): u,v=raw(u,v)
        c=C[f]; d=ray(c,u,v); Q=np.eye(3)-np.outer(d,d); A+=Q; b+=Q@c[:3]; R.append((c[:3],d))
    X=np.linalg.solve(A,b); return X.round(2),[round(float(np.linalg.norm(np.cross(X-p,d))),2) for p,d in R]
