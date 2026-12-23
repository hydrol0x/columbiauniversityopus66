# snap.py KEY...: refine a camera by pulling the known building lines onto the picture's edges
from wires2 import *
from scipy.optimize import least_squares
from scipy.ndimage import map_coordinates
NR={'S':(0,-1),'W':(-1,0),'E':(1,0),'N':(0,1)}
def snap(k,rng=(40,20,8),tags=None,verbose=True,L=None,c=None,full=False):
    i=img(k); g=cv2.GaussianBlur(i,(0,0),1.6).astype(np.float32).mean(2); c=np.array(cam(k) if c is None else c,float); L=L or lines()
    for R in rng:
        P=[];Nn=[];Dd=[];TT=[]
        for li,(a,b,t) in enumerate(L):
            a,b=np.array(a),np.array(b); vis=[q for q in t if np.dot(NR[q],np.array(c[:2])-a[:2])>0.3]
            if not vis or (tags and not set(t)&set(tags)): continue
            n=max(3,int(min(60,np.linalg.norm(b-a)*6))); s=(np.arange(n)+.5)/n; X=a+(b-a)*s[:,None]; uv,z=project(X,c); uv2,_=project(X+(b-a)/np.linalg.norm(b-a)*.05,c); d=uv2-uv; l=np.linalg.norm(d,axis=1); ok=(z>.5)&(uv[:,0]>60)&(uv[:,0]<W-60)&(uv[:,1]>60)&(uv[:,1]<H-60)&(l>1e-3)
            if not ok.any(): continue
            m=np.stack([-d[:,1],d[:,0]],1)/np.maximum(l,1e-6)[:,None]; P.append(X[ok]); Nn.append(m[ok]); Dd.append(uv[ok]); TT+= [li]*ok.sum()
        X=np.concatenate(P); N=np.concatenate(Nn); U=np.concatenate(Dd); o=np.arange(-R,R+1); Q=U[:,None]+N[:,None]*o[None,:,None]; pr=map_coordinates(g,[Q[...,1]-.5,Q[...,0]-.5],order=1,mode='nearest'); e=np.abs(np.gradient(pr,axis=1)); w=e*np.exp(-(o/(R*.6))**2/2)
        # joint vote per line first: same offset along one line
        TT=np.array(TT); off=np.zeros(len(X)); st=np.zeros(len(X))
        for li in np.unique(TT):
            q=TT==li; v=np.minimum(e[q],25).mean(0)*np.exp(-(o/(R*.8))**2/2); j=int(v.argmax()); loc=slice(max(0,j-3),j+4); 
            for h in np.nonzero(q)[0]: r=e[h,loc]; off[h]=o[loc][r.argmax()]; st[h]=r.max()
        T=U+N*off[:,None]; good=st>6
        def f(p): cc=c.copy(); cc[[0,1,2,3,4,6]]=p; uv,z=project(X[good],cc); return ((uv-T[good])*N[good]).sum(1)/2
        r=least_squares(f,c[[0,1,2,3,4,6]],loss='cauchy',f_scale=1.); c[[0,1,2,3,4,6]]=r.x; e2=np.abs(f(r.x)*2)
        if verbose: print(k,R,'n',good.sum(),'median %.2f px, 80%% %.1f'%(np.median(e2),np.percentile(e2,80)),np.round(c,3).tolist())
    if full: return c,X[good],T[good],N[good]
    return c.tolist()
def joint(ks):      # one lens for several frames of a film
    F=ks[0].split(':')[0]
    for it in range(3):
        C=cams(); R=[snap(k,rng=(20,8) if it==0 else (8,),full=True,verbose=False,c=C.get(k)) for k in ks]; idx=[0,1,2,3,4,6]; n=len(ks)
        def f(p):
            o=[]
            for i,(c,X,T,N) in enumerate(R):
                q=(X-p[6*i:6*i+3])@basis(p[6*i+3],p[6*i+4],p[6*i+5]).T; xy=q[:,:2]/q[:,2:]; r2=(xy**2).sum(1,keepdims=True); uv=xy*(1+p[-1]*r2)*focal(p[-2])+[W/2,H/2]; o.append(((uv-T)*N).sum(1)/2)
            return np.concatenate(o)
        p0=np.concatenate([r[0][idx] for r in R]+[[R[0][0][5],0.]]); r=least_squares(f,p0,loss='cauchy',f_scale=1.,x_scale=np.r_[np.ones(6*n+1),.02]); p=r.x; e=np.abs(f(p)*2); lj=json.load(open(D+'lens.json')); k1=lj[F][1]+p[-1]; lj[F]=[float(p[-2]),float(k1),lj[F][2] if len(lj[F])>2 else 0.]; json.dump(lj,open(D+'lens.json','w')); LENS[F]=tuple(lj[F]); print(it,'lens',np.round(lj[F],4),'median %.2f'%np.median(e),'80%% %.1f'%np.percentile(e,80))
        for i,k in enumerate(ks): c=R[i][0].copy(); c[idx]=p[6*i:6*i+6]; c[5]=p[-2]; C[k]=[round(float(q),4) for q in c]
        json.dump(C,open(CJ,'w'),indent=0)
    for k in ks: wire2(k,D+'w_'+k.replace(':','_')+'.jpg')
if __name__=='__main__' and sys.argv[1]=='joint': joint(sys.argv[2:]); sys.exit()
if __name__=='__main__':
    C=cams()
    for k in sys.argv[1:]:
        c=snap(k); C[k]=[round(q,4) for q in c]; json.dump(C,open(CJ,'w'),indent=0); wire2(k,D+'w_'+k.replace(':','_')+'.jpg')
