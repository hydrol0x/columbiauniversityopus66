"""Fewer triangles for solid parts (cabin, lamps, mirrors ...). Each part is thinned to several sizes and its distance from the fine part is measured;
then every part of a group gets the size at which the whole group stays within its number of triangles with the same error everywhere.
blender -b -P car_thin.py -- in.npz out.npz      (called by car_near.py)"""
import bpy,sys,json,numpy as np; from mathutils.bvhtree import BVHTree; from mathutils import Vector
def obj(X,T): me=bpy.data.meshes.new('m'); me.from_pydata(X.tolist(),[],T.tolist()); me.update(); o=bpy.data.objects.new('o',me); bpy.context.scene.collection.objects.link(o); return o
def weld(X,T,e=3e-5): k=np.round(X/e).astype(np.int64); _,i,v=np.unique(k,axis=0,return_index=True,return_inverse=True); T=v.ravel()[T]; T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]; T=T[np.unique(np.sort(T,1),axis=0,return_index=True)[1]]; return X[i],T
def off(o,ratio):
    for m in list(o.modifiers): o.modifiers.remove(m)
    m=o.modifiers.new('d','DECIMATE'); m.ratio=ratio; m.use_collapse_triangulate=True; g=bpy.context.evaluated_depsgraph_get(); g.update(); e=o.evaluated_get(g).to_mesh(); e.calc_loop_triangles(); X=np.zeros(len(e.vertices)*3); e.vertices.foreach_get('co',X); T=np.zeros(len(e.loop_triangles)*3,int); e.loop_triangles.foreach_get('vertices',T); o.evaluated_get(g).to_mesh_clear(); return X.reshape(-1,3),T.reshape(-1,3)
def err(P,X,T):
    if len(T)<2: return 9.
    b=BVHTree.FromPolygons(X.tolist(),T.tolist()); d=[b.find_nearest(Vector(p)) for p in P]; return float(np.percentile([q[3] if q[3] is not None else 9. for q in d],98))
def dress(X,T,X0,N0,T0):
    """normals of the fine part, one set per corner where it has an edge"""
    b=BVHTree.FromPolygons(X0.tolist(),T0.tolist()); c=X[T].mean(1); f=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]); f/=np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-15); V=[];M=[];O=[];seen={}
    for t,(tri,ce,fn) in enumerate(zip(T,c,f)):
        r=[]
        for v in tri:
            p=X[v]+.12*(ce-X[v]); h=b.find_nearest(Vector(p)); n=fn
            if h[2] is not None: q=T0[h[2]]; a,b_,c_=X0[q]; w=np.linalg.solve(np.stack([b_-a,c_-a,np.cross(b_-a,c_-a)+1e-18],1)+1e-15*np.eye(3),np.array(h[0])-a) if np.linalg.norm(np.cross(b_-a,c_-a))>1e-14 else np.zeros(3); m=N0[q[0]]*(1-w[0]-w[1])+N0[q[1]]*w[0]+N0[q[2]]*w[1]; l=np.linalg.norm(m); m=m/l if l>1e-9 else fn; s=m@fn; n=m if s>.25 else (-m if s<-.25 else fn)
            k=(int(v),*np.round(n*6).astype(int)); 
            if k not in seen: seen[k]=len(V); V.append(X[v]); M.append(n)
            r.append(seen[k])
        O.append(r)
    return np.array(V),np.array(M),np.array(O,np.int32)
a=sys.argv[sys.argv.index('--')+1:]; d=np.load(a[0]); J=json.loads(str(d['info'])); out={}; tab=[]; np.random.seed(1)
for i,j in enumerate(J['parts']):
    X,T=d[f'X{i}'].astype(float),d[f'T{i}']; X,T=weld(X,T); o=obj(X,T); P=X[np.random.permutation(np.unique(T))[:400]]; L=[(len(T),0.,None)]; n=len(T); k=n
    while k>12:
        k*=.62; Y,U=off(o,k/n)
        if len(U)<2: break
        e=err(P,Y,U); L.append((len(U),e,(Y,U)))
        if e>.03 or len(U)>1.6*k+20: break
    tab.append(L)
for g,(budget,most) in J['groups'].items():
    ids=[i for i,j in enumerate(J['parts']) if j['group']==g]; w=[J['parts'][i]['copies'] for i in ids]; pick=lambda tol:[min((l for l in tab[i] if l[1]<=tol*J['parts'][i]['ease']),key=lambda l:l[0]) for i in ids]; lo,hi=0.,most
    for _ in range(24): m=.5*(lo+hi); s=sum(c*l[0] for c,l in zip(w,pick(m))); lo,hi=(m,hi) if s>budget else (lo,m)
    ch=pick(hi); print('GROUP',g,'triangles',sum(c*l[0] for c,l in zip(w,ch)),'of',sum(c*tab[i][0][0] for c,i in zip(w,ids)),'error %.2f mm'%(hi*1e3))
    for i,l in zip(ids,ch): X0,N0,T0=d[f'X{i}'].astype(float),d[f'N{i}'].astype(float),d[f'T{i}']; Y,U=l[2] if l[2] else weld(X0,T0); out[f'X{i}'],out[f'N{i}'],out[f'T{i}']=dress(Y,U,X0,N0,T0)
np.savez(a[1],**out)
