"""The Thinker's second pass: crags for the rock, a lower hump behind the neck, a slate black coat with patches of pale crust (drawn in shaders/metal.glsl), a plinth of coarse granite.
python3 tools/blender/thinker_rock.py IN.mdl OUT.mdl; IN is the file as b_statues.py exports it (git show 257a235a6:assets/models/thinker.mdl), never one that has been through here."""
import struct, sys, zlib, numpy as np
from scipy.spatial import cKDTree
dt=np.dtype([('p','<f4',3),('n','<u4'),('uv','<f4',2),('c','u1',3),('m','u1'),('e','u1',4)])
def unpack(f):
    d=open(f,'rb').read(); n,st=struct.unpack('<II',d[:8]); return np.cumsum(np.frombuffer(zlib.decompress(d[8:]),np.uint8).reshape(st,-1),axis=1,dtype=np.uint8).T.reshape(-1).tobytes()[:n]
def load(f):
    b=unpack(f); h=b[:32]; nl=struct.unpack_from('<i',b,0)[0]; o=32; L=[]
    for l in range(nl):
        nv,ni=struct.unpack_from('<ii',b,o); o+=8; v=np.frombuffer(b,dt,nv,o).copy(); o+=nv*32; i=np.frombuffer(b,'<u4',ni,o).copy(); o+=ni*4; L.append([v,i])
    assert o==len(b),(o,len(b)); return h,L
def save(f,h,L):
    b=h+b''.join(struct.pack('<ii',len(v),len(i))+v.tobytes()+i.astype('<u4').tobytes() for v,i in L); st=32; n=len(b); a=np.frombuffer(b+bytes(-n%st),np.uint8).reshape(-1,st).T.astype(np.int16)
    q=np.diff(a,axis=1,prepend=np.int16(0)).astype(np.uint8); open(f,'wb').write(struct.pack('<II',a.size,st)+zlib.compress(q.tobytes(),9))
