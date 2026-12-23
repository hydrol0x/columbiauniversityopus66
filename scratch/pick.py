import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import probe as P, numpy as np, os
S=P.S; R=[]
for l in open(S+'full2/scores.txt'):
    q=l.split(); k=int(float(q[0])); e=float(q[2])
    if e>.64 or not os.path.exists(S+f'full2/{k:04d}.npz'): continue
    m=np.load(S+f'full2/{k:04d}.npz')['id'][...,0].astype(int)-1; R.append((k,e,[(m==P.names.index(n)).mean() for n in ('HERRINGBONE','HEX','SLAB','LIMESTONE','BRICK_HALL')]))
for j in range(3): print([(k,round(e,2),round(f[j],2)) for k,e,f in sorted(R,key=lambda r:-r[2][j]*min(1,(r[2][3]+r[2][4])*8))[:14]])
