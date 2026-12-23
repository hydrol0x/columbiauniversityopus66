import sys; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools/blender')
from ornaments import *
reset()
import bmesh
G=Grid((-.5,-.5,-.5),(.5,.5,.5),.02); G.ell((0,0,0),(.3,.2,.35),.02); G.tube([(0,0,0),(.4,0,.3)],[.05,.01],.02)
for o in G.mesh("a",mat("BRONZE"),[2000,400,100,40]):
    bm=bmesh.new(); bm.from_mesh(o.data); print("INFO",len(o.data.polygons),"nonman",sum(not e.is_manifold for e in bm.edges))
L=lionmask([1500,450,120])
for o in L:
    bm=bmesh.new(); bm.from_mesh(o.data); print("INFO",len(o.data.polygons),"nonman",sum(not e.is_manifold for e in bm.edges)); 
    seen=set(); n=0
    for v in bm.verts:
        if v in seen: continue
        n+=1; st=[v]; seen.add(v)
        while st:
            a=st.pop()
            for e in a.link_edges:
                b=e.other_vert(a)
                if b not in seen: seen.add(b); st.append(b)
    print("INFO comps",n)