def ease(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def vn(p,f,seed):
    q=p*f+seed*17.31; c=np.floor(q).astype(np.int64); w=ease(q-c); o=0
    for a in range(8):
        d=np.array([a&1,a>>1&1,a>>2&1]); k=c+d; h=(k[:,0]*374761393+k[:,1]*668265263+k[:,2]*2147483647+seed*1274126177)&0xffffffff; h=((h^(h>>13))*1274126177)&0xffffffff; r=((h^(h>>16))&0xffff)/65535.; o=o+r*np.prod(np.where(d,w,1-w),1)
    return o
def fb(p,f,n,s): return sum(vn(p,f*2.1**k,s+k)*.5**k for k in range(n))/sum(.5**k for k in range(n))
def leg(P,a,b,ra,rb):
    a,b=np.array(a)+[0,0,1.39],np.array(b)+[0,0,1.39]; t=np.clip(((P-a)@(b-a))/((b-a)@(b-a)),0,1); return np.linalg.norm(P-a-t[:,None]*(b-a),axis=1)-(ra+(rb-ra)*t)
def rockmask(P):
    near=np.minimum.reduce([leg(P,(.085,-.500,.915),(.115,-.120,.420),.085,.055),leg(P,(-.338,-.485,.885),(-.250,-.150,.385),.085,.055),leg(P,(.115,-.120,.420),(.030,-.350,.205),.06,.05),leg(P,(-.250,-.150,.385),(-.240,-.335,.150),.06,.05),leg(P,(.095,.06,.945),(.085,-.500,.915),.115,.09),leg(P,(-.170,.12,.940),(-.338,-.485,.885),.115,.09)])
    top=np.clip((2.235-P[:,2])/.05,0,1); return ease(near/.022)*top*np.where(P[:,2]<1.60,1,ease((P[:,1]+.20)/.06))
def facets(P,size,seed,tilt):
    """a body of clay cut into planes: every cell has its own tilted plane, soft at the borders"""
    lo=P.min(0)-size; n=np.ceil((P.max(0)-lo+size)/size).astype(int); g=np.stack(np.meshgrid(*[np.arange(k) for k in n],indexing='ij'),-1).reshape(-1,3); r=np.random.RandomState(seed); C=lo+(g+r.rand(len(g),3))*size; D=r.randn(len(g),3); D/=np.linalg.norm(D,axis=1)[:,None]; o=(r.rand(len(g))-.5)*size*.35
    d,j=cKDTree(C).query(P,4); w=np.exp(-(d-d[:,:1])/(size*.10)); w/=w.sum(1)[:,None]; return (w*(((P[:,None]-C[j])*D[j]).sum(2)*tilt+o[j])).sum(1)
def crag(P):
    """flat planes at the top, torn folds towards the foot (February film, 1052 and 1056 s)"""
    low=ease((2.02-P[:,2])/.45); q=P+.035*np.stack([fb(P,6.,2,3),fb(P,6.,2,13),fb(P,6.,2,23)],1); a=facets(q,.21,5,.30); b=facets(q*np.array([1,1,.75]),.085,9,.30)
    s=P@np.array([[.6,.5,.62],[-.6,.75,-.2],[.5,.2,-.84]]).T; s=s+.03*np.stack([fb(P,9.,2,33),fb(P,9.,2,43),fb(P,9.,2,53)],1); r=1-np.abs(2*vn(s*np.array([1,2.6,1.]),6.5,31)-1); r2=1-np.abs(2*vn(s*np.array([1.,1,2.2]),15.,37)-1)
    return a*.75+b*(.30+.55*low)+(.008+.020*low)*(r**7-.20)+(.003+.006*low)*(r2**4-.25)+.005*(fb(P,44.,2,41)-.5)
def normals(P,T): n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); N=np.zeros_like(P); [np.add.at(N,T[:,j],n) for j in range(3)]; return N/(np.linalg.norm(N,axis=1)[:,None]+1e-12)
def split(P,T,A,m,far):
    while True:
        E=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),axis=1); U,inv=np.unique(E,axis=0,return_inverse=True); inv=inv.ravel().reshape(3,-1).T; L=np.linalg.norm(P[U[:,0]]-P[U[:,1]],axis=1); cut=(L>far)&(m[U].min(1)>.02)
        if not cut.any(): return P,T,A,m
        id_=np.full(len(U),-1); id_[cut]=len(P)+np.arange(cut.sum()); u=U[cut]; P=np.concatenate([P,(P[u[:,0]]+P[u[:,1]])/2]); A=np.concatenate([A,(A[u[:,0]]+A[u[:,1]])/2]); m=np.concatenate([m,m[u].mean(1)]); O=[]
        for t,e in zip(T,id_[inv]):
            k=(e>=0).sum()
            if k==0: O.append(t); continue
            if k==3: a,b,c=t; x,y,z=e; O+=[(a,x,z),(x,b,y),(z,y,c),(x,y,z)]; continue
            if k==1: j=int(np.argmax(e>=0)); a,b,c=t[j],t[(j+1)%3],t[(j+2)%3]; x=e[j]; O+=[(a,x,c),(x,b,c)]; continue
            j=int(np.argmin(e>=0)); a,b,c=t[j],t[(j+1)%3],t[(j+2)%3]; y,z=e[(j+1)%3],e[(j+2)%3]; O+=[(z,y,c),(a,b,y),(a,y,z)]
        T=np.array(O)
def curve(P,T,N,it):
    """how far a place lies under (+) or over (-) the middle of its neighbours, after it steps"""
    Q=P.copy(); E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); E=np.concatenate([E,E[:,::-1]]); k=np.bincount(E[:,0],minlength=len(P))[:,None]+1e-9
    for _ in range(it): s=np.zeros_like(Q); np.add.at(s,E[:,0],Q[E[:,1]]); Q=.5*Q+.5*s/k
    return ((Q-P)*N).sum(1)
def lin(c): return c*c*(c*.3+.7)
def dye(l):      # linear to the byte whose tint it is
    x=np.linspace(0,1,2049); return np.interp(l,lin(x),x)
