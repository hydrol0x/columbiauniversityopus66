# blender -b --python zfight.py -- names : area of triangles lying within .7 mm of another, differently coloured, same-facing triangle
import sys; sys.path.insert(0,"/tmp/claude-0/s/948675706019/scratchpad/agentB"); from rd import *; from mathutils.bvhtree import BVHTree; from mathutils import Vector
for n in sys.argv[sys.argv.index("--")+1:]:
    q=load(R+"assets/models/"+n+".mdl"); rep=[]
    for l,(v,i) in enumerate(q["lods"][:2]):
        P=v[:,:12].copy().view(np.float32).astype(float); t=i.reshape(-1,3); g=np.cross(P[t[:,1]]-P[t[:,0]],P[t[:,2]]-P[t[:,0]]); a=np.linalg.norm(g,axis=1); k=a>1e-8; t=t[k]; N=g[k]/a[k][:,None]; a=a[k]/2; col=v[t[:,0]][:,24:28]
        T=BVHTree.FromPolygons([Vector(p) for p in P],t.tolist()); out={}; big={}
        for j in range(len(t)):
            A_,B_,C_=P[t[j]]
            for w in ((1/3,1/3,1/3),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6)):
                c=Vector(A_*w[0]+B_*w[1]+C_*w[2]); m=Vector(N[j])
                for hit in T.find_nearest_range(c,.0007):
                    o=hit[2]
                    if o!=j and Vector(N[o]).dot(m)>.98 and tuple(col[o])!=tuple(col[j]): key=tuple(sorted((nm[col[j][3]]+str(tuple(int(x) for x in col[j][:3])),nm[col[o][3]]+str(tuple(int(x) for x in col[o][:3]))))); out[key]=out.get(key,0)+a[j]/4; big[key]=max(big.get(key,(0,)),(a[j],tuple(c.to_tuple(2)),tuple(m.to_tuple(1)))); break
        rep+= [(l,round(x*1e4,1),*k_,big[k_][1:]) for k_,x in sorted(out.items(),key=lambda y:-y[1]) if x*1e4>.6][:7]
    print("ZF",n,"clean" if not rep else "")
    for r in rep: print("   lod",r[0],r[1],"cm2",r[2],"/",r[3],r[4])
