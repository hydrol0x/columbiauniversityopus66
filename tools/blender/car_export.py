"""The near and the far version of a car (car_near.py) as a model of the engine, and its maps as one file.
blender -b -P car_export.py -- near_folder far_folder name out_folder      writes name.mdl (three versions) and name.tex
Every corner tells the shader (shaders/auto.glsl) in ex[3] what it belongs to; ex[0] = 252 marks what turns with a wheel, ex[2] how open the place is."""
import bpy,sys,os,pickle,struct,zlib,math,numpy as np; from mathutils import Vector; from mathutils.bvhtree import BVHTree
SASH,ALU,PAINT,GLASS,RUBBER,CHROME,FABRIC,SIGN,TAIL,HEAD,DARK=30,29,37,38,39,40,42,44,45,46,49
# tag of car_shell.py: (material of the engine, number of the part, colour in linear light)
BODY,TYRE,BORDER,NET,RIM,STEEL,SATIN,BLACK,CHR,CLOTH,SOFT,FRIT,PLATE_,GUIDE_,AMBER_,GLOWS,LINING,MIR,EDGE,NUT=range(1,21); WINDOW,COVER,REDCOVER,LENS_=30,31,32,33
KIND={1:(PAINT,EDGE,1.),2:(GLASS,WINDOW,1.),3:(DARK,SATIN,.013),4:(DARK,RIM,.45),5:(GLASS,COVER,1.),6:(DARK,SATIN,.020),7:(DARK,BLACK,.004),8:(RUBBER,TYRE,.018),9:(CHROME,CHR,.80),10:(GLASS,REDCOVER,1.),11:(HEAD,GUIDE_,.70),12:(CHROME,STEEL,.42),13:(DARK,CLOTH,.090),14:(DARK,SOFT,.045),15:(GLASS,MIR,.85),16:(DARK,FRIT,.003),17:(HEAD,AMBER_,.40),18:(GLASS,LENS_,1.),19:(TAIL,GLOWS,.30),20:(SIGN,PLATE_,.70),21:(DARK,LINING,.020)}
def flat(X,N,T): return X[T].reshape(-1,3),N[T].reshape(-1,3)
def load(folder):
    """corners of all triangles: places, normals, uv, (material, part, colour, turns)"""
    out,w=pickle.load(open(os.path.join(folder,'near.pkl'),'rb')); P=[];N=[];U=[];K=[]
    def add(tag,X,M,T,uv,tex,wheel=0,left=False):
        m,k,c=KIND[tag]
        if tex=='body' and m!=GLASS: k=BODY      # panes and covers keep their number: carglass.frag takes the same map for them
        elif tex=='border': k=BORDER
        elif tex=='net': k=NET
        p,n=flat(X,M,T); P.append(p); N.append(n); U.append(np.zeros((len(p),2)) if uv is None else uv[T].reshape(-1,2)); K.append(np.tile([m,k,int(round(255*c**.5)),wheel],(len(p),1)))
    for tag,X,M,T,uv,tex,c in out:
        X,M=X.astype(float),M.astype(float); add(tag,X,M,T,uv,tex)
        if c==2: add(tag,X*[-1,1,1],M*[-1,1,1],T[:,::-1],uv,tex)
    for name,x,y in w['places']:
        for s in (1,-1):
            for tag,(X,M,T),uv in w['wheel']: add(tag,X*[s,s,1]+[s*x,y,w['z']],M*[s,s,1],T,uv,None,252)
            for tag,(X,M,T),_ in w[name]: X=X+[x,y,w['z']]; add(tag,X*[s,1,1],M*[s,1,1],T if s>0 else T[:,::-1],None,None,253)
    return [np.concatenate(a) for a in (P,N,U,K)]
