import glob,os,re,sys,numpy as np,cv2
D=sys.argv[1]; names=[]
for t in re.search(r'enum Mat[^{]*\{(.*?)\}',re.sub(r'//.*','',open('src/world.h').read()),re.S).group(1).split(','):
    n=t.strip().split('=')[0].strip()
    if n and n not in('M_LAYERS','M_COUNT'): names.append(n)
lin=lambda a:(a/255.)**2.2
for m in ('M_BRICK_HALL','M_BRICK_CHAPEL','M_BRICK_RED','M_BRICK_BUFF','M_BRICK_MIXED','M_CITYWALL','M_STACKBRICK'):
    r=[]
    for f in sorted(glob.glob(D+'/[0-9]*.npz')):
        s=int(os.path.basename(f)[:-4]); n=np.load(f); i=(n['id'][...,0] if n['id'].ndim==3 else n['id']).astype(int)-1; k=cv2.erode((i==names.index(m)).astype(np.uint8),np.ones((7,7)))>0
        if k.sum()<900: continue
        im=cv2.imread(f[:-4]+'.png')[...,::-1].astype(float); a,b=im[:,:640][k],im[:,640:][k]; r.append((s,k.sum(),np.log(np.median(lin(a),0)/np.median(lin(b),0))))
    if r: q=np.array([x[2] for x in r]); print(m,len(r),np.exp(np.median(q,0)).round(2),[(x[0],np.exp(x[2]).round(2).tolist()) for x in r])
