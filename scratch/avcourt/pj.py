# pj.py VIEW x,y,z ... : pixel (4K) of world points
import sys,json,os; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F, numpy as np
F.LENS['oct23']=[40,0,0]; OVER=json.load(open(S+'avcourt/over.json')); _p=F.poses; F.poses=lambda f:{**_p(f),**{k.split(':')[1]:c for k,c in OVER.items() if k.split(':')[0]==f}}
f,s=F.view(sys.argv[1]); F.size(3840,2160); c=F.cam(f,s); P=np.array([list(map(float,a.split(','))) for a in sys.argv[2:]]); u=F.v.project(P,c)[0]
for a,q in zip(sys.argv[2:],u): print(a,np.round(q).astype(int))