def openness(P,N,K,dist=1.4,S=48):
    """share of the sky a place sees, light through windows and covers included"""
    solid=np.repeat(K[::3,0]!=GLASS,3); Q=P[solid]; V=[tuple(p) for p in Q.tolist()]; tri=[(i,i+1,i+2) for i in range(0,len(Q),3)]; b=len(V); r=30; V+=[(-r,-r,0),(r,-r,0),(r,r,0),(-r,r,0)]; tri+=[(b,b+1,b+2),(b,b+2,b+3)]; t=BVHTree.FromPolygons(V,tri)
    key=np.round(np.concatenate([P*2000,N*8],1)).astype(np.int64); _,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1); D=[]
    for i in range(S): a=i*2.39996; q=math.sqrt((i+.5)/S); D.append((q*math.cos(a),q*math.sin(a),math.sqrt(1-q*q)))
    out=np.ones(len(ix),np.float32)
    for k,i in enumerate(ix):
        n=Vector(N[i]).normalized(); a=Vector((0,0,1)) if abs(n.z)<.9 else Vector((1,0,0)); tx=n.cross(a).normalized(); ty=n.cross(tx); o=Vector(P[i])+n*.0025; h=0.
        for d in D:
            hit=t.ray_cast(o,tx*d[0]+ty*d[1]+n*d[2],dist)
            if hit[0] is not None: h+=1-hit[3]/dist*.6
        out[k]=max(.03,1-h/S)
    return out[inv]
def thinned(P,N,K,U,want):
    """the last version: solid shapes, windows dark; each kind of material thinned by itself"""
    R=[]
    for (sel,n) in want:
        X=P[sel]; q=np.round(X/1e-3).astype(np.int64); _,i,v=np.unique(q,axis=0,return_index=True,return_inverse=True); T=v.reshape(-1,3); T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]; Y=X[i]; M=N[sel]; me=bpy.data.meshes.new('m'); me.from_pydata(Y.tolist(),[],T.tolist()); me.update(); o=bpy.data.objects.new('o',me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,n/len(T)); m.use_collapse_triangulate=True; g=bpy.context.evaluated_depsgraph_get(); g.update(); e=o.evaluated_get(g).to_mesh(); e.calc_loop_triangles(); A=np.zeros(len(e.vertices)*3); e.vertices.foreach_get('co',A); A=A.reshape(-1,3); F=np.zeros(len(e.loop_triangles)*3,int); e.loop_triangles.foreach_get('vertices',F); F=F.reshape(-1,3)
        b=BVHTree.FromPolygons(X.tolist(),[(j,j+1,j+2) for j in range(0,len(X),3)]); p=A[F]; c=p.mean(1,keepdims=True); p_=p+(c-p)*.15; nn=np.zeros_like(p); fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-12)
        for a in range(len(p)):
            for j in range(3): h=b.find_nearest(Vector(p_[a,j])); z=M[h[2]*3:h[2]*3+3].mean(0) if h[2] is not None else fn[a]; nn[a,j]=z if z@fn[a]>.3 else fn[a]
        R.append((p.reshape(-1,3),nn.reshape(-1,3),np.zeros((len(p)*3,2)),np.tile(K[sel][0],(len(p)*3,1))))
    return [np.concatenate(a) for a in zip(*R)]
def pack(P,N,U,K,A):
    n=np.clip(np.round(N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)*511),-511,511).astype(np.int32)&1023; r=np.zeros(len(P),np.dtype([('p','<f4',3),('n','<u4'),('uv','<f4',2),('c','u1',3),('m','u1'),('e','u1',4)])); r['p']=P; r['n']=(n[:,0]|n[:,1]<<10|n[:,2]<<20).astype(np.uint32); r['uv']=U; r['c']=np.where((K[:,1]==BODY)|(K[:,1]==EDGE),255,K[:,2])[:,None]; r['m']=K[:,0]; r['e'][:,0]=np.where(K[:,3]>0,K[:,3],128); r['e'][:,2]=np.clip(A*255,0,255); r['e'][:,3]=K[:,1]; u,inv=np.unique(r,return_inverse=True); t=inv.reshape(-1,3).astype(np.uint32); ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]); return u,t[ok].reshape(-1)
