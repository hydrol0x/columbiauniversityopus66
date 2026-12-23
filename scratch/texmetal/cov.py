# cov.py MAT[,MAT] : frames with most pixels of a material, and closest distance
import sys,glob,re,os,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'
names=[]
for t in re.search(r'enum Mat[^{]*\{(.*?)\}',re.sub(r'//.*','',open('src/world.h').read()),re.S).group(1).split(','):
    n=t.split('=')[0].strip()
    if n and n not in('M_LAYERS','M_COUNT'): names.append(n)
W=['M_'+m for m in sys.argv[1].split(',')]; R={m:[] for m in W}
for f in sorted(glob.glob(S+'full/[0-9]*.npz')):
    n=np.load(f); ids=n['id'].reshape(360,640,-1)[...,0].astype(int)-1; z=n['z']/50.
    for m in W:
        q=ids==names.index(m); c=q.sum()
        if c>40: R[m].append((c,int(os.path.basename(f)[:-4]),round(float(np.percentile(z[q],10)),1)))
for m in W:
    r=sorted(R[m],reverse=True); print(m,'frames',len(r)); print('  by area:',' '.join(f'{s}:{c}@{z}m' for c,s,z in r[:16])); print('  closest:',' '.join(f'{s}:{c}@{z}m' for c,s,z in sorted([x for x in r if x[0]>150],key=lambda t:t[2])[:12]))
