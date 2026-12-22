# aggregate over all frames, before (shots0) and after (shots): colour factor film/ours with frame exposure removed; contrast of flat wall patches per band
import numpy as np,cv2,sys,re,json,os
S='/tmp/claude-0/s/948675706019/scratchpad/'; R=os.environ['REPO']; sys.path.insert(0,R+'/tools'); import video_match as v
names=[]
for t in re.search(r'enum Mat[^{]*\{(.*?)\}',re.sub(r'//.*','',open(R+'/src/world.h').read()),re.S).group(1).split(','):
    n=t.split('=')[0].strip()
    if n and n not in('M_LAYERS','M_COUNT'): names.append(n)
K={int(s):p for s,p in json.load(open(S+'poses_pool.json')).items()}; lin=lambda c:np.where(c<=10.3,c/255/12.92,((np.maximum(c,1)/255+.055)/1.055)**2.4)
mine=['M_JURA','M_LIMESTONE','M_TERRACOTTA','M_CONCRETE','M_MARBLE']; B=(.7,1.4,2.8,5.6,11.2); H,W=360,640; yy,xx=np.mgrid[0:H,0:W]
def frame(D,s):
    i=cv2.imread(f'{D}/{s:04d}.png'); n=np.load(f'{D}/{s:04d}.npz'); d=n['id']; ids=(d[...,0] if d.ndim==3 else d).astype(int)-1; return i[:,:W],i[:,W:],ids,n['z']/50.

sc={}
for l in open('shots/scores.txt'): a=l.split(); sc[int(a[0])]=float(a[2])
BL={'Low shafts':(-20,20,-24.5,-19,50.5,60),'Low walls':(-36,36,-19,40,51.2,61),'Low basement':(-36,36,-32,40,46,50.6),'Butler':(-60,60,-275,-225,36,60),'JohnJay/Hartley base':(60,125,-260,-150,36,56),'Hamilton/Kent/Phil':(60,125,-150,20,40,62),'Journalism/Furnald':(-125,-50,-240,-125,38,62),'Dodge/Miller':(-125,-48,-100,-10,38,60),'Lewisohn/Earl/Math':(-125,-60,-10,110,40,62),'Schapiro':(0,65,150,215,46,62)}
Q={k:[] for k in BL}
for s in sorted(K):
    if not os.path.exists(f'shots/{s:04d}.npz') or sc.get(s,1)>.72: continue
    u,r,ids,z=frame('shots',s); er=cv2.morphologyEx(ids.astype('f4'),cv2.MORPH_GRADIENT,np.ones((7,7)))==0; ok=er&(z>0)&(z<75)
    P=v.unproject(np.stack([xx.ravel()+.5,yy.ravel()+.5],1).astype(float),z.ravel().astype(float),K[s]).reshape(H,W,3); gx=cv2.blur(np.gradient(P,axis=1),(5,5)); gy=cv2.blur(np.gradient(P,axis=0),(5,5)); nr=np.cross(gx,gy); nr/=np.linalg.norm(nr,axis=2,keepdims=True)+1e-9; wall=np.abs(nr[...,2])<.4
    U,X=[lin(cv2.GaussianBlur(x,(0,0),1.5).astype(float))[...,::-1] for x in (u,r)]
    o=[]
    for m in np.unique(ids[ok]):
        k=ok&(ids==m)
        if k.sum()>700 and names[m]!='M_LIMESTONE': o.append((np.log(np.median(U[k],0)+1e-4)-np.log(np.median(X[k],0)+1e-4),k.sum()))
    E=np.array([np.median(np.repeat([a[c] for a,w in o],[max(1,int(w/8)) for a,w in o])) for c in range(3)]) if len(o)>=3 else None
    L=ok&wall&(ids==names.index('M_LIMESTONE'))
    for n,b in BL.items():
        k=L&(P[...,0]>b[0])&(P[...,0]<b[1])&(P[...,1]>b[2])&(P[...,1]<b[3])&(P[...,2]>b[4])&(P[...,2]<b[5])
        if k.sum()>350: d=np.log(np.median(U[k],0)+1e-4)-np.log(np.median(X[k],0)+1e-4); Q[n].append((s,d,k.sum(),E))
wm=lambda q:np.exp([np.median(np.repeat([a[c] for a,w in q],[max(1,int(w/150)) for a,w in q])) for c in range(3)])
for n,q in Q.items():
    if not q: print(n,'-'); continue
    r=wm([(d,w) for s,d,w,E in q]); e=[(d-E,w) for s,d,w,E in q if E is not None]; e=wm(e) if e else np.ones(3)*np.nan
    print(f'{n:22s} frames {len(q):3d} film/ours raw {r.round(2)} hue {(r/r[1]).round(3)} | exposure removed {e.round(2)} hue {(e/e[1]).round(3)} | secs',[a[0] for a in sorted(q,key=lambda a:-a[2])[:6]])
