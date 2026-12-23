import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import probe as P, numpy as np, cv2, os, json
S=P.S; T={int(k):x for k,x in json.load(open(S+'fulld/poses.json')).items()}; R=[]
from glob import glob
for l in open(S+'fulld/scores.txt'):
    q=l.split(); k=int(float(q[0]))
    if float(q[2])>.7: continue
    i=cv2.imread(S+f'fulld/{k}.jpg'); w=type('w',(),{})(); w.id=np.load(S+f'fulld/{k}.npz')['id']; w.rgb=i[:,640:]
    for (n,j),z in P.bins(i[:,:640],w,sys.argv[1:],T[k]).items():
        m=(w.id[...,0].astype(int)-1==P.names.index(n)); R.append((n,k,j,round(z[0],2),round(z[1],2),int(m.sum())))
for n in sys.argv[1:]: print(n,[r[1:] for r in sorted(R,key=lambda r:-r[5]) if r[0]==n][:14])
