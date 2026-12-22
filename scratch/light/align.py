from post import *
def edges(i): g=np.log(cv2.GaussianBlur(i.astype(np.float32),(0,0),.8)+12); g=g if g.ndim==2 else g@np.array([.2,.5,.3],np.float32); gx,gy=cv2.Sobel(g,cv2.CV_32F,1,0),cv2.Sobel(g,cv2.CV_32F,0,1); m=np.minimum(np.hypot(gx,gy),1.5); return cv2.GaussianBlur(m,(0,0),1.)
def align(film,ren,R=14,st=32,tw=48,th=40):
    a,b=edges(film),edges(ren); h,w=a.shape; ys=np.arange(st//2,h,st); xs=np.arange(st//2,w,st); O=np.zeros((len(ys),len(xs),3),np.float32); A=cv2.copyMakeBorder(a,R+th,R+th,R+tw,R+tw,cv2.BORDER_REFLECT)
    for i,y in enumerate(ys):
        for j,x in enumerate(xs):
            y0,y1,x0,x1=max(0,y-th),min(h,y+th),max(0,x-tw),min(w,x+tw); t=b[y0:y1,x0:x1]
            if t.std()<.02: continue
            q=A[y0+th:y1+2*R+th,x0+tw:x1+2*R+tw]; c=cv2.matchTemplate(q,t,cv2.TM_CCOEFF_NORMED); _,mx,_,p=cv2.minMaxLoc(c); O[i,j]=(p[0]-R,p[1]-R,mx)
    D=O.copy()
    for i in range(len(ys)):       # weighted median of the neighbours keeps lone wrong matches out
        for j in range(len(xs)):
            n=O[max(0,i-1):i+2,max(0,j-1):j+2].reshape(-1,3); w_=np.maximum(n[:,2]-.25,0)**2+1e-6
            for k in range(2): o=np.argsort(n[:,k]); D[i,j,k]=n[o,k][np.searchsorted(np.cumsum(w_[o]),w_.sum()/2)]
    bad=np.hypot(*(O[...,:2]-D[...,:2]).transpose(2,0,1))>3; D[...,2]=np.where(bad,O[...,2]*.5,O[...,2]); F=cv2.resize(D,(w,h),interpolation=cv2.INTER_LINEAR); y,x=np.mgrid[0:h,0:w].astype(np.float32)
    return cv2.remap(film,x+F[...,0],y+F[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT),F
if __name__=='__main__':
    C=[]
    for f in sorted(glob.glob(S+'d0/*.npz')):
        d=load(f); u,F=align(d['film'],d['rgb']); np.savez_compressed(S+'al/'+os.path.basename(f),u=u,F=F.astype(np.float16)); C.append((d['s'],(F[...,2]>.45).mean(),np.median(np.hypot(F[...,0],F[...,1])[F[...,2]>.45]) if (F[...,2]>.45).any() else np.nan))
    print(' '.join('%d:%.0f%%/%.1f'%(a,b*100,c) for a,b,c in C))
