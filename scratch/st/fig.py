"""fig.py WHO COARSE film:second ... : the sculpting volumes of a figure seen with the cameras of the films, beside the film (no Blender)"""
import sys; who=sys.argv[1]; coarse=float(sys.argv[2]); views=sys.argv[3:]; sys.argv=['x']; sys.path.insert(0,'.')
import stublib, json, math, cv2, numpy as np, time
import sculptlib as sl
from sculptlib import *
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0'; sys.path[:0]=[W+'/tools']; import video_match as v
S='/tmp/claude-0/s/948675706019/scratchpad/'; GR=[]; I0=sl.Grid.__init__
def init(s,lo,hi,h): I0(s,lo,hi,h*coarse); GR.append(s)
sl.Grid.__init__=init; sl.Grid.mesh=lambda s,name,m,tris,weight=None,part=None: []
import figurelib, clothlib, statues as st, b_statues as b
for m in (figurelib,clothlib,st,b):
    m.mat=lambda *a,**k: None
    for n in ('block',): 
        if hasattr(m,n): setattr(m,n,lambda *a,**k: None)
st.Set.poly=lambda s,f,angle=38: None; b.reset=lambda: None
class Halt(Exception): pass
def ship(*a,**k): raise Halt
b.ship2=ship; t0=time.time()
P=dict(jefferson=((-86.32,-145.44,40.72),1.,1.50,0.),hamilton=((85.95,-145.52,40.72),.89,1.50,0.),marteleur=((45.21,152.99,46.68),1.,1.366,b.MARTYAW),thinker=((86.2,-39.8,46.1),1.,0.,-90.),great_pan=((-55.,-30.35,45.9),1.,0.,-90.))[who]
if who in ('jefferson','hamilton'): st.gentleman(who); top=.108 if who=='jefferson' else .100/.89
else:
    try: getattr(b,who)()
    except (Halt,AttributeError,TypeError,IndexError) as e: print(type(e).__name__,e)
    top=0.
print('grids',[tuple(g.n) for g in GR],round(time.time()-t0,1)); pos,sc,dz,yaw=P; Rz=rot((0,0,1),yaw)
def ray(c,H,ctr,m):
    f=v.focal(c[5]); px,zz=v.project(np.array([ctr]),c); e=m*f/zz[0]; u=(np.arange(H)+.5)/H*2-1; U,V_=np.meshgrid(px[0,0]+u*e,px[0,1]+u*e); q=np.stack([U.ravel(),V_.ravel()],1); d=v.unproject(q,np.ones(len(q)),c)-np.array(c[:3]); return np.array(c[:3]),d/np.linalg.norm(d,axis=1,keepdims=True)
def render(c,H,ctr,m):
    o,d=ray(c,H,ctr,m); o=(Rz.T@(o-np.array(pos))-np.array([0,0,dz]))/sc-np.array([0,0,top]) ; d=d@Rz; n=len(d); best=np.full(n,1e9); col=np.full((n,3),225.); L=np.array([.25,-.5,.83])
    boxes=[((-.42,-.45,-top-.14),(.42,.45,0.))] if who in ('jefferson','hamilton') else []
    for g in GR:
        lo,hi=np.asarray(g.lo)+2*g.h,np.asarray(g.lo)+g.h*(np.asarray(g.n)-3); t1=(lo-o)/d; t2=(hi-o)/d; a=np.minimum(t1,t2).max(1); z=np.maximum(t1,t2).min(1); k=np.nonzero((z>a)&(z>0))[0]
        if not len(k): continue
        t=np.maximum(a[k],0); z=z[k]; F=np.full(len(k),1.); act=np.ones(len(k),bool)
        for _ in range(260):
            j=np.nonzero(act)[0]
            if not len(j): break
            p=o+d[k[j]]*t[j,None]; s=g.sample(p); F[j]=s; hit=s<g.h*.15; t[j]=np.where(hit,t[j],t[j]+np.clip(s*.8,g.h*.35,.08)); act[j]=~hit&(t[j]<z[j])
        ok=(F<g.h*.15)&(t<best[k]); kk=k[ok]; best[kk]=t[ok]; p=o+d[kk]*t[ok][:,None]; N=g.normal(p,g.h*1.2); l=.30+.45*np.clip(N@unit(L),0,1)+.30*np.clip(N[:,2]*.5+.5,0,1); col[kk]=np.array([190,195,185.])*l[:,None]
    return col.reshape(H,H,3).clip(0,255).astype(np.uint8)
rows=[]; H=520; CT={'jefferson':(1.35,1.45),'hamilton':(1.15,1.30),'marteleur':(.98,1.2),'thinker':(1.6,1.6),'great_pan':(1.1,1.9)}[who]
ctr=(pos[0],pos[1],pos[2]+(dz if dz else {'marteleur':1.36}.get(who,0.))+CT[0])
for q in views:
    n,k=q.split(':')[:2]; c=json.load(open(S+'refvid/%s.poses.json'%n))[k]; im=cv2.imread(S+'refvid/%s/f_%04d.jpg'%(n,int(k)//2+1)); px,zz=v.project(np.array([ctr]),c,v.K1 if n=='tour' else 0.); s=im.shape[1]/640; e=CT[1]*v.focal(c[5])/zz[0]*s; cx,cy=px[0]*s; M=np.array([[H/2/e,0,H/2-cx*H/2/e],[0,H/2/e,H/2-cy*H/2/e]]); f=cv2.warpAffine(im,M,(H,H),flags=cv2.INTER_AREA); f=np.clip(255*(f/255.)**.6,0,255).astype(np.uint8); cv2.putText(f,q,(6,20),0,.6,(0,0,255),2); r=render(c,H//2,ctr,CT[1]); rows.append(np.hstack([f,cv2.resize(r,(H,H),interpolation=cv2.INTER_CUBIC)]))
nc=2 if len(rows)>2 else 1
while len(rows)%nc: rows.append(rows[-1]*0)
cv2.imwrite('fig_%s.jpg'%who,np.vstack([np.hstack(rows[i:i+nc]) for i in range(0,len(rows),nc)]),[1,86]); print('done',round(time.time()-t0,1))
