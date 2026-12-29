"""The near version of a car for the game, out of the fine one, without opening a gap.
Both neighbours of a gap keep the SAME places along their common curve, so they still face each other point for point; where the coarse gap is off, both get
one place more. Inside a panel points are added where the coarse surface is furthest from the fine one. The fine surface itself goes into a normal map
(16 bit: 8 bit show steps in a smooth reflection). Solid parts are thinned by car_thin.py in Blender, by groups with a number of triangles each.
python3 car_near.py sedan out_folder [far]      writes near.pkl [(material, points, normals, triangles, uv, map, copies)], wheels, and the maps as pictures"""
import sys,os,json,pickle,subprocess,numpy as np,shapely; from scipy.spatial import Delaunay,cKDTree; from scipy.interpolate import LinearNDInterpolator; from shapely.geometry import Polygon; from car_shell import *; from car_mesh import *
ROWS=[0,4,5]      # of the fine edge's cross-section: face, end of the rounding, foot of the flange
def chords(t,P,tol,most=.30):
    """places t along the line P: as few as keep the straight pieces within tol"""
    keep=[0,len(t)-1]; todo=[(0,len(t)-1)]
    while todo:
        a,b=todo.pop()
        if b-a<2: continue
        d=nm(P[b]-P[a]); r=P[a+1:b]-P[a]; e=np.linalg.norm(r-(r@d)[:,None]*d,axis=1); k=e.argmax()+a+1
        if e.max()>tol or t[b]-t[a]>most: k=k if e.max()>tol else (a+b)//2; keep.append(k); todo+=[(a,k),(k,b)]
    return t[np.unique(keep)]
def runs(n):
    """stretches of an outline that lie on one curve: (indices, whole ring?)"""
    m=len(n); cut=np.where(n!=np.roll(n,1))[0]
    if not len(cut): yield np.arange(m),True; return
    for a,b in zip(cut,np.r_[cut[1:],cut[0]+m]): yield np.arange(a,b)%m,False