def store(path,raw,stride): raw+=b'\0'*(-len(raw)%stride); a=np.frombuffer(raw,np.uint8).reshape(-1,stride); d=np.diff(a.astype(np.int16),axis=0,prepend=np.zeros((1,stride),np.int16)).astype(np.uint8); open(path,'wb').write(struct.pack('<II',len(raw),stride)+zlib.compress(d.T.tobytes(),9))
def picture(path): i=bpy.data.images.load(path); i.colorspace_settings.name='Non-Color'; w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); return np.round(a.reshape(h,w,4)[::-1]*255).astype(np.uint8)
if __name__=='__main__':
    near,far,name,folder=sys.argv[sys.argv.index('--')+1:][:4]; bpy.ops.wm.read_factory_settings(use_empty=True); L=[load(near),load(far)]
    P,N,U,K=L[1]; w=K[:,3]>0; k=K[:,1]; c0=P.reshape(-1,3,3).mean(1).repeat(3,0); shut=np.abs(c0[:,1])<3; s=lambda *a:np.isin(k,a); outer=lambda q:q&~w
    want=[(outer(s(BODY,EDGE)),1250),(outer(s(WINDOW)),190),(outer(s(COVER)),50),(outer(s(REDCOVER)),50),(outer(s(NET)),60),(outer(s(SATIN)),220),(outer(s(BLACK,LINING)),140),(outer(s(PLATE_)),4)]+[(w&s(t)&(np.sign(P[:,0])==a)&(np.sign(P[:,1])==b),n) for a in (1,-1) for b in (1,-1) for t,n in ((TYRE,70),(RIM,50))]; want=[(q,n) for q,n in want if q.sum()>=3]; f=thinned(P,N,K,U,want); fk=f[3]; far_={WINDOW:0,COVER:0,REDCOVER:0}      # far off the windows are dark panes (car.glsl draws a cabin behind them), lamps closed lenses
    fk[fk[:,1]==COVER,0]=HEAD; fk[fk[:,1]==REDCOVER,0]=TAIL; fk[np.isin(fk[:,1],(COVER,REDCOVER)),2]=200; fk[np.isin(fk[:,1],(WINDOW,COVER,REDCOVER)),1]=0; fk[fk[:,1]==BODY,1]=EDGE; fk[fk[:,1]==NET,1]=SATIN; L.append(f); body=b''; cnt=[]; rad=0
    for P,N,U,K in L: A=openness(P,N,K); v,i=pack(P,N,U,K,A); rad=max(rad,float(np.linalg.norm(P,axis=1).max())); body+=struct.pack('<ii',len(v),len(i))+v.tobytes()+i.astype('<u4').tobytes(); cnt.append((len(i)//3,len(v)))
    store(os.path.join(folder,name+'.mdl'),struct.pack('<iffffiii',3,rad,16.,55.,500.,1,1,0)+body,32)
    # maps: normals of the body 1024 x 1024 as half floats; tyre (two of the normal, groove light) above the glass border, 2048 x 1024 with four bytes; the tyre only with the sedan, the others share it (src/autos.cpp)
    t=picture(os.path.join(near,'tyre_normal.png')); t[...,2]=picture(os.path.join(near,'tyre_light.png'))[...,0]; t[...,3]=255; b=picture(os.path.join(near,'border.png')); b=b.reshape(512,2,2048,4).mean(1).astype(np.uint8); b[...,3]=b[...,0]; b[...,:2]=128; b[...,2]=255; own=np.load(os.path.join(near,'body_own.npy')); m=np.concatenate([t,b]) if name=='car_sedan' else b; assert m.shape[1:]==(2048,4) and own.shape==(1024,1024,2),(m.shape,own.shape)
    store(os.path.join(folder,name+'.tex'),own.astype('<f2').tobytes()+m.tobytes(),4); print('EXPORT',name,cnt,'radius %.2f'%rad,[os.path.getsize(os.path.join(folder,name+e))//1024 for e in ('.mdl','.tex')],'KB')
