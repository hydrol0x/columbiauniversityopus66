import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import probe as P, numpy as np, cv2, os, json
S=P.S; T={int(float(k)):x for k,x in json.load(open(S+'poses_pool.json')).items()}; M=['HERRINGBONE','DECKBRICK','HEX','SLAB','STEP','GRANITE','SIDEWALK','ASPHALT','AGGREGATE','KERB','LAWN']; R={0:{},1:{}}
sc={int(float(l.split()[0])):float(l.split()[2]) for l in open(S+'full2/scores.txt')}
ks=[k for k in sc if sc[k]<.68 and os.path.exists(S+f'full3/{k:04d}.npz')]
for g,D in enumerate(('full2','full3')):
    for k in ks:
        i=cv2.imread(S+f'{D}/{k:04d}.jpg'); w=type('w',(),{})(); w.id=np.load(S+f'{D}/{k:04d}.npz')['id']; w.rgb=i[:,640:]
        for x,z in P.bins(i[:,:640],w,M,T[k]).items(): R[g].setdefault(x,[]).append(z)
for n in M:
    for g in (0,1): print('%-12s'%(n if g==0 else ''),'before' if g==0 else 'after ','  '.join('%+.2f/%+.2f(%2d)'%(*np.median(np.array(R[g][n,j]),0),len(R[g][n,j])) if (n,j) in R[g] else ' '*15 for j in range(6)))
