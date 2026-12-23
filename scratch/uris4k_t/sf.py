# Curl: outline + shading fit, both end faces known from triangulation
import sys; args=sys.argv[1:]; sys.argv=['x']
exec(open('/tmp/claude-0/s/948675706019/scratchpad/uris4k_t/cf.py').read())
NA=3
DG=float(os.environ.get('DG','0'))
Ec=np.array([[2.922,51.752,48.577],[3.557,52.794,48.748],[4.101,52.648,47.671],[3.47,51.603,47.487]]); Wc=np.array([[-2.992,51.686,49.054],[-2.112,51.063,49.648],[-2.17,50.182,48.779],[-3.06,50.809,48.195]])
nz=lambda a:a/np.linalg.norm(a)
E0=Ec.mean(0); W0=Wc.mean(0); dE=nz(np.cross(Ec[1]-Ec[0],Ec[3]-Ec[0])); dE=dE if dE[0]<0 else -dE; dW=nz(np.cross(Wc[1]-Wc[0],Wc[3]-Wc[0])); dW=dW if dW[2]>0 else -dW   # dE goes into the bar, dW out of it
def basis(d): u=nz(np.cross(d,[0,0,1])); return u,np.cross(u,d)
u,w=basis(dE); e=nz(Ec[1]-Ec[0]); rollE=np.arctan2(e@w,e@u)
def roll_err(uv,c):    # section turned against the measured end face, modulo 90 degrees
    e=nz(c[1]-c[0]); a=np.arctan2(e@uv[1],e@uv[0]); return (a+np.pi/4)%(np.pi/2)-np.pi/4
import film as _f
LUM={}
for V in Vw:
    M,m,c=Mk[V['q']]; f_,s_=V['q'].split(':'); i=cv2.imread('/tmp/claude-0/s/948675706019/scratchpad/uris4k_raw/raw_%s_%s.png'%(f_,s_)); o=cv2.warpAffine(i,M*SC,(V['W'],V['H']),flags=cv2.INTER_AREA).astype(np.float32); o=cv2.GaussianBlur(o,(0,0),.8); g=(np.maximum(o,1)/255)**.5; V['lum']=g[...,1]; V['er']=cv2.erode(V['m'],np.ones((3,3),np.uint8))
def mesh(x):
    S,h=chain(x); T=[S[0]]
    for a,b in zip(S,S[1:]):
        L=np.linalg.norm(b[0]-a[0]); k=max(1,int(np.ceil(L/.45)))
        for j in range(1,k+1): T.append((a[0]+(b[0]-a[0])*j/k,*( (a[1],a[2]) if j<k and np.allclose(a[1],b[1]) else (b[1],b[2]))))
    c=np.array([t[0] for t in T]); U=np.array([t[1] for t in T]); W=np.array([t[2] for t in T]); sg=[(1,1),(-1,1),(-1,-1),(1,-1)]; C=np.stack([c+h*(a*U+b*W) for a,b in sg],1); n=len(T)
    Q=[];N=[]
    for j,nn in enumerate((W,-U,-W,U)): Q.append(np.stack([C[:-1,j],C[:-1,(j+1)%4],C[1:,(j+1)%4],C[1:,j]],1)); N.append(nn[:-1]+nn[1:])
    Q.append(C[:1]); N.append(-np.cross(U[:1],W[:1])*1.); Q.append(C[-1:]); N.append(np.cross(U[-1:],W[-1:])*1.)
    Q=np.concatenate(Q); N=np.concatenate(N); N/=np.linalg.norm(N,axis=1)[:,None]
    ce=Q[-2].mean(0); ins=c[min(1,n-1)]; N[-2]*=np.sign(N[-2]@(ce-ins)) or 1; ce=Q[-1].mean(0); N[-1]*=np.sign(N[-1]@(ce-c[-2])) or 1
    return Q,N,T
def draw(V,Q,N,dx=0,dy=0):
    cen=Q.mean(1); vis=((V['p']-cen)*N).sum(1)>0; I=np.nonzero(vis)[0]; q=(Q[I].reshape(-1,3)-V['p'])@V['B'].T; z=q[:,2].reshape(-1,4).max(1); q=q[:,:2]/np.maximum(q[:,2:],.05)*V['f']; X=(q[:,0]+1920)*V['s']+V['tx']+dx; Y=(q[:,1]+1080)*V['s']+V['ty']+dy; P=np.round(np.clip(np.stack([X,Y],-1),-3000,3000).reshape(-1,4,2)*16).astype(np.int32); o=np.zeros((V['H'],V['W']),np.int16)
    for k in np.argsort(-((q*0).sum(1).reshape(-1,4)[:,0]+z)): cv2.fillConvexPoly(o,P[k],int(I[k])+1,shift=4)
    return o
