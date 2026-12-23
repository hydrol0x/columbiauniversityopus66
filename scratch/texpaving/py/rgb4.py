import cv2,numpy as np,sys,re,glob,os,json
R=sys.argv[1]; F=sys.argv[2]; names=[]
for t in re.search(r'enum Mat[^{]*\{(.*?)\}',re.sub(r'//.*','',open(R+'/src/world.h').read()),re.S).group(1).split(','):
    n=t.strip().split('=')[0].strip()
    if n and n not in('M_LAYERS','M_COUNT'): names.append(n)
lin=lambda c:((c/255+.055)/1.055)**2.4; ST=['M_LIMESTONE','M_JURA','M_CONCRETE','M_GRANITE','M_STEP','M_STEPPINK','M_PINKGRANITE']
for m in ('M_HERRINGBONE','M_DECKBRICK','M_TANPAVER'):
    i=names.index(m); A=[]
    for f in sorted(glob.glob(F+'/[0-9]*.npz')):
        n=np.load(f); d=n['id'].astype(int)-1; er=lambda k:cv2.erode(k.astype(np.uint8),np.ones((13,13)))>0; k=er(d==i)
        if k.sum()<8000: continue
        im=cv2.imread(f[:-4]+'.png'); a,b=[lin(np.median(x[k].astype(float),0)[::-1]) for x in (im[:,:1920],im[:,1920:])]; q=er(np.isin(d,[names.index(t) for t in ST])&(n['z']<60*50)); st=[lin(np.median(x[q].astype(float),0)[::-1]) for x in (im[:,:1920],im[:,1920:])] if q.sum()>8000 else None
        r=a/b; A.append((int(os.path.basename(f)[:4]),*r)); print(m[2:8],os.path.basename(f)[:4],'film/ours',r.round(2),'film',a.round(3),'ours',b.round(3),'over stone',(r/(st[0]/st[1])).round(2) if st else '')
    A=np.array(A)
    if len(A): print('   median',np.median(A[:,1:],0).round(2))
