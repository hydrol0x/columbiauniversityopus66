import glob,os,re,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; names=[]
for t in re.search(r'enum Mat[^{]*\{(.*?)\}',re.sub(r'//.*','',open('src/world.h').read()),re.S).group(1).split(','):
    n=t.strip().split('=')[0].strip()
    if n and n not in('M_LAYERS','M_COUNT'): names.append(n)
R={}
for f in sorted(glob.glob(S+'full/[0-9]*.npz')):
    s=int(os.path.basename(f)[:-4]); n=np.load(f); i=(n['id'][...,0] if n['id'].ndim==3 else n['id']).astype(int)-1; z=n['z']/50.
    for m in ('M_BRICK_HALL','M_BRICK_RED','M_BRICK_BUFF','M_BRICK_MIXED','M_CITYWALL'):
        k=i==names.index(m)
        if k.sum()>1500: R.setdefault(m,[]).append((int(k.sum()/np.median(z[k])),s,round(float(np.median(z[k])),1),int(k.sum())))
for m in R: print(m,[t[1:] for t in sorted(R[m],reverse=True)[:22]])
