# stat.py VARIANT... : film against each variant on NoCo's hung wall: Lab of pane parts (top of the shade, middle, foot)
import sys,numpy as np,cv2; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); A=sys.argv[1:]; sys.argv=[sys.argv[0]]
import film as F
S='/tmp/claude-0/s/948675706019/scratchpad/glass2/'; L=172.76-138.73; pe=1.645; c0=L-20*pe; T0,TH=59.32,2.84; pm=24
def rect(im,q,W):
    f,s=F.view(q); F.size(W,W*9//16); c=F.cam(f,s); w,h=int(L*pm),int(14*TH*pm); uu,zz=np.meshgrid(138.73+(np.arange(w)+.5)/pm,T0+14*TH-(np.arange(h)+.5)/pm); X=np.stack([np.full_like(uu,-97.37),uu,zz],-1); uv,_=F.v.project(X.reshape(-1,3),c); m=(uv.reshape(h,w,2)-.5).astype(np.float32); return cv2.remap(im,m[...,0],m[...,1],cv2.INTER_LINEAR,borderValue=(255,0,255))
def cells(r):
    lab=cv2.cvtColor(r.astype(np.float32)/255,cv2.COLOR_BGR2LAB); o=np.full((14,21,3,3),np.nan)
    for i in range(14):
        for k in range(21):
            a=c0+pe*(k-1) if k else 0; b=c0+pe*k
            for p,(z0,z1) in enumerate(((.68,.86),(.38,.60),(.10,.28))):
                y0=int((14*TH-(i+z1)*TH)*pm); y1=int((14*TH-(i+z0)*TH)*pm); q=lab[y0:y1,int((a+.18)*pm):int((b-.18)*pm)]; o[i,k,p]=np.median(q.reshape(-1,3),0)
    return o
def ok(q):
    m=np.zeros((14,21),bool)
    if q=='tour:526' or q=='tour:524': m[7:,:]=1; m[0:,10:]=1
    else: m[7:,:]=1
    return m
views=['tour:526','tour:504','tour:518']
if __name__=='__main__':
    ref={q:cells(rect(F.film(*F.view(q)),q,3840)) for q in views}
    print('%-10s %-9s %22s %22s %6s %6s %6s'%('','view','mean L a b','spread L a b','dE cell','corr L','diff'))
    for q in views:
        m=ok(q); a=ref[q][m].reshape(-1,3); print('%-10s %-9s %6.1f %6.1f %6.1f   %6.1f %6.1f %6.1f'%('FILM',q,*np.nanmean(a,0),*np.nanstd(a,0)))
        for v in A:
            im=cv2.imread(S+v+'/'+q.replace(':','_0')+'.png')
            if im is None: continue
            b=cells(rect(im,q,1920))[m].reshape(-1,3); print('%-10s %-9s %6.1f %6.1f %6.1f   %6.1f %6.1f %6.1f  %6.1f  %5.2f'%(v,q,*np.nanmean(b,0),*np.nanstd(b,0),np.nanmean(np.linalg.norm(a-b,axis=1)),np.corrcoef(a[:,0],b[:,0])[0,1]))