def thin_edges(p,keep):
    """which points of each outline stay: the common places, ends of parts, three points per corner"""
    out=[]
    for e in p.edges:
        n=e['name']; s=np.zeros(len(n),bool)
        for i,whole in runs(n):
            if n[i[0]]=='corner': s[i[[0,-1]]]=1; s[i[len(i)//2]]|=len(i)>4; continue
            t=e['t'][i]; k=keep[n[i[0]]]; k=k[(k>t.min()-1e-6)&(k<t.max()+1e-6)]
            if len(k): s[i[np.abs(t[:,None]-k[None]).argmin(0)]]=1
            if not whole: s[i[[0,-1]]]=1
        out.append(np.where(s)[0])
    return out
def folds(p):
    """how sharply the fine face bends at each of its points, in 1/m"""
    d,i=cKDTree(p.X).query(p.X,9); k=np.linalg.norm(p.N[i[:,1:]]-p.N[:,None],axis=2)/np.maximum(d[:,1:],1e-4); return np.where((d[:,1:]>5e-4)&(d[:,1:]<.03),k,0).max(1)
def near(p,keep,tol,slip=None):
    """face with its places in the drawing, and the turned edges. p.miss: stretches of the outline that are no edge of the mesh"""
    F=p.fwd(p.q); sel=p.sel=thin_edges(p,keep); L=[p.off[k]+i for k,i in enumerate(sel)]; poly=Polygon(F[L[0]],[F[l] for l in L[1:]]); B=np.concatenate(L); poly=poly if poly.is_valid else poly.buffer(0); inn=np.arange(p.nb,len(F)); shapely.prepare(poly); inn=inn[shapely.contains_xy(poly,F[inn,0],F[inn,1])]; I=np.zeros(0,int)
    for k in range(60):
        V=np.r_[B,I]; D=Delaunay(F[V]); T=D.simplices; c=F[V][T].mean(1); inside=shapely.contains_xy(poly,c[:,0],c[:,1]); f=D.find_simplex(F[inn]); ok=(f>=0)&inside[f]; j,f=inn[ok],f[ok]
        if not len(j): break
        A_=D.transform[f]; b=np.einsum('nij,nj->ni',A_[:,:2],F[j]-A_[:,2]); b=np.c_[b,1-b.sum(1)]; e=np.abs(((np.einsum('ni,nij->nj',b,p.X[V[T[f]]])-p.X[j])*p.N[j]).sum(1))/tol
        if slip:      # the normals come from the map: where the face folds, a place that slides along the triangle draws the fold as a saw
            h=np.einsum('ni,nij->nj',b,p.X[V[T[f]]])-p.X[j]; h-=(h*p.N[j]).sum(1,keepdims=True)*p.N[j]; e=np.maximum(e,np.linalg.norm(h,axis=1)*np.minimum(p.fold[j]/12.,1.)**2/slip)
        o=np.lexsort((-e,f)); first=np.r_[True,f[o][1:]!=f[o][:-1]]; w=o[first]; w=w[e[w]>1]
        if not len(w): break
        I=np.unique(np.r_[I,j[w]])
    T=T[inside]
    def missing(T):
        have={(int(a),int(b)) for a,b in np.sort(np.r_[T[:,:2],T[:,1:],T[:,[0,2]]],1)}; o0=0; o=[]
        for e,i in zip(p.edges,sel):
            for a,b in zip(range(len(i)),np.roll(np.arange(len(i)),-1)):
                if tuple(sorted((o0+a,o0+int(b)))) not in have: o.append((e['name'][i[a]],e['name'][i[b]],e['t'][i[a]],e['t'][i[b]]))
            o0+=len(i)
        return o
    p.miss=missing(T)
    if p.miss and len(I)<8:      # thin frames: triangles that respect the outline by themselves
        g=shapely.constrained_delaunay_triangles(poly); C=np.concatenate([np.asarray(t.exterior.coords)[:3] for t in g.geoms]); d,j=cKDTree(F[B]).query(C)
        if d.max()<1e-9: V,T=B,j.reshape(-1,3); p.miss=missing(T)
    a=F[V][T]; u,v=a[:,1]-a[:,0],a[:,2]-a[:,0]; T=T[np.abs(u[:,0]*v[:,1]-u[:,1]*v[:,0])>1e-8]; face=wind(p.X[V],p.N[V],T); st=[]
    for k,(e,i) in enumerate(zip(p.edges,sel)):
        G=e['mouth'][i][:,ROWS]; H=p.strips_n[k][i][:,ROWS]; m,c=G.shape[:2]; fr=e['free'][i]; id_=np.arange(m*c).reshape(m,c); j=np.roll(np.arange(m),-1); use=~(fr|fr[j]); a_,b_=id_[use],id_[j][use]; t=np.concatenate([np.stack([a_[:,:-1],b_[:,:-1],b_[:,1:]],-1).reshape(-1,3),np.stack([a_[:,:-1],b_[:,1:],a_[:,1:]],-1).reshape(-1,3)]); st.append(wind(G.reshape(-1,3),H.reshape(-1,3),t))
    return face,F[V],st
def gaps(P,c,gap):
    """width of every gap on the coarse mesh, every 3 mm between the straight pieces: {name: (wanted, least, most, places that are off)} in mm"""
    E={}
    for p in P:
        for e,i in zip(p.edges,p.sel):
            for a,b in zip(i,np.roll(i,-1)):
                n=e['name'][a]
                if n==e['name'][b] and gap.get(n,0)>0 and not e['free'][a] and abs(e['t'][a]-e['t'][b])<.5: E.setdefault(n,{}).setdefault(p.name,[]).append((e['t'][a],e['t'][b],e['mouth'][a,-2],e['mouth'][b,-2]))
    out={}
    for n,q in E.items():
        D={}
        for name,v in q.items(): w=[np.linspace(0,1,max(2,int(abs(b-a)/.003)+1)) for a,b,_,_ in v]; D[name]=(np.concatenate([a+(b-a)*k for k,(a,b,_,_) in zip(w,v)]),np.concatenate([x*(1-k[:,None])+y*k[:,None] for k,(_,_,x,y) in zip(w,v)]))
        W=[];K=[]; L=list(D.values()); ring=len(L)==2 and all(np.ptp(t)>.97*c[n].len for t,_ in L) and np.linalg.norm(c[n].p(0.)-c[n].p(c[n].len))<.004
        for i,(t,X) in enumerate(L):
            for t2,X2 in L[i+1:]:
                lo,hi=max(t.min(),t2.min()),min(t.max(),t2.max()); m=(t>lo+(0 if ring else .024))&(t<hi-(0 if ring else .024))
                if m.sum()<3: continue
                X_=X[m]; tr=c[n].frame(t[m]); kd=cKDTree(X2); a,b=kd.query(X_,2); j=b[:,0]; ok=a[:,0]<.012; q0,q1=X2[b[:,0]],X2[b[:,1]]; u=q1-q0; s=np.clip(((X_-q0)*u).sum(1)/np.maximum((u*u).sum(1),1e-12),0,1); v=q0+u*s[:,None]-X_; v=v-(v*tr[2]).sum(1,keepdims=True)*tr[2]; W.append(np.linalg.norm(v,axis=1)[ok]*1e3); K.append(t[m][ok])
        if W and sum(map(len,W)): W,K=np.concatenate(W),np.concatenate(K); out[n]=(gap[n]*1e3,W.min(),W.max(),K[np.abs(W-gap[n]*1e3)>.24])
    return out
def shell(M,tol=.0025,etol=.001,loops=25,slip=None):
    """panels of the near version; every gap within 0.3 mm of the fine one"""
    from car_body import load,tie_rows; S,c,g=load(M.SHAPE,M.forms); tie_rows(S,c); P=M.panels(S,c,g); keep={n:chords(x.at_,x.p(x.at_),etol) for n,x in c.items()}; line={}
    for p in P:
        p.strips_n=[a[1].reshape(e['mouth'].shape) for a,e in zip(p.strips(),p.edges)]
        for e in p.edges:      # lines that only belong to panels (glass in its frame): the same places on both sides as well
            for i,_ in runs(e['name']):
                n=e['name'][i[0]]
                if n not in keep and n!='corner': o=np.argsort(e['t'][i]); t,X=e['t'][i][o],e['mouth'][i][o,-2]; keep[n]=chords(t,X,etol); line[n]=t
    for p in P: p.fold=folds(p)
    at=lambda n:c[n].at_ if n in c else line[n]; gap={n:x.gap for n,x in c.items()}; todo={p.name for p in P}; O={}
    for k in range(loops):
        for p in P:
            if p.name in todo: O[p.name]=near(p,keep,tol,slip)
        new=set()
        def more(n,a):
            t=at(n); r=np.abs(t[:,None]-keep[n][None]).min(1); t=t[r>1e-6]
            if len(t): j=np.abs(t-a).argmin(); keep[n]=np.unique(np.r_[keep[n],t[j]]); new.add(n)
        for p in P:
            for n1,n2,a,b in p.miss:
                if n1==n2 and n1 in keep:
                    t=at(n1)
                    if ((t>min(a,b)+1e-6)&(t<max(a,b)-1e-6)).any(): more(n1,.5*(a+b))
        G=gaps(P,c,gap)
        for n,(w,lo,hi,K) in G.items():
            while len(K): more(n,K[0]); K=K[np.abs(K-K[0])>.02]
        if not new or k==loops-1: break
        todo={p.name for p in P if any(np.isin(e['name'],list(new)).any() for e in p.edges)}
    return S,c,g,P,O,keep,G,[(p.name,m[0]) for p in P for m in p.miss]
def pack(P,F,size,pad=6):
    """places of the panels in one picture: {name: (scale, turned?, offset)}; the largest scale that fits"""
    box_={p.name:(F[p.name].min(0),np.ptp(F[p.name],axis=0)) for p in P}; lo,hi=size/20.,size*2.; best=None
    for _ in range(30):
        k=.5*(lo+hi); it=[]
        for n,(a,b) in box_.items(): w,h=b*k+2*pad; t=h>w; it.append((min(w,h),max(w,h),n,t))
        it.sort(reverse=True); y=x=0.; row=0.; o={}; ok=True
        for h,w,n,t in it:      # rows filled from the left
            if x+w>size: x,y,row=0.,y+row,0.
            if w>size or y+h>size: ok=False; break
            o[n]=(k,t,np.array([x+pad,y+pad])); x+=w; row=max(row,h)
        if ok: best,lo=o,k
        else: hi=k
    return best,box_
def bake(P,O,size=1024):
    """the fine surface as a normal map of the coarse one: (16-bit picture, {panel: uv}, millimetres per dot, the same normals in the frame of the car: they fit every version). Green points up in the picture"""
    F={p.name:p.fwd(p.q) for p in P}; pl,bx=pack(P,F,size); img=np.zeros((size,size,3)); own=np.zeros((size,size,3)); own[...,0]=1; have=np.zeros((size,size),bool); UV={}
    for p in P:
        k,turn,off=pl[p.name]; a0=bx[p.name][0]; to=lambda f:(lambda q:q[:,::-1] if turn else q)((f-a0)*k)+off; (X,N,T),f,_=O[p.name]; U=to(f); UV[p.name]=U/size; uv=U*[1,-1]      # v upwards from here on
        e1,e2=X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]; d1,d2=uv[T[:,1]]-uv[T[:,0]],uv[T[:,2]]-uv[T[:,0]]; det=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]; s=np.sign(det); tg=nm((e1*d2[:,1:]-e2*d1[:,1:])*s[:,None]); Tg=np.zeros_like(X)
        for c_ in range(3): n=N[T[:,c_]]; t=nm(tg-(tg*n).sum(1,keepdims=True)*n); u,v=nm(X[T[:,(c_+1)%3]]-X[T[:,c_]]),nm(X[T[:,(c_+2)%3]]-X[T[:,c_]]); np.add.at(Tg,T[:,c_],t*np.arccos(np.clip((u*v).sum(1),-1,1))[:,None])
        Tg=nm(Tg); sg=np.sign(np.median(s)); fine=LinearNDInterpolator(to(F[p.name]),p.N); PX=[];BC=[];TI=[]
        for i,t in enumerate(T):
            q=U[t]; lo,hi=np.floor(q.min(0)-1).astype(int),np.ceil(q.max(0)+1).astype(int); gx,gy=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); w=np.stack([gx.ravel(),gy.ravel()],1); m=np.array([q[1]-q[0],q[2]-q[0]]).T; b=np.linalg.solve(m,(w+.5-q[0]).T).T; b=np.c_[1-b.sum(1),b]; ok=(b>-1e-6).all(1); PX.append(w[ok]); BC.append(b[ok]); TI.append(np.full(ok.sum(),i))
        PX,BC,TI=np.concatenate(PX),np.concatenate(BC),np.concatenate(TI); n_=fine(PX+.5); ok=np.isfinite(n_[:,0]); PX,BC,TI,n_=PX[ok],BC[ok],TI[ok],nm(n_[ok]); Ni=np.einsum('ni,nij->nj',BC,N[T[TI]]); Ti=np.einsum('ni,nij->nj',BC,Tg[T[TI]]); Bi=sg*np.cross(Ni,Ti); m=np.stack([Ti,Bi,Ni],-1); img[PX[:,1],PX[:,0]]=nm(np.linalg.solve(m,n_[...,None])[...,0]); have[PX[:,1],PX[:,0]]=1; own[PX[:,1],PX[:,0]]=n_
    from scipy.ndimage import distance_transform_edt as edt; j=edt(~have,return_distances=False,return_indices=True); img=img[j[0],j[1]]; own=own[j[0],j[1]]; return np.round((img*.5+.5)*65535).astype(np.uint16),UV,1e3/next(iter(pl.values()))[0],own
