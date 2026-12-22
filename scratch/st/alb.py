"""whole figure beside the photographs"""
from alh import *
import alh, os, pickle
def build(h=.0095):
    G=Grid((-1.18,-1.12,-.02),(1.18,.96,1.93),h); A_.body(G); A_.drape(G); T=Grid((-1.08,-.86,-.005),(1.08,-.40,.86),.009); A_.throne_grid(T); return [G,T]
def fig(h=.0095):
    S=[surf(g) for g in build(h)]; S.append(surf(headvol(.0045)))
    s2=src.split('# right arm and sceptre hand')[1].split('for lod in range(3):')[0]; s2='\n'.join(l[8:] if l.startswith('        ') else l for l in ('        #'+s2).split('\n')); gs=[]
    ns=dict(A_.__dict__); ns['put']=lambda x:None; ns['br']=None; ns['T']=lambda *a:None
    class GG(Grid):
        def mesh(s,*a,**k): gs.append(s)
    ns['Grid']=GG; exec(s2.rstrip().rstrip('for'),ns); S+=[surf(g) for g in gs]; f=FM(); A_.wreath(f,0); S+=f.surf(.45)
    class BM(FM):
        def grid(s,P,cu=False,cv=False,flip=False):
            P=np.asarray(P,float); U,W=P.shape[:2]
            for i in range(U if cu else U-1):
                for j in range(W if cv else W-1):
                    a,b,c,d=P[i,j],P[(i+1)%U,j],P[(i+1)%U,(j+1)%W],P[i,(j+1)%W]; n=np.cross(b-a,d-a); l=np.linalg.norm(n)
                    if l<1e-10: n=np.cross(c-a,d-a); l=np.linalg.norm(n)
                    n=n/(l+1e-12); 
                    if s.xf is not None: pass
                    nu=int(min(60,max(2,max(np.linalg.norm(b-a),np.linalg.norm(c-d))/.007+2))); nv=int(min(60,max(2,max(np.linalg.norm(d-a),np.linalg.norm(c-b))/.007+2))); u=np.linspace(0,1,nu)[:,None,None]; v=np.linspace(0,1,nv)[None,:,None]; q=((a*(1-u)+b*u)*(1-v)+(d*(1-u)+c*u)*v).reshape(-1,3); n=n if not flip else -n
                    if s.xf is not None: q=q@s.xf[0].T+s.xf[1]; n=s.xf[0]@n
                    s.P.append(q); s.N.append(np.repeat(n[None],len(q),0))
        def surf(s,k): P=np.concatenate(s.P);N=np.concatenate(s.N); return [(P,N,np.ones(len(P))*.8,np.ones((len(P),3))*k),(P,-N,np.ones(len(P))*.8,np.ones((len(P),3))*k)]
    class BB(BM):
        xf=None
        def mat(s,*a): return s
        def at(s,R=None,t=(0,0,0)): s.xf=(np.eye(3) if R is None else np.asarray(R,float),np.asarray(t,float)); return s
        def ngon(s,P,flip=False): 
            P=np.asarray(P,float); c=P.mean(0); s.grid(np.stack([np.repeat(c[None],len(P)+1,0),np.vstack([P,P[:1]])],1))
        lathe=lambda s,prof,seg,c=(0,0,0),a0=0.,a1=2*PI,mod=None: s.grid(np.stack([np.stack([c[0]+(np.array(mod(t,np.array(prof)[:,0],np.array(prof)[:,1])) if mod else np.array(prof)[:,0])*math.cos(t),c[1]+(np.array(mod(t,np.array(prof)[:,0],np.array(prof)[:,1])) if mod else np.array(prof)[:,0])*math.sin(t),c[2]+np.array(prof)[:,1]],1) for t in np.linspace(a0,a1,seg+1)]))
        def rect(s,prof,hx,hy,c=(0,0,0),top=True,bottom=False):
            R=[]; 
            for o,z in prof: R.append([(c[0]+sx*(hx+o),c[1]+sy*(hy+o),c[2]+z) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1),(-1,-1))])
            s.grid(np.array(R).transpose(1,0,2)); top and s.ngon(R[-1][:4])
        def box(s,lo,hi,skip=''): s.rect([(0,lo[2]),(0,hi[2])],(hi[0]-lo[0])/2,(hi[1]-lo[1])/2,((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,0))
        def tube(s,C,r,seg=8,**k):
            C=np.asarray(C,float); r=np.broadcast_to(r,(len(C),)); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; x=np.cross(T,[.3,.5,.81]); x/=np.linalg.norm(x,axis=1,keepdims=True); y=np.cross(T,x); a=np.linspace(0,2*PI,13); s.grid(np.stack([C+r[:,None]*(math.cos(t)*x+math.sin(t)*y) for t in a]))
        def ball(s,c,r,*a,**k):
            r=np.broadcast_to(r,(3,)); th=np.linspace(0,2*PI,13); ph=np.linspace(-PI/2,PI/2,9); s.grid(np.stack([np.stack([c[0]+r[0]*np.cos(t)*np.cos(ph),c[1]+r[1]*np.sin(t)*np.cos(ph),c[2]+r[2]*np.sin(ph)],1) for t in th]))
    b=BB(); A_.furniture(b,0); [A_.lathe_leg(b,s*.925,-.60,0) for s in (1,-1)]; A_.book(b,0); A_.sceptre(b,0); S+=b.surf(.5)
    # the stretch applied on export
    def ts(P):
        c=P.copy(); t=np.linspace(-.5,3.5,801); f=np.interp(t,*A_.ZMAP); w=np.hanning(37); w/=w.sum(); f[18:-18]=np.convolve(f,w,'valid'); c[:,0]*=1.12*np.interp(c[:,2],(1.10,1.62,1.90),(.925,1.03,1.06)); c[:,1]*=1.08; c[:,2]=np.interp(c[:,2],t,f)*A_.TALL; return c*A_.SIZE
    return [(ts(q[0]),)+tuple(q[1:]) for q in S]
if __name__=='__main__':
    S=fig(); shot.h=.0075; R='/tmp/claude-0/s/948675706019/scratchpad/refvid/alumni/'; H=np.array([-.03,.02,1.90]); col=(.62,.68,.74)
    w,hh=780,440; V_=eval(open('alcams.txt').read()); o=[]
    for cam,p,sun in V_: a=cv2.resize(cv2.imread(R+p),(w,hh),interpolation=cv2.INTER_AREA); o.append(np.hstack([a,shot(S,cam,w,hh,sun,col=col)]))
    cv2.imwrite('alb.jpg',np.vstack(o)); print(time.time()-t0)