def cost2(x,full=False,out=None):
    Q,N,T=mesh(x); r=[]; R=[]
    for V in Vw:
        o=draw(V,Q,N); a=V['m']>0; b=(o>0)&(V['ig']==0)
        if b.sum()<50: r.append(3.); R.append((9,9)); continue
        ya,xa=np.nonzero(a); yb,xb=np.nonzero(b); dx=np.clip(xa.mean()-xb.mean(),-5,5); dy=np.clip(ya.mean()-yb.mean(),-5,5); o=draw(V,Q,N,dx,dy); b=(o>0)&(V['ig']==0); s=np.sqrt(V['n'])
        e=((V['di']*(b&~a)).sum()+(V['do']*(a&~b)).sum())/V['n']/s*30+((b^a).sum())/V['n']
        k=(o>0)&(V['er']>0); y=V['lum'][k]; n=N[o[k]-1]; nz_=n[:,2]; A=np.stack([np.ones_like(nz_),nz_,nz_**2,n[:,0],n[:,1]],1); G=A.T@A+np.eye(5)*1e-3*len(y); co=np.linalg.solve(G,A.T@y); f=A@co; un=((y-f)**2).mean()/(((V['lum'][V['er']>0]-V['lum'][V['er']>0].mean())**2).mean()+1e-6); un=min(un,1.5)
        r.append(e+.5*un); R.append((round(float((b^a).sum()/V['n']),3),round(float(un),3)))
        if out is not None: im=np.zeros((*a.shape,),np.float32); im[o>0]=np.stack([np.ones((o>0).sum()),N[o[o>0]-1][:,2],N[o[o>0]-1][:,2]**2,N[o[o>0]-1][:,0],N[o[o>0]-1][:,1]],1)@co; out.append((V['q'],V['lum'],im,o>0,a))
    S0=T[-1]; d=nz(np.cross(S0[1],S0[2])); d=d*np.sign(d@(T[-1][0]-T[-2][0])); pe=np.linalg.norm(S0[0]-W0)/.35+np.degrees(np.arccos(np.clip(d@dW,-1,1)))/40+abs(np.degrees(roll_err((S0[1],S0[2]),Wc)))/40
    u,w=basis(dE); x=np.asarray(x); ps=np.linalg.norm(x[:3]-E0)/.35+abs(x[3]-X0[3])*1.4+abs(x[4]-X0[4])*1.4+abs(x[5]-X0[5])*1.4; pen=.06*(pe**2/(1+pe*.3)+ps**2/(1+ps*.3)); h=x[6]
    for k in range(NA): pen+=.3*max(0,h*1.3-abs(x[7+4*k+2]))+.5*max(0,-x[7+4*k])
    pen+=.5*max(0,46.2-Q[...,2].min())+5*abs(h-.612)
    if DG: pen+=DG*abs(np.cos(2*x[14]))
    if full: return R,round(pe,2),round(ps,2),round(float(Q[...,2].min()),2)
    return float(np.mean(r))+pen
azE=np.arctan2(dE[1],dE[0]); X0=[*E0,azE,np.arcsin(dE[2]),rollE,.612]
def start(ax_az,ax_el,rr,r1,r3,th=4.71):
    """angles from the wanted headings: from the east end into a ring about the axis, out to the west end"""
    a=np.array([np.cos(ax_el)*np.cos(ax_az),np.cos(ax_el)*np.sin(ax_az),np.sin(ax_el)]); R=nz(np.cross(a,[0,0,1])); up=np.cross(R,a); H=[up*np.cos(t0:=.0)]
    d,u_,w_=dE,*basis(dE); Rr=rot(d,rollE); u_,w_=Rr@u_,Rr@w_; y=[]
    def bend(target,r,L,big=None):
        nonlocal d,u_,w_
        n=target-d*(target@d); n=nz(n); ph=np.arctan2(n@w_,n@u_); t=np.arccos(np.clip(d@target,-1,1)); t=big if big else t; ax=nz(np.cross(d,n)); Q=rot(ax,t); d,u_,w_=Q@d,Q@u_,Q@w_; return [L,t,r,ph]
    y+=bend(up,r1,.6); y+=bend(-R,rr,.05,th); y+=bend(dW,r3,.05); return np.r_[X0,y,[1.2]]
