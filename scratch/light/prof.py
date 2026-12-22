import numpy as np,cv2,glob,sys
SEL=[540,574,818,838,1230,1366,1530,1872,2010]; off=np.array([-6,-3,0,2,4,7,11,16,24,34,46])
def prof(im,s):
    g=im.astype(float); hot=(g.min(-1)>225)|((g[...,2]>245)&(g[...,1]>225)); hot[:20]=hot[-20:]=False; n,L,st,c=cv2.connectedComponentsWithStats(hot.astype(np.uint8)); best=None
    for i in range(1,n):
        x,y,w,h,a=st[i]
        if a>150 and .55<w/h<1.7 and a>.55*w*h and np.hypot(*(c[i]-150))<110 and w<110 and (best is None or a>best[0]): best=(a,c[i],w,h)
    if best is None: return None
    a,(cx,cy),w,h=best; r=np.sqrt(a/np.pi); yy,xx=np.mgrid[0:300,0:300]; d=cv2.distanceTransform((L!=L[int(round(cy)),int(round(cx))]).astype(np.uint8),cv2.DIST_L2,5)-cv2.distanceTransform((L==L[int(round(cy)),int(round(cx))]).astype(np.uint8),cv2.DIST_L2,5); an=np.degrees(np.arctan2(yy-cy,np.abs(xx-cx))); side=(an>-55)&(an<10); o=[]
    for q in off: k=side&(np.abs(d-q)<1.5); o.append(np.median(g[k],0)[::-1] if k.sum()>8 else [np.nan]*3)
    o=np.array(o); return r,o
def run(D):
    R={}
    for f in sorted(glob.glob(D+'/*.npz')):
        s=int(f.split('/')[-1][:4]); d=np.load(f)
        if s not in SEL: continue
        for k in('film','ours'):
            p=prof(d[k],s)
            if p: R.setdefault((s<1020,k),[]).append(p)
    for day in(True,False):
        for k in('film','ours'):
            q=R.get((day,k),[]); 
            if q: P=np.array([p[1]-p[1][-1] for p in q]); print('day' if day else 'eve',k,len(q),'r',np.median([p[0] for p in q]).round(1),' '.join('%d:%s'%(o,'/'.join('%.0f'%v for v in np.nanmedian(P[:,i],0))) for i,o in enumerate(off)))
if __name__=='__main__': run(sys.argv[1])
