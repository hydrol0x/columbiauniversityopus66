# every bed of the layout: centre, area, best film views -> crops
import struct,sys,numpy as np,json,shapely,cv2
from shapely.geometry import Polygon
from shapely.ops import unary_union
S='/tmp/claude-0/s/948675706019/scratchpad/'; R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2c7b5ea3477d2b4e/'
sys.path.insert(0,S); import os; os.chdir(R); import film as F
d=open(R+'assets/world/ground.bin','rb').read(); n,=struct.unpack_from('<i',d,0); o=4; T={}
for _ in range(n):
    L=d[o]; k=d[o+1:o+1+L].decode(); o+=1+L; m,=struct.unpack_from('<i',d,o); o+=4; T[k]=np.frombuffer(d,'<f4',m*9,o).reshape(m,3,3); o+=m*36
print({k:len(v) for k,v in T.items()})
z=dict(np.load(F.REF+'index.npz')); POS={f:F.poses(f) for f in ('tour','feb21','kid')}; out=[]
for k in ('ivy','mulch'):
    P=[Polygon(t[:,:2]).buffer(.02) for t in T[k] if abs(t[0,0])<200 and -330<t[0,1]<330]; U=unary_union(P); G=list(U.geoms) if hasattr(U,'geoms') else [U]
    for g in G:
        if g.area<2: continue
        c=g.representative_point(); t=T[k]; near=t[np.argmin(np.hypot(t[:,:,0].mean(1)-c.x,t[:,:,1].mean(1)-c.y))]; zz=near[:,2].mean(); b=g.bounds; out.append((k,g,c.x,c.y,float(zz),b,g.area))
out.sort(key=lambda r:(-round(r[3]/30),r[2])); json.dump([(r[0],r[2],r[3],r[4],r[5],r[6]) for r in out],open(S+'plants/beds.json','w'))
def views(x,y,zz,films=[f for f in ('tour','feb21','kid','oct23') if f+'_s' in z]):
    rows=[]
    for f in films:
        ss,X=z[f+'_s'],z[f+'_x']; P=POS[f]; F.lens(f); F.size(3840,2160)
        for i,s in enumerate(ss):
            c=P.get(str(s))
            if c is None: continue
            p=np.array([[x,y,zz]]); uv,dd=F.v.project(p,c); u,w=uv[0]
            if float(dd[0])<.5 or not(200<u<3640 and 100<w<2060): continue
            q=X[i,max(0,int(w/24)-2):int(w/24)+3,max(0,int(u/24)-2):int(u/24)+3].reshape(-1,3); r=np.linalg.norm(p[0]-np.array(c[:3])); dn=np.linalg.norm(q-p[0],axis=1)
            if not np.nanmin(np.where(np.isfinite(dn),dn,9e9))<max(1.2,r*.08): continue
            rows.append((F.v.focal(c[5])/r*(3 if f=='tour' else 1),f,int(s),int(u),int(w),r))
    rows.sort(reverse=True); return rows
i=0
for n,r in enumerate(out):
    v=[]; seen=set()
    for q in views(r[2],r[3],r[4]+.1):
        if q[1] in seen: continue
        seen.add(q[1]); v.append(q)
    print(n,r[0],'x %.1f..%.1f y %.1f..%.1f z %.2f area %.0f'%(r[5][0],r[5][2],r[5][1],r[5][3],r[4],r[6]),' '.join('%s:%d@%d,%d(%.0fm)'%(q[1],q[2],q[3],q[4],q[5]) for q in v))
