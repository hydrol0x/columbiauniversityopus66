"""lawn.py FILM:SEC ...: colour of the lawns, film against ours, by distance (video_match, morningside, xvfb-run). ALL=1 prints every view with lawn in it, SAVE=dir keeps pictures of both"""
import sys,os,numpy as np,cv2; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F
lin=lambda i: np.where(i<=.04045,i/12.92,((i+.055)/1.055)**2.4); enc=lambda i:(255*np.where(i<=.0031308,i*12.92,1.055*np.maximum(i,1e-9)**(1/2.4)-.055)).round().astype(int)
W,H=1920,1080; B=[(1.5,4),(4,9),(9,20),(20,60)]; HARD=(8,9,75,24,57,49)      # numbers + 1: brick, hex, slab, concrete, jura, bluestone
F.size(W,H); e=None; R=[]
for q in sys.argv[1:]:
    f,s=F.view(q)
    if s not in F.poses(f): continue
    u=cv2.resize(F.film(f,s),(W,H),interpolation=cv2.INTER_AREA); F.size(W,H); e=e or F.v.Engine('/tmp/lawn%d'%os.getpid(),tex=1024,frames=8); r=e.shot('s',F.cam(f,s),F.preset(f,s)); m=cv2.erode((r.id[...,0]==17).astype(np.uint8),np.ones((9,9)))>0
    if m.mean()<.03: continue
    a,b=lin(u[...,::-1]/255.),lin(r.rgb[...,::-1]/255.); h=cv2.erode(np.isin(r.id[...,0],HARD).astype(np.uint8),np.ones((9,9)))>0; h&=r.z<25; ex=np.median(a[h],0)/np.median(b[h],0) if h.sum()>4000 else np.full(3,np.nan); row=[]
    for lo,hi in B:
        k=m&(r.z>lo)&(r.z<hi)
        if k.sum()<2500: row.append(None); continue
        A,C=np.median(a[k],0),np.median(b[k],0); row.append((A,C))
    if not any(row): continue
    R.append((q,ex,row)); print(q,'hard ground film/ours',ex.round(2),'|',' | '.join('-' if x is None else f'{lo}-{hi} m film {enc(x[0])} ours {enc(x[1])} ratio {(x[0]/x[1]).round(1)}' for x,(lo,hi) in zip(row,B)),flush=True)
    if os.environ.get('SAVE'): os.makedirs(os.environ['SAVE'],exist_ok=True); cv2.imwrite(os.environ['SAVE']+f'/{f}_{int(s):04d}.jpg',np.hstack([u,r.rgb]),[1,90])
if e: e.close()
for i,(lo,hi) in enumerate(B):
    x=[r[2][i] for r in R if r[2][i] is not None]
    if x: A=np.array([a/a.sum() for a,_ in x]); C=np.array([c/c.sum() for _,c in x]); print(f'{lo}-{hi} m, {len(x)} views: film share r g b {np.median(A,0).round(3)}, ours {np.median(C,0).round(3)}, brightness film/ours {np.median([a.sum()/c.sum() for a,c in x]):.2f}, over that of hard ground {np.nanmedian([a.sum()/c.sum()/np.mean(r[1]) for (a,c),r in zip(x,[r for r in R if r[2][i] is not None])]):.2f}')
