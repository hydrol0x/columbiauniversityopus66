"""How the lids and the jaw of the bodies' own heads move, worked out from the mesh alone: the first try, to look at, for src/life.cpp.   python3 tools/person/life/proto.py OUT.png 0,1,2      (numbers of bodies; open, half and shut eyes, half and wide open mouth)"""
import sys, os, heapq; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np, bodies
from PIL import Image, ImageDraw
st=lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def ball(e,s):      # sphere through the front of the ball, but not through the hollow of the iris
    p=e['p'].astype(float); p=p[p[:,1]*s>0]; lo,hi=p.min(0),p.max(0); q=p[(p[:,0]<hi[0]-.0035)]; A=np.c_[2*q,np.ones(len(q))]; x=np.linalg.lstsq(A,(q**2).sum(1),rcond=None)[0]; return x[:3],np.sqrt(x[3]+x[:3]@x[:3])
def opening(p,t,c,R,s,n=31):      # upper and lower edge of the lids as angles round the ball, by how far to the side
    ys=np.linspace(-R*1.35,R*1.35,n); up=np.full(n,np.nan); lo=up.copy(); q=p[t]; near=(np.linalg.norm(q-c,axis=2)<R*1.9).all(1)&(q[:,:,0]>c[0]).all(1); q=q[near]
    for i,y in enumerate(ys):
        f=q[:,:,1]-(c[1]+y); m=(f.min(1)<0)&(f.max(1)>0); iv=[]
        for T,F in zip(q[m],f[m]):
            o=[T[k]+(T[(k+1)%3]-T[k])*(F[k]/(F[k]-F[(k+1)%3])) for k in range(3) if F[k]*F[(k+1)%3]<0]
            if len(o)==2: a=[np.arctan2(v[2]-c[2],v[0]-c[0]) for v in o]; iv.append((min(a),max(a)))
        iv.sort(); e=-.9; best=(0,0,0)
        for a,b in iv:
            if a>e and e>-.9 and a-e>best[0]: best=(a-e,e,a)
            e=max(e,b)
        if best[0]>.03: lo[i],up[i]=best[1:]
    return ys,lo,up
def field(P,J,r):
    d,t=P['head']['r'][r]; p=d['p'].astype(float); lid=np.zeros(len(p)); info=[]
    er=P['eyes']['r'][0][0]; lash=P['brows_lash']['r'][r][0]['p'].astype(float); ll=np.zeros(len(lash))
    for s in (1,-1):
        c,R=ball(er,s); ys,lo,up=opening(*[P['head']['r'][0][k] if k else P['head']['r'][0][0]['p'].astype(float) for k in (0,1)],c,R,s); ok=~np.isnan(lo); info.append((c,R,ys,lo,up))
        mid=lo+.10*(up-lo); a,b=ys[ok][0],ys[ok][-1]
        def turn(q,isl):
            v=q-c; th=np.arctan2(v[:,2],v[:,0]); rr=np.hypot(v[:,0],v[:,2]); y=v[:,1]; U=np.interp(y,ys[ok],up[ok]); L=np.interp(y,ys[ok],lo[ok]); M=np.interp(y,ys[ok],mid[ok]); edge=st(a-.004,a+.002,y)*st(b+.004,b-.002,y)
            w=np.where(th>(U+L)/2, -(U-M)*(1-st(.04,.62,th-U)), (M-L)*(1-st(.02,.5,L-th)))
            f=np.ones(len(q)) if isl else 1-st(R*1.32,R*1.75,np.linalg.norm(v,axis=1))
            return np.where((v[:,0]>0)&(np.abs(y)<R*1.7),w*edge*f,0)
        lid+=turn(p,False); ll+=turn(lash,True)
    # jaw: what hangs nearer to the chin than to the nose, along the skin
    z=J[38][2]; k=np.round(p*2e4).astype(np.int64); _,wi=np.unique(k,axis=0,return_inverse=True); wi=wi.ravel(); n=wi.max()+1; q=np.zeros((n,3)); q[wi]=p; T=wi[t]; E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); E=E[E[:,0]!=E[:,1]]; w=np.linalg.norm(q[E[:,0]]-q[E[:,1]],axis=1); adj=[[] for _ in range(n)]
    for (i,j),l in zip(E,w): adj[i].append((j,l)); adj[j].append((i,l))
    cnt={}
    for a,b in np.sort(E,axis=1): cnt[(a,b)]=cnt.get((a,b),0)+1
    edge=np.zeros(n,bool); [edge.__setitem__([a,b],True) for (a,b),c in cnt.items() if c==1]
    m=edge&(np.abs(q[:,1])<.007)&(q[:,2]<z-.055)&(q[:,2]>z-.09)&(q[:,0]>J[38][0]-.01); zs=q[m][:,2].mean()
    def far(src):
        D=np.full(n,1e9); h=[(0,i) for i in src]; D[src]=0; heapq.heapify(h)
        while h:
            a,i=heapq.heappop(h)
            if a>D[i] or a>.09: continue
            for j,l in adj[i]:
                if a+l<D[j]: D[j]=a+l; heapq.heappush(h,(a+l,j))
        return D
    fr=q[:,0]>J[38][0]-.055; Dl=far(np.nonzero(fr&(q[:,2]<zs-.013)&(q[:,2]>zs-.05))[0]); Du=far(np.nonzero(fr&(q[:,2]>zs+.013)&(q[:,2]<zs+.03))[0]); jw=st(-.014,.014,Du-Dl)
    v=q-np.array([J[38][0]-.078,0,J[38][2]-.040]); jw=np.where(q[:,2]>zs+.013,0,np.where(q[:,2]<zs-.013,1,jw)); jw*=st(zs-.085,zs-.05,q[:,2])*st(-.012,.03,v[:,0]); jw=jw[wi]
    two=d['w'][:,1:].astype(int).sum(1)>0; jw[two]=0
    rim=edge&(np.abs(q[:,2]-zs)<.014)&(np.abs(q[:,1])<.036)&(q[:,0]>J[38][0]-.02); D=far(np.nonzero(rim)[0]); inner=np.where(rim,1.,0)[wi]; dark=(1-st(.0025,.0060,D))[wi]; inner=(inner,dark,Du[wi]>Dl[wi])
    return lid,ll,jw,inner,info,zs
