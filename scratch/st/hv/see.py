# see.py OUT.jpg H [views] : sculpts the head on a grid of H mm (life) and shows it beside the film
import sys,json,os,time,subprocess,numpy as np,cv2
D='/tmp/claude-0/s/948675706019/scratchpad/st/'; sys.path.insert(0,D); out,h=sys.argv[1],float(sys.argv[2]); views=sys.argv[3].split(',') if len(sys.argv)>3 else ['feb21248','kid206','tour256']
t0=time.time(); import stublib; from sculptlib import *; import alma_head as a
R=rot((0,0,1),a.TURN[1])@rot((0,1,0),a.TURN[2])@rot((1,0,0),a.TURN[0]); t=np.array(a.AT); k=a.SCALE
G=Grid(t+k*V(-150,-125,-150),t+k*V(150,160,245),h*k); a.sculpt(G,R,t,k); print('volume %.0f s'%(time.time()-t0),G.n)
P,Q=G.shell(); N=G.normal(P); T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]).astype(np.int32)
if hasattr(a,'extra'): 
    p,n,tt=a.extra(R,t,k); T=np.concatenate([T,tt+len(P)]); P=np.concatenate([P,p]); N=np.concatenate([N,n])
M=json.load(open(D+'hv/cams.json')); W=900
for v_,(dx,dy) in dict(feb21248=(-10.7,-1.1),kid206=(8.8,-6.7),tour256=(17.8,1.7),tour240=(-13.5,4.3)).items(): m_=np.array(M[v_]); M[v_]=(np.array([[1,0,dx],[0,1,dy],[0,0,1]])@m_).tolist()
rk=t+k*V(0,-100,60); fr=[]
def cam(az,el,d=.62,c=t+k*V(0,-10,95)):       # orthographic-like view
    e,z=np.radians(el),np.radians(az); f=V(-math.sin(z)*math.cos(e),math.cos(z)*math.cos(e),math.sin(e)); r=unit(np.cross(f,V(0,0,1))); u=np.cross(r,f); o=c-f*8; F_=W/d*8; return np.array([[F_,0,W/2],[0,F_,W/2],[0,0,1]])@np.c_[np.stack([r,-u,f]),-np.stack([r,-u,f])@o]
free={'face':(0,-12,.20,60),'face3':(38,-8,.24,60),'front':(0,0),'side':(90,0),'q':(35,5),'up':(0,-20)}; C=[np.array(M[v]) if v in M else cam(free[v][0],free[v][1],free[v][2] if len(free[v])>2 else .62,t+k*V(0,-60,free[v][3] if len(free[v])>3 else 95)) for v in views]
with open(D+'hv/in.bin','wb') as f: np.array([len(P),len(T),len(C)],np.int32).tofile(f); P.astype(np.float32).tofile(f); N.astype(np.float32).tofile(f); T.tofile(f); np.array(C).tofile(f)
subprocess.run([D+'hv/ras',str(W),str(W),D+'hv/in.bin',D+'hv/out.bin']); O=np.fromfile(D+'hv/out.bin',np.float32).reshape(len(C),W,W,4); rows=[]
for v,c,o in zip(views,C,O):
    n=o[...,:3]; n=n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-6); A3=c[:,:3]; eye=-np.linalg.solve(A3,c[:,3]); y,x=np.mgrid[0:W,0:W]; d=np.linalg.solve(A3,np.stack([x.ravel()+.5,y.ravel()+.5,np.ones(W*W)])).T.reshape(W,W,3); d/=np.linalg.norm(d,axis=-1,keepdims=True); r=d-2*(d*n).sum(-1,keepdims=True)*n
    sun=unit(V(-.55,-.75,.62)) if v in('feb21248','kid206') else unit(V(.1,-.5,.9)); di=np.clip((n@sun),0,1); sp=np.clip(r@sun,0,1); sky=np.clip(.5+.5*r[...,2],0,1)*np.clip(.6-.4*r[...,1],0,1); I=.05+.16*di+.55*sky**2*.5+.5*sp**18+.05*np.clip(n[...,2]*.5+.5,0,1)
    m=o[...,3]>0; g=np.where(m,np.clip(I,0,1)**.6*235,60)[...,None].repeat(3,-1).astype(np.uint8)
    if v in M: f=cv2.imread(D+'hv/f_%s.png'%v); e=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((3,3)))>0; f[e]=(0,0,255); rows.append(np.vstack([f,g]))
    else: rows.append(g)
a_=[r for r in rows if len(r)>W]; b_=[r for r in rows if len(r)==W]; b_=[np.vstack(b_[i:i+2]+[np.zeros((W,W,3),np.uint8)]*(2-len(b_[i:i+2]))) for i in range(0,len(b_),2)]; im=np.hstack(a_+b_); cv2.imwrite(out,im,[1,90]); print('%.0f s'%(time.time()-t0),im.shape,len(T))