def own_map(P,O,size=1024,k=4):
    """the normals of the fine surface in the frame of the car, each dot the mean of the steel round it (k x k looks, a soft disc of .7 dots). One look per dot makes stairs of every crease that runs nearly along the rows, and what the paint mirrors shows them as a saw"""
    import cv2; from scipy.ndimage import distance_transform_edt as edt
    F={p.name:p.fwd(p.q) for p in P}; pl,bx=pack(P,F,size); m=size*k; n=np.zeros((m,m,3),np.float32); n[...,0]=1; have=np.zeros((m,m),np.uint8)
    for p in P:
        s,turn,off=pl[p.name]; a0=bx[p.name][0]; to=lambda f:((lambda q:q[:,::-1] if turn else q)((f-a0)*s)+off)*k; f=O[p.name][1]; T=O[p.name][0][2]; one=np.zeros((m,m),np.uint8)
        for t in to(f)[T]: cv2.fillConvexPoly(one,np.round((t-.5)*256).astype(np.int32),1,cv2.LINE_8,8)
        y,x=np.nonzero(one); q=LinearNDInterpolator(to(F[p.name]),p.N)(np.c_[x+.5,y+.5]); ok=np.isfinite(q[:,0]); n[y[ok],x[ok]]=nm(q[ok]); have[y[ok],x[ok]]=1
    j=edt(have==0,return_distances=False,return_indices=True); n=cv2.GaussianBlur(n[j[0],j[1]],(0,0),.7*k,borderType=cv2.BORDER_REPLICATE); h=k//2; return calm(nm(.25*(n[h-1::k,h-1::k]+n[h::k,h-1::k]+n[h-1::k,h::k]+n[h::k,h::k]).astype(float)))