def snorm(N): q=np.round(np.clip(N,-1,1)*511).astype(np.int64)&1023; return (q[:,0]|q[:,1]<<10|q[:,2]<<20).astype(np.uint32)
def do(v,i,far,amount,plinth):
    m=v['m']==27; T=i.reshape(-1,3); bt=m[T].all(1); old=np.where(m)[0]; K,first,inv=np.unique((v['p'][old]*8192).round().astype(int),axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); mp=np.full(len(v),-1); mp[old]=inv
    P=v['p'][old[first]].astype(float); A=v['e'][old[first],2].astype(float)[:,None]; t=mp[T[bt]]; t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,2]!=t[:,0])]
    # the hump behind the neck stood higher than the head
    w=ease((P[:,1]+.47)/.10)*ease((.10-P[:,1])/.35)*ease((P[:,2]-2.90)/.25)*np.exp(-(P[:,0]/.30)**2); P[:,2]-=.075*w
    R=rockmask(P)
    if far: P,t,A,R=split(P,t,A,R,far)
    N=normals(P,t); foot=1-.55*ease((.02-P[:,1])/.12)*(P[:,2]<1.68); d=crag(P)*R*amount*foot; d=np.clip(d,-.045,.05); under=ease((P[:,2]-1.392)/.03); P=P+N*(d*under)[:,None]; N=normals(P,t)
    h1=curve(P,t,N,3 if far else 1); h2=curve(P,t,N,24 if far else 4); s1=h1/(np.std(h1)+1e-9); s2=h2/(np.std(h2)+1e-9); up=N[:,2]; a=A[:,0]/255; a=np.clip(a-.16*np.clip(s1,0,2)*R-.12*np.clip(s2,0,2)*R,.05,1)
    n=fb(P,5.,3,51); v1=fb(P*np.array([1,1,.12]),32.,2,61); fine=fb(P,60.,2,71)
    # slate black, cool; pale on what the rain washes, warm brown where hands and weather rub, small whitish crusts (film of February, 1050 to 1060 s)
    c=np.array([[.0150,.0165,.0172]])*(.62+.95*n)[:,None]; mixin=lambda c,x,k:c+(np.array([x])-c)*np.clip(k,0,1)[:,None]
    c=mixin(c,[.036,.043,.044],np.clip(up*.95-.12+(v1-.5)*1.3,0,.60)); c=mixin(c,[.030,.028,.024],np.clip(-s1*.22-s2*.12-.05,0,.38)*(1-R)); c=mixin(c,[.034,.039,.039],np.clip(-s1*.28-.06,0,.5)*R)
    patch=ease((fb(P,4.2,3,81)-.47)/.16)*ease((up+.42)/.7)*(1-.55*R)*ease((a-.35)/.4); patch=np.maximum(patch,.8*ease((-s2-.9)/1.6)*(1-R)*ease((up+.6)/.6))
    c=mixin(c,[.0045,.0048,.0050],np.clip(1.0-a*1.25+np.clip(s1,0,2)*.18,0,.85))
    out=np.zeros(len(P),dt); out['p']=P; out['n']=snorm(N); out['m']=27; out['uv'][:,0]=7; out['uv'][:,1]=patch; out['e'][:,0]=128; out['e'][:,2]=(a*255).round()
    # painted patina (metal.glsl): the blue is kept 3.5 times as strong, and always the strongest
    L=c/1.24; b=np.maximum(dye(L[:,2]*3.5),1.33*np.maximum(L[:,0],L[:,1])*0); rgb=np.stack([dye(L[:,0]),dye(L[:,1]),b],1); need=1.36*np.maximum(lin(rgb[:,0]),lin(rgb[:,1])); rgb[:,2]=np.maximum(rgb[:,2],dye(need)); out['c']=(rgb*255).round().clip(0,255)
    st=np.where(~m)[0]; s=v[st].copy(); s['m']=plinth[0]; s['c']=np.clip(s['c'].astype(float)/np.array([160,158,144])*np.array(plinth[1]),0,255); mp2=np.full(len(v),-1); mp2[st]=len(out)+np.arange(len(st)); ts=mp2[T[(~m)[T].all(1)]]
    return np.concatenate([out,s]),np.concatenate([t,ts]).reshape(-1).astype(np.uint32)
if __name__=='__main__':
    h,L=load(sys.argv[1]); PL=(79,(134,133,112)); Q=[do(*L[0],.0165,1.,PL),do(*L[1],0,.8,PL),do(*L[2],0,.5,PL)]; print([(len(v),len(i)//3) for v,i in Q],[(len(v),len(i)//3) for v,i in L]); save(sys.argv[2],h,Q)