def rot(p,n,c,a):      # about the axis from right to left through c, up is positive
    v=p-c; C,S=np.cos(a),np.sin(a); f=lambda v: np.stack([v[:,0]*C-v[:,2]*S,v[:,1],v[:,0]*S+v[:,2]*C],1); return f(v)+c,f(n)
def show(b,A,states,yaw=0,size=(420,520),k=.38e-3,at=-.03):
    J,up,P,pics=A[b]; lid,ll,jw,inner,info,zs=field(P,J,0); out=[]
    for shut,open_ in states:
        im=np.zeros((size[1],size[0],3))+.5; Z=None
        for name in ('head','eyes','brows_lash','brows'):
            d,t=P[name]['r'][0]; p=d['p'].astype(float); n=bodies.normals(d).copy(); ao=d['x'][:,2]/255.
            if name in('head','brows_lash'):
                l=lid if name=='head' else ll
                for s,(c,R,*_) in zip((1,-1),info): m=p[:,1]*s>0; p[m],n[m]=rot(p[m],n[m],c,l[m]*shut)
            if name=='head':
                rimv,dark,low=inner; w=jw*(1-.55*rimv); ao=ao*(1-.97*dark); p[:,0]-=.014*rimv*min(1,open_*2.5); p,n=rot(p,n,np.array([J[38][0]-.078,0,J[38][2]-.040]),-w*open_*.16)
            if name=='head': m=(p[t][:,:,2]>J[38][2]-.13).all(1); t=t[m]
            uv=(bodies.gaze(b,d) if name=='eyes' else d['uv'])/65535.; pic=np.array(Image.open('%s/%s_c.jpg'%(bodies.ROOT,pics[P[name]['layer']])).convert('RGB'),float)/255; h=np.array(Image.open('%s/%s_h.jpg'%(bodies.ROOT,pics[P[name]['layer']])).convert('L'),float)/255
            cy,sy=np.cos(yaw),np.sin(yaw); c0=np.array([J[38][0],0,J[38][2]+at]); v=p-c0; x=v[:,1]*cy+v[:,0]*sy*1; dep=v[:,0]*cy-v[:,1]*sy; nn=np.stack([n[:,0]*cy-n[:,1]*sy,n[:,1]*cy+n[:,0]*sy,n[:,2]],1); xy=np.stack([size[0]/2+x/k,size[1]/2-v[:,2]/k],1)
            i,w3,Z=bodies.draw(xy,dep,t,size,Z); m=i>=0; T=t[i[m]]; g=lambda a:(a[T]*w3[m][...,None]).sum(1); q=g(uv); H,W_=pic.shape[:2]; c=pic[np.clip((q[:,1]*H).astype(int),0,H-1),np.clip((q[:,0]*W_).astype(int),0,W_-1)]; N=g(nn); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; li=.45+.35*np.clip(N@np.array([.55,.35,.75]),0,1)+.25*N[:,2]; o=(ao[T]*w3[m]).sum(1)
            if name.startswith('brow'):
                al=h[np.clip((q[:,1]*h.shape[0]).astype(int),0,h.shape[0]-1),np.clip((q[:,0]*h.shape[1]).astype(int),0,h.shape[1]-1)]; al=np.clip(al*1.5-.3,0,1)[:,None]; im[m]=im[m]*(1-al)+np.array([.08,.06,.05])*al
            else: im[m]=c*(li*np.clip(o,.03,1))[:,None]*1.35
        out.append(Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)))
    return out
if __name__=='__main__':
    A=bodies.everybody(); S=[(0,0),(.5,0),(1,0),(0,.5),(0,1)]; bs=[int(x) for x in sys.argv[2].split(',')]; o=Image.new('RGB',(420*len(S),520*len(bs)))
    for r,b in enumerate(bs):
        J,up,P,pics=A[b]
        for c,i in enumerate(show(b,A,S)): o.paste(i,(420*c,520*r))
        f=field(P,J,0); print(bodies.NAMES[b],[('ball',i[0].round(4).tolist(),round(i[1],4),'open deg',np.nanmax(np.degrees(i[4]-i[3])).round(1)) for i in f[4]],'seam',round(f[5]-J[38][2],4),'rim',int(f[3][0].sum()),'jaw corners',int((f[2]>.02).sum()))
    o.save(sys.argv[1])
