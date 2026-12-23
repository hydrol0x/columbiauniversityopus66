import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import probe as P, numpy as np, cv2, os, json
S=P.S; T={int(float(k)):x for k,x in json.load(open(S+'poses_pool.json')).items()}; R=[]
for l in open(S+'full2/scores.txt'):
    q=l.split(); k=int(float(q[0]))
    if float(q[2])>.66: continue
    i=cv2.imread(S+f'full2/{k:04d}.jpg'); w=type('w',(),{})(); w.id=np.load(S+f'full2/{k:04d}.npz')['id']; w.rgb=i[:,640:]
    for (n,j),z in P.bins(i[:,:640],w,sys.argv[1:],T[k]).items():
        m=(w.id[...,0].astype(int)-1==P.names.index(n)); R.append((n,k,j,round(z[0],2),round(z[1],2),int(m.sum())))
for n in sys.argv[1:]: print(n,[r[1:] for r in sorted(R,key=lambda r:-r[5]) if r[0]==n][:14])
