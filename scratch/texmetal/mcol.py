# mcol.py MAT..  : film/ours colour of materials (linear ratio), each frame's exposure and white balance removed through the stone and brick of the same frame. FULL=folder of frames
import sys,os,re,glob,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; F=os.environ.get('FULL',S+'full/')
names=[]
for t in re.search(r'enum Mat[^{]*\{(.*?)\}',re.sub(r'//.*','',open(os.environ.get('REPO','.')+'/src/world.h').read()),re.S).group(1).split(','):
    n=t.split('=')[0].strip()
    if n and n not in('M_LAYERS','M_COUNT'): names.append(n)
want=[a for a in sys.argv[1:] if not a[0].isdigit()]; lo,hi=([int(a) for a in sys.argv[1:] if a[0].isdigit()]+[0,9999])[:2]; REF=[names.index('M_'+m) for m in('LIMESTONE','BRICK_HALL','BRICK_RED','HERRINGBONE','CONCRETE','GRANITE')]
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); MN=int(os.environ.get('MIN',250)); R={m:[] for m in want}; sc={int(l.split()[0]):float(l.split()[2]) for l in open(F+'scores.txt')}
for f in sorted(glob.glob(F+'[0-9]*.npz')):
    s=int(os.path.basename(f)[:-4]); 
    if s<lo or s>hi or sc.get(s,1)>.8: continue
    n=np.load(f); ids=n['id'].reshape(360,640,-1)[...,0].astype(int)-1; p=F+f'{s:04d}.png'; i=cv2.imread(p if os.path.exists(p) else F+f'{s}.png')[...,::-1]/255.; a,b=[cv2.GaussianBlur(x,(0,0),1.2) for x in (i[:,:640],i[:,640:])]; g=[]
    for r in REF:
        m=cv2.erode((ids==r).astype(np.uint8),np.ones((7,7)))>0
        if m.sum()>1500: g.append((np.log(lin(np.median(a[m],0))+.004)-np.log(lin(np.median(b[m],0))+.004),m.sum()**.5))
    if not g: continue
    G=np.average([x for x,_ in g],axis=0,weights=[w for _,w in g])
    for w in want:
        m=cv2.erode((ids==names.index('M_'+w)).astype(np.uint8),np.ones((3,3)))>0
        if m.sum()<MN: continue
        A,B=a[m],b[m]; d=np.log(lin(np.median(A,0))+.004)-np.log(lin(np.median(B,0))+.004)-G; R[w].append((s,int(m.sum()),np.exp(d).round(2),(np.median(A,0)*255).astype(int),(np.median(B,0)*255).astype(int),[int(255*x) for x in (np.percentile(A.mean(1),10),np.percentile(A.mean(1),90),np.percentile(B.mean(1),10),np.percentile(B.mean(1),90))]))
for w in want:
    if not R[w]: print(w,'none'); continue
    x=np.log(np.array([r[2] for r in R[w]])); print(w,'factor',np.exp(np.median(x,0)).round(2),'frames',len(R[w]))
    if os.environ.get('LIST'):
        for r in sorted(R[w],key=lambda r:-r[1])[:int(os.environ['LIST'])]: print('   ',r[0],'px',r[1],'x',r[2],'film',r[3],'ours',r[4],'p10/p90 film/ours',r[5])
