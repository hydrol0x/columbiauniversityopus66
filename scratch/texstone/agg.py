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
for l in open('shots0/scores.txt'): a=l.split(); sc[int(a[0])]=float(a[2])
F={d:{m:[] for m in mine} for d in 'ba'}; C={d:{} for d in 'ba'}
for s in sorted(K):
    if not os.path.exists(f'shots0/{s:04d}.npz') or not os.path.exists(f'shots/{s:04d}.npz') or sc.get(s,1)>.75: continue
    u,rb,idb,zb=frame('shots0',s); _,ra,ida,za=frame('shots',s); same=(idb==ida)&(zb>0)&(zb<45); er=cv2.erode((cv2.morphologyEx(idb.astype('f4'),cv2.MORPH_GRADIENT,np.ones((5,5)))==0).astype(np.uint8),np.ones((3,3)))>0; ok=same&er
    P=v.unproject(np.stack([xx.ravel()+.5,yy.ravel()+.5],1).astype(float),zb.ravel().astype(float),K[s]).reshape(H,W,3); gx=cv2.blur(np.gradient(P,axis=1),(5,5)); gy=cv2.blur(np.gradient(P,axis=0),(5,5)); nr=np.cross(gx,gy); nr/=np.linalg.norm(nr,axis=2,keepdims=True)+1e-9; wall=np.abs(nr[...,2])<.3
    U,Rb,Ra=[lin(cv2.GaussianBlur(x,(0,0),1.5).astype(float))[...,::-1] for x in (u,rb,ra)]
    o=[]
    for m in np.unique(idb[ok]):
        k=ok&(idb==m)
        if k.sum()>700 and names[m] not in mine: o.append((np.log(np.median(U[k],0)+1e-4)-np.log(np.median(Rb[k],0)+1e-4),k.sum()))
    if len(o)>=3:
        E=np.array([np.median(np.repeat([a[c] for a,w in o],[max(1,int(w/8)) for a,w in o])) for c in range(3)])
        for m in mine:
            k=ok&(idb==names.index(m))
            if m=='M_CONCRETE': k&=wall
            if k.sum()>700:
                for d,X in (('b',Rb),('a',Ra)): F[d][m].append((s,np.log(np.median(U[k],0)+1e-4)-np.log(np.median(X[k],0)+1e-4)-E,k.sum()))
    Lu,Lb,La=[np.log(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY).astype(np.float32)/255.+.02) for x in (u,rb,ra)]; bands=[[cv2.GaussianBlur(L,(0,0),a)-cv2.GaussianBlur(L,(0,0),2*a) for a in B] for L in (Lu,Lb,La)]
    for m in mine:
        k=ok&(idb==names.index(m))&(zb<14)
        if m=='M_CONCRETE': k&=wall
        kk=cv2.boxFilter(k.astype(np.float32),-1,(44,44),normalize=True)
        for y in range(22,H-22,22):
            for x in range(22,W-22,22):
                if kk[y,x]>.97: C['b'].setdefault(m,[]).append([[float(t[y-22:y+22,x-22:x+22].std()) for t in b] for b in bands])
for m in mine:
    for d in 'ba':
        f=F[d][m]; day=[(a,w) for s,a,w in f if s<1300]; al=[(a,w) for s,a,w in f]
        wm=lambda q:np.exp([np.median(np.repeat([a[c] for a,w in q],[max(1,int(w/300)) for a,w in q])) for c in range(3)]).round(2) if q else None
        print(m,'before' if d=='b' else 'after','colour film/ours day',wm(day),len(day),'all',wm(al),len(al))
    if C['b'].get(m):
        q=np.array(C['b'][m]); print('   patches',len(q),*[f'{n} {np.median(q[:,j],0).round(4)}' for j,n in enumerate(('film','before','after'))],'| ratio before',(np.median(q[:,1],0)/np.median(q[:,0],0)).round(2),'after',(np.median(q[:,2],0)/np.median(q[:,0],0)).round(2))
for m in ('M_CONCRETE','M_JURA'):
    print(m)
    for (s,a,w),(s1,b,w1) in sorted(zip(F['b'][m],F['a'][m]),key=lambda t:-t[0][2])[:24]: print(s,w,'before',np.exp(a).round(2),'after',np.exp(b).round(2))