def calm(n,s=1.,b=.10):
    """creases only two dots wide are rounded by about one dot (4 mm): the card reads the map in straight lines from dot to dot, and across a sharper fold that draws teeth. b: how far the normal must turn from dot to dot"""
    from scipy.ndimage import gaussian_filter as G; B=nm(np.stack([G(n[...,c],s) for c in range(3)],-1)); g=np.sqrt(sum(((np.roll(n,1,a)-np.roll(n,-1,a))**2).sum(-1) for a in (0,1)))/2; w=np.clip((G(g,1.)-b*.4)/(b*.6),0,1)[...,None]; return nm(n*(1-w)+B*w)
def border_map(S,P,BORDER,size=(2048,1024)):
    """black border of the glass with its rows of dots as one picture (255: black); {panel: function from the drawing to uv}"""
    from car_fit import Pane; from PIL import Image,ImageDraw; D={p.name:p for p in P}; H,W=size[1]*2,size[0]*2; im=Image.new('L',(W,H),255); dr=ImageDraw.Draw(im); uv={}; x=0
    for n,b in BORDER.items():
        q=Pane(S,D[n]); f=q.field(b['low'],b['top'],b['side'],b.get('r',.03),b.get('patch')); a=np.array(q.half.bounds); wd=W//len(BORDER); k=min((wd-24)/(a[2]-a[0]),(H-24)/(a[3]-a[1])); o=np.array([x+12,12]); to=lambda p,a=a,k=k,o=o:(np.asarray(p)-a[:2])*k+o; f=f.intersection(shapely.box(a[0]-1,a[1]-.01,a[2]+1,a[3]+1)); dr.polygon([tuple(v) for v in to(f.exterior.coords)],fill=0)
        g=q.field(b['low'],b['top'],b['side'],b.get('r',.03),b.get('patch'))
        for j,(d,r) in enumerate(((.0030,.00155),(.0068,.00120),(.0102,.00085))):
            h=g.buffer(-d); e,_=ringpts(np.asarray(h.exterior.coords),.0044); e=.5*(e+np.roll(e,-1,0)) if j%2 else e; [dr.ellipse([*(c-r*k),*(c+r*k)],fill=255) for c in to(e[e[:,1]>=a[1]-.002])]
        uv[n]=lambda p,to=to:to(p)/[W,H]; x+=wd
    return np.asarray(im.resize(size,Image.BOX)),uv
