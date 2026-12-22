from post import *
T=[]
print('  s  light   film non-sky luma p2 p10 p50 p90 | ours | sky film RGB med | ours | satur film ours')
for f in sorted(glob.glob(S+'d0/*.npz')):
    d=load(f); u=d['film'].astype(float); r=d['rgb'].astype(float); ok=cv2.erode((u.max(-1)>4).astype(np.uint8),np.ones((5,5)))>0
    g=cv2.erode((d['z']>0).astype(np.uint8),np.ones((7,7)))>0; sk=cv2.erode((d['z']<=0).astype(np.uint8),np.ones((9,9)))>0
    lu=u@[.0722,.7152,.2126]; lr=r@[.0722,.7152,.2126]; k=g&ok; p=[2,10,50,90]
    sat=lambda i:np.median((i.max(-1)-i.min(-1))[k]/np.maximum(i.max(-1)[k],8))
    a=np.percentile(lu[k],p); b=np.percentile(lr[k],p); q=sk&ok; sf=np.median(u[q],0)[::-1] if q.sum()>500 else np.full(3,np.nan); so=np.median(r[q],0)[::-1] if q.sum()>500 else np.full(3,np.nan)
    T.append(np.r_[d['s'],a,b,sf,so,sat(u),sat(r)]); print('%4d %-12s'%(d['s'],d['light']),'%4d%4d%4d%4d |%4d%4d%4d%4d'%(*a,*b),'| %4.0f%4.0f%4.0f | %4.0f%4.0f%4.0f |'%(*sf,*so),'%.2f %.2f'%(sat(u),sat(r)))
T=np.array(T)
for a,b in((0,500),(500,1000),(1000,1400),(1400,2020)): k=(T[:,0]>=a)&(T[:,0]<b); print(a,b,np.round(np.nanmedian(T[k][:,1:],0),2))
np.save(S+'t1.npy',T)
