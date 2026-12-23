import sys,cv2,numpy as np,glob,cmp
import re
n=re.findall(r'M_[A-Z0-9_]+',re.search(r'enum Mat[^{]*\{(.*?)\}',open(cmp.WT+'src/world.h').read(),re.S).group(1)); order=[]
for q in n:
    if q not in order and q not in('M_COUNT','M_LAYERS'): order.append(q)
tag=sys.argv[1]
def lin(c): c=np.asarray(c)/255.; return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
for s in sys.argv[2:]:
    r=cv2.imread(f'r/{tag}_{s}.png'); d=np.load(f'r/{tag}_{s}.npz'); i=d['id']; f=cv2.resize(cmp.frame(s,55.5),(r.shape[1],r.shape[0]),interpolation=cv2.INTER_AREA); a,c=cmp.render(s); a=np.where(a[...,0]>1e8,-1,a[...,4]).astype(np.float32); a=cv2.resize(a,(r.shape[1],r.shape[0]),interpolation=cv2.INTER_NEAREST)
    for name in ('M_LIMESTONE','M_BRICK_HALL','M_COPPER'):
        k=order.index(name); m=((i==k+1)&(a==k)).astype(np.uint8); m=cv2.erode(m,np.ones((3,3),np.uint8))>0
        if m.sum()<150: continue
        F=f[m][:,::-1]; R=r[m][:,::-1]
        # drop trees in the footage: keep pixels brighter than the 30th centile
        L=F.mean(1); F=F[L>np.percentile(L,35)]; fm=np.median(F,0); rm=np.median(R,0); x=lin(fm)/lin(rm); print(s,name[2:],int(m.sum()),'footage',fm.astype(int).tolist(),'render',rm.astype(int).tolist(),'linear ratio',x.round(2).tolist(),'chroma',(x/x[1]).round(2).tolist())