def net_map(size=256):
    """one cell of the net, to be repeated: cell wide, cell*sqrt(3) high (255: bar)"""
    y,x=(np.mgrid[0:size*4,0:size*4]+.5)/(size*4); r=(1-.0034/.0185)/2; hole=np.zeros_like(x,bool)
    for i in (-1,0,1):
        for j in (-1,0,1):
            for o in (0,.5): u,v=np.abs(x-i-o),np.abs(y-j-o)*np.sqrt(3); hole|=np.maximum(u,u*.5+v*np.sqrt(3)/2)<r
    return (255*(1-hole.reshape(size,4,size,4).mean((1,3)))).astype(np.uint8)
def thin(parts,groups,folder):
    """parts: [(group, copies, ease, mesh)]; groups: {name: (triangles, largest error)}. ease: how much more error a hidden part may have"""
    d=dict(info=json.dumps(dict(parts=[dict(group=g,copies=c,ease=e) for g,c,e,_ in parts],groups=groups)))
    for i,(_,_,_,(X,N,T)) in enumerate(parts): d[f'X{i}'],d[f'N{i}'],d[f'T{i}']=np.asarray(X,np.float32),np.asarray(N,np.float32),np.asarray(T)
    a,b=os.path.join(folder,'thin_in.npz'),os.path.join(folder,'thin_out.npz'); np.savez(a,**d); r=subprocess.run(['nice','-n','8','blender','-b','--factory-startup','-t','2','-P',os.path.join(os.path.dirname(os.path.abspath(__file__)),'car_thin.py'),'--',a,b],stdin=subprocess.DEVNULL,capture_output=True,text=True); [print(l) for l in r.stdout.splitlines() if l[:5]=='GROUP' or 'rror' in l]; r.returncode and print(r.stderr[-1500:]); z=np.load(b); o=[(z[f'X{i}'],z[f'N{i}'],z[f'T{i}']) for i in range(len(parts))]; os.remove(a); os.remove(b); return o
