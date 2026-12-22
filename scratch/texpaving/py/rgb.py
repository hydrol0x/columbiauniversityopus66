import cv2,numpy as np,sys,re,glob,os
S='/tmp/claude-0/s/948675706019/scratchpad/'; R=sys.argv[1]; F=sys.argv[2]
names=[]
for t in re.search(r'enum Mat[^{]*\{(.*?)\}',re.sub(r'//.*','',open(R+'/src/world.h').read()),re.S).group(1).split(','):
    n=t.strip().split('=')[0].strip()
    if n and n not in('M_LAYERS','M_COUNT'): names.append(n)
lin=lambda c:((c/255+.055)/1.055)**2.4
for m in ('M_HERRINGBONE','M_DECKBRICK','M_TANPAVER'):
    i=names.index(m); A=[]
    for f in sorted(glob.glob(F+'/[0-9]*.npz')):
        s=int(os.path.basename(f)[:-4]); n=np.load(f); d=n['id']; d=(d[...,0] if d.ndim==3 else d).astype(int)-1; k=cv2.erode((d==i).astype(np.uint8),np.ones((7,7)))>0
        if k.sum()<2500: continue
        im=cv2.imread(F+f'/{s:04d}.png'); a=np.median(lin(im[:,:640][k][:,::-1].astype(float)),0); b=np.median(lin(im[:,640:][k][:,::-1].astype(float)),0); A.append((s,*(a/b)))
    A=np.array(A); print(m); 
    for r in A: print(int(r[0]),r[1:].round(2),end='; ')
    for n,q in (('day',A[:,0]<1100),('late',A[:,0]>=1100)):
        if q.any(): print('\n',n,np.exp(np.log(A[q,1:]).mean(0)).round(2),end='')
    print()
