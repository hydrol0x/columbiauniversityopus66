"""survey.py OUT STEP MAT [x0 y0 x1 y1] : film only; for every STEP m cell of the paving the sharpest tour views, 1.3 m patches at 1.5 mm, east right, north up"""
import sys,json,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v; X=S+'texpaving/'; sys.path.insert(0,X+'py'); from seemap import tris
T=np.asarray(tris()[sys.argv[3]]); T=T.reshape(-1,3,T.shape[-1])[...,:3]; step=float(sys.argv[2]); lim=[float(a) for a in sys.argv[4:8]] or [-205,-275,235,215]
cs=.25; W=int(440/cs); H=int(490/cs); Z=np.full((H,W),np.nan,np.float32)
for t in T:
    p=((t[:,:2]-[-205,-275])/cs); lo=np.floor(p.min(0)).astype(int); hi=np.ceil(p.max(0)).astype(int)+1; lo=np.maximum(lo,0); hi=np.minimum(hi,[W,H]); 
    if (hi<=lo).any(): continue
    k=np.zeros((hi[1]-lo[1],hi[0]-lo[0]),np.uint8); cv2.fillConvexPoly(k,np.round((p-lo-.5)).astype(np.int32),1); Z[lo[1]:hi[1],lo[0]:hi[0]][k>0]=t[:,2].mean()
def gz(x,y): i,j=((x+205)/cs).astype(int),((y+275)/cs).astype(int); ok=(i>=0)&(i<W)&(j>=0)&(j<H); r=np.full(x.shape,np.nan,np.float32); r[ok]=Z[j[ok],i[ok]]; return r
z=np.load(S+'refvid/index.npz'); P=json.load(open(S+'refvid/tour.poses.json')); ss=z['tour_s']; Q=z['tour_x']; best={}; import os; have={s for s in ss if os.path.exists(S+f'refvid/tour/f_{int(s)//2+1:04d}.jpg')}; print(len(have),'of',len(ss))
F.lens('tour'); F.size(3840,2160)
for i,s in enumerate(ss):
    if s not in have: continue
    q=Q[i]; g=gz(np.nan_to_num(q[...,0],nan=-999),np.nan_to_num(q[...,1],nan=-999)); k=np.isfinite(g)&(np.abs(q[...,2]-g)<.12); c=P[str(s)]
    if k.sum()<20: continue
    p=q[k]; d=np.linalg.norm(p-np.array(c[:3]),axis=1); dz=c[2]-p[:,2]; sc=v.focal(c[5])/d*(dz/d)**.5
    ce=np.floor(p[:,:2]/step).astype(int)
    for a in np.unique(ce,axis=0):
        if not(lim[0]<=a[0]*step<lim[2] and lim[1]<=a[1]*step<lim[3]): continue
        w=(ce==a).all(1); j=np.argmax(sc[w]); best.setdefault(tuple(a),[]).append((sc[w][j],int(s),*p[w][j]))
R=[]; cache={}
for a in sorted(best,key=lambda a:(-a[1],a[0])):
    b=sorted(best[a],reverse=True)[0]
    if b[0]<230: continue
    R.append(b)
print(len(R),'patches'); byv={}
for n,b in enumerate(R): byv.setdefault(b[1],[]).append((n,b))
O=[None]*len(R); mm=1.6; N=400; h=300
for s,L in byv.items():
    im=F.film('tour',str(s)); c=P[str(s)]
    for n,b in L:
        g=np.stack(np.meshgrid((np.arange(N)-N/2)*mm/1000,(h/2-np.arange(h))*mm/1000),-1).reshape(-1,2); G=np.c_[b[2]+g[:,0],b[3]+g[:,1],np.full(len(g),b[4])]; uv,_=v.project(G,c); m=(uv.reshape(h,N,2)-.5).astype(np.float32); o=cv2.remap(im,m[...,0],m[...,1],cv2.INTER_CUBIC); o=np.clip(o*(110/max(30,np.median(o[o.sum(-1)>0]) if (o>0).any() else 110)),0,255).astype(np.uint8)
        cv2.putText(o,f'{s} E{b[2]:.0f} N{b[3]:.0f} {b[0]:.0f}',(4,14),0,.45,(0,255,255),1); [cv2.line(o,(t,h-1),(t,h-8),(0,255,255),1) for t in range(0,N,int(100/mm))]; O[n]=o
C=5
for k in range(0,len(O),C*7):
    B=O[k:k+C*7]; B+= [np.zeros((h,N,3),np.uint8)]*(-len(B)%C); cv2.imwrite(f'{X}f4/{sys.argv[1]}{k//(C*7)}.jpg',np.vstack([np.hstack(B[i:i+C]) for i in range(0,len(B),C)]),[1,90]); print(k//(C*7))