def octa(n):
    """directions on a square, +x in its middle: the left half of a car has no seam on it"""
    a=n/np.abs(n).sum(-1,keepdims=True); u,v=a[...,1],a[...,2]; back=a[...,0]<0; sg=lambda q:np.where(q<0,-1.,1.); return np.stack([np.where(back,(1-np.abs(v))*sg(u),u),np.where(back,(1-np.abs(u))*sg(v),v)],-1)
def car(name,folder,far=False):
    """far: the version for 16 to 55 metres, a quarter of the triangles"""
    global ROWS; ROWS=[0,5] if far else [0,4,5]; tol=dict(tol=.0075,etol=.0035,loops=4,slip=.0012) if far else None
    import importlib,cv2,car_wheel as K; M=importlib.import_module('car_shell_'+name); os.makedirs(folder,exist_ok=True); few=getattr(M,'FEW',{}); tol=tol or few.get('shell',{}); S,c,g,P,O,keep,G,miss=shell(M,**tol); D={p.name:p for p in P}; out=[]; cnt={}
    def add(group,tag,m,copies=2,uv=None,tex=None): out.append((tag,np.asarray(m[0],np.float32),np.asarray(m[1],np.float32),np.asarray(m[2],np.int32),None if uv is None else np.asarray(uv,np.float32),tex,copies)); cnt[group]=cnt.get(group,0)+copies*len(m[2])
    img,UV,mm,own=bake(P,O); np.save(os.path.join(folder,'body_own.npy'),octa(own_map(P,O)).astype(np.float16)); cv2.imwrite(os.path.join(folder,'body_normal.png'),img[...,::-1])
    for p in P: f,_,st=O[p.name]; add('body faces',p.tag,f,uv=UV[p.name],tex='body'); add('body edges',p.tag,merge(st))
    for n,x in c.items():
        if x.gap>0 and not x.mid: X,N,T=channel(x); t=x.at_; k=np.searchsorted(t,chords(t,x.p(t),.0025)-1e-9); X,N=X.reshape(-1,3,3)[k][:,[0,2]],N.reshape(-1,3,3)[k][:,[0,2]]; add('gap bottoms',BLACK,wind(X,N,tri(len(k),2)))
    Q=M.fitted(S,c,g,P); bm,to=border_map(S,P,M.BORDER); cv2.imwrite(os.path.join(folder,'border.png'),bm); cv2.imwrite(os.path.join(folder,'net.png'),net_map())
    for n in M.BORDER: (X,N,T),f,_=O[n]; add('glass border',FRIT,(X-N*.0045,N,T),uv=to[n](f),tex='border')
    for l,k in M.nets(c):
        from car_fit import net_plane; h=k['cell']
        for back,tag in ((0,DARK),(.008,BLACK)): p,m=net_plane(S,l,**dict(k,back=k['back']+back)); add('nets',tag,m,uv=p/[h,h*np.sqrt(3)],tex='net')
    o,one=M.behind(S,c,g); o=o+M.lamps(S,c,P); W=[('outside',2,1.,t,m) for t,m in o]+[('outside',1,1.,t,m) for t,m in one]
    for n,grp,ease in (('small border','outside',1.),('wipers','outside',1.),('plates','outside',.7),('trim','inside',1.),('cabin','inside',1.),('under','under',1.)): W+=[(grp,2,ease,t,m) for t,m in Q[n][0]]+[(grp,1,ease,t,m) for t,m in Q[n][1]]
    R_=thin([(a,b,e,m) for a,b,e,_,m in W],dict(outside=(2300,.05),inside=(1000,.08),under=(120,.08)) if far else {**dict(outside=(9000,.02),inside=(5000,.05),under=(700,.05)),**few.get('parts',{})},folder)
    for (a,b,e,t,_),m in zip(W,R_): add(a,t,m,b)
    n,ao=K.tyre_maps(); cv2.imwrite(os.path.join(folder,'tyre_normal.png'),n[...,::-1]); cv2.imwrite(os.path.join(folder,'tyre_light.png'),ao); wh=dict(wheel=K.near_wheel(M.RIMS),front=K.near_brake(True),rear=K.near_brake(False),places=[('front',M.TRACK[0],M.HUB[0]),('rear',M.TRACK[1],M.HUB[1])],z=.3225)
    z,k_,b_=getattr(M,'WHEEL',(.3225,1.,1.)); wh['z']=z      # a larger wheel is the common one made larger
    if k_!=1:
        for h in ('wheel','front','rear'): wh[h]=[(t,(X*[b_,k_,k_],nm(N/[b_,k_,k_]),T),uv) for t,(X,N,T),uv in wh[h]]
    if far:      # wheels: tyre with 20 sides, the rest thinned
        k=[(t,m) for t,m,_ in wh['wheel'] if t!=7]; q=thin([('w',1,1.,m) for _,m in k]+[('b',1,1.,m) for h in ('front','rear') for _,m,_ in wh[h]],dict(w=(520,.03),b=(90,.03)),folder); nb=[len(wh[h]) for h in ('front','rear')]; wh['wheel']=[(t,m,None) for (t,_),m in zip(k,q)]; b=q[len(k):]; wh['front'],wh['rear']=[(t,m,None) for (t,_,_),m in zip(wh['front'],b[:nb[0]])],[(t,m,None) for (t,_,_),m in zip(wh['rear'],b[nb[0]:])]
    cnt['wheels and brakes']=4*sum(len(q[1][2]) for q in wh['wheel'])+2*sum(len(q[1][2]) for k in ('front','rear') for q in wh[k]); pickle.dump((out,wh),open(os.path.join(folder,'near.pkl'),'wb'))
    txt=['%-20s %6d'%q for q in cnt.items()]+['%-20s %6d'%('whole car',sum(cnt.values()))]; bad=[n for n,(w,lo,hi,_) in G.items() if max(w-lo,hi-w)>.3]; w=max(G.items(),key=lambda q:max(q[1][0]-q[1][1],q[1][2]-q[1][0])); txt+=['gaps within 0.3 mm: %d of %d; worst %s: wanted %.2f, least %.2f, most %.2f'%(len(G)-len(bad),len(G),w[0],*w[1][:3]),'pieces of outline lost: %s'%(miss or 'none'),'normal map 1024: %.1f mm per dot'%mm]; print('\n'.join(txt)); open(os.path.join(folder,'count.txt'),'w').write('\n'.join(txt)); return out,wh
if __name__=='__main__': car(sys.argv[1],sys.argv[2],len(sys.argv)>3)
