from fit import *
import glob
def photo(name):
    f=sorted(glob.glob(L+'../test/%s*.jpg'%name))[0]; return cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB)
def crop(a,big=1024):
    """the head with room about it, as large as useful"""
    q=see.points(cv2.resize(a,None,fx=min(1,1024/max(a.shape)),fy=min(1,1024/max(a.shape)),interpolation=cv2.INTER_AREA)); s=min(1,1024/max(a.shape)); return q,s
if __name__=='__main__':
    R=[]
    for n in (sys.argv[1] if len(sys.argv)>1 else 't01 t02 t03 t05 t06 t08 t11 t12 t22 t25').split():
        a=photo(n); q=see.points(a); 
        if q is None: print(n,'no face'); continue
        h,w=a.shape[:2]; o=solve(q[0],(w,h),verbose=n=='t01',sig=float(os.environ.get('SIG','.004')) if noise() is None else None); r=o.res*1000; print(n,a.shape,'res mm',np.abs(r).mean(0).round(2),'max',np.abs(r[:,:2]).max().round(1),'dist %.2f f/w %.2f'%(o.dist,o.cam.f/w),'id %.2f %.2f ex %.2f %.2f'%(np.sqrt((o.ci**2).mean()),np.abs(o.ci).max(),np.sqrt((o.ce**2).mean()),np.abs(o.ce).max()))
        V=shape(o.ci,o.ce); g=G(); u=o.cam(V); k=640/max(w,h); b=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); c=b.copy()
        T=g.T[g.on('skin_exterior')]; p1,p2=u[T[:,1],:2]-u[T[:,0],:2],u[T[:,2],:2]-u[T[:,0],:2]; nn=p1[:,0]*p2[:,1]-p1[:,1]*p2[:,0]; 
        for t in T[nn<0][::1]: cv2.polylines(c,[np.round(u[t,:2]*k*8).astype(int)],True,(0,255,0),1,cv2.LINE_AA,3)
        for x,y,_ in q[0][:468]: cv2.circle(b,(int(x*k),int(y*k)),1,(255,0,0),-1)
        for x,y,_ in o.cam(np.einsum('nkj,nk->nj',V[lm().t],lm().b))[:468]: cv2.circle(b,(int(x*k),int(y*k)),1,(0,255,0),-1)
        v=np.vstack([b,c]); v=v[:1280] if v.shape[0]>=1280 else np.pad(v,((0,1280-v.shape[0]),(0,0),(0,0))); v=np.pad(v,((0,0),(0,640-v.shape[1]),(0,0))); R.append(v)
    cv2.imwrite(L+'v.jpg',cv2.cvtColor(np.hstack(R),cv2.COLOR_RGB2BGR))
