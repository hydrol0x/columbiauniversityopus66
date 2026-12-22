"""python3 pvw.py OUT.jpg name[,name] [lod] [views: q34 rear side front close ...]   quick look at a vehicle without Blender; NOSIMP=1 (default) skips the simplifier"""
import sys, os, time, subprocess
V=os.path.dirname(os.path.abspath(__file__)); W=os.environ.get("WT","/home/user/columbiauniversityopus66/.claude/worktrees/agent-a8603a64798d56e99"); sys.path[:0]=[V+"/shim",V+"/site",W+"/tools/blender"]
import numpy as np, bpy, types, mathutils, mathutils.geometry as _g, mapbox_earcut as _ec
def _tess(polys):
    P=[(p[0],p[1]) for q in polys for p in q]; e=np.cumsum([len(q) for q in polys]).astype(np.uint32); r=_ec.triangulate_float64(np.array(P,np.float64),e); return [tuple(int(i) for i in t) for t in np.array(r).reshape(-1,3)]
_g.tessellate_polygon=_tess; sys.modules['mathutils.geometry']=_g; _b=types.ModuleType('mathutils.bvhtree'); _b.BVHTree=None; sys.modules['mathutils.bvhtree']=_b
sys.argv=[sys.argv[0]]+sys.argv[1:]
import street_lib as L, street_body as SB
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from PIL import Image
L.mat=lambda spec: (spec,(255,255,255)) if isinstance(spec,str) else spec
def bobj(s,name="o"):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in s.v],[],s.f); me.materials=[L.mat(k) for k in s.mats]; me.polygons.material_index=list(s.m); me.ang=s.ang; return bpy.data.objects.new(name,me)
L.B.obj=bobj
_F={}
def text(s,t,size,m,z=.0015,align="CENTER",bold=False,res=2,sx=1.,ls=1.,font=None):
    if L.Q>1: return
    from fontTools.ttLib import TTFont; from fontTools.pens.recordingPen import DecomposingRecordingPen
    p=font or "/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf"%("Bold" if bold else "Regular")
    if p not in _F: f=TTFont(p); _F[p]=(f,f.getGlyphSet(),f.getBestCmap(),f["head"].unitsPerEm)
    f,gs,cm,up=_F[p]; lines=t.split("\n"); y0=-size*.36+(len(lines)-1)*size*ls*.5
    for li,line in enumerate(lines):
        x=0; C=[]
        for ch in line:
            g=gs[cm[ord(ch)]]; pen=DecomposingRecordingPen(gs); g.draw(pen); cur=[]
            for op,a in pen.value:
                if op=="moveTo": cur=[a[0]]
                elif op=="lineTo": cur.append(a[0])
                elif op=="qCurveTo":
                    pts=list(a); q0=cur[-1]
                    if pts[-1] is None: pts=pts[:-1]
                    for i in range(len(pts)-1):
                        c=pts[i]; e=pts[i+1] if i==len(pts)-2 else ((pts[i][0]+pts[i+1][0])/2,(pts[i][1]+pts[i+1][1])/2)
                        for k in (1,2): u=k/2; cur.append(((1-u)**2*q0[0]+2*u*(1-u)*c[0]+u*u*e[0],(1-u)**2*q0[1]+2*u*(1-u)*c[1]+u*u*e[1]))
                        q0=e
                elif op=="closePath" and len(cur)>2: C.append([(x+q[0],q[1]) for q in cur])
            x+=g.width
        off=-x/2 if align=="CENTER" else 0; k=size/up
        # group holes with their outer loops (TrueType: outer clockwise)
        out=[c for c in C if L.area2(c)<0]; ins=[c for c in C if L.area2(c)>=0]
        for o in out:
            xs=[q[0] for q in o]; ys=[q[1] for q in o]; h=[c for c in ins if min(xs)<=c[0][0]<=max(xs) and min(ys)<=c[0][1]<=max(ys)]; P=[[Vector((q[0],q[1],0)) for q in c] for c in [o]+h]; fl=sum(P,[]); T=[]
            for a,b,c in tessellate_polygon(P): T.append((a,b,c) if (fl[b]-fl[a]).cross(fl[c]-fl[a]).z>0 else (a,c,b))
            s.add([((q.x+off)*k*sx,q.y*k+y0-li*size*ls,z) for q in fl],T,m)
L.B.text=text
if os.environ.get("NOSIMP","1")=="1": SB.Shell.simplify=lambda s,*a,**k: s
def tris(objs):
    P,N,M=[],[],[]
    for o in objs:
        me=o.data; v=np.array(me.v,float); F=me.f; mi=np.array(me.polygons.material_index); T=[]; Tm=[]; Tl=[]; nl=0
        for i,f in enumerate(F):
            for k in range(1,len(f)-1): T.append((f[0],f[k],f[k+1])); Tm.append(i); Tl.append((nl,nl+k,nl+k+1))
            nl+=len(f)
        T=np.array(T); Tm=np.array(Tm); Tl=np.array(Tl)
        if me.ln is not None: ln=np.array([tuple(x) for x in me.ln]); n=ln[Tl]
        else:       # fix inside-out closed islands is Blender's job; area weighted normals split at the angle
            fn=np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]]); ar=np.linalg.norm(fn,axis=1); u=fn/np.maximum(ar,1e-12)[:,None]; n=np.repeat(u[:,None],3,1); ca=np.cos(np.radians(getattr(me,"ang",40)))
            key=T.reshape(-1); o_=np.argsort(key,kind="stable"); ks=key[o_]; st=np.flatnonzero(np.r_[True,ks[1:]!=ks[:-1]]); en=np.r_[st[1:],len(ks)]; nn=n.reshape(-1,3).copy()
            for a,b in zip(st,en):
                c=o_[a:b]; t=c//3; U=u[t]; w=(U@U.T>ca)*ar[t][None]; q=w@U; nn[c]=q/np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-12)
            n=nn.reshape(-1,3,3)
        P.append(v[T]); N.append(n); M.append(np.array([list(range(1)) for _ in range(0)]) if False else mi[Tm]); M[-1]=[me.materials[k] for k in M[-1]]
    return np.concatenate(P),np.concatenate(N),sum(M,[])
RG=dict(CARPAINT=(.08,0,1,0),CARGLASS=(.04,0,2,0),GLASS=(.05,0,2,0),CHROME=(.1,1,0,0),ALU=(.34,1,0,0),RUBBER=(.8,0,0,0),DARK=(.95,0,0,0),HEAD=(.1,0,1,.4),TAIL=(.2,0,1,.35),SIGN=(.5,0,0,.1),SASH=(.45,0,0,0),IRON=(.45,0,0,0),FABRIC=(.9,0,0,0))
PAINT=tuple(int(q)/255 for q in os.environ.get("PAINT","235,236,238").split(","))
def dump(objs,path):
    P,N,M=tris(objs); a=np.zeros((len(P),25),np.float32); a[:,:9]=P.reshape(-1,9); a[:,9:18]=N.reshape(-1,9); C={}
    for i,m in enumerate(M):
        if m not in C: b=L.SHOW.get(m[0],(.6,)*3); t=PAINT if m[0]=="CARPAINT" else (1,)*3; C[m]=tuple(b[k]*(m[1][k]/255*t[k])**2.2 for k in range(3))+RG.get(m[0],(.6,0,0,0))
        a[i,18:]=C[m]
    a.tofile(path); return P
VW=dict(q34=((-.75,-1,.28),4.6,38),rear=((.8,1,.3),4.6,38),side=((1,0,.04),6.4,28),kerb=((-1,.02,.04),6.4,28),front=((-.12,-1,.12),4.6,34),back=((.12,1,.12),4.6,34),near=((-1,-.55,.55),2.9,60),nearr=((-1,.62,.55),2.9,60),top=((-.5,-.6,1.3),5.,40))
def look(objs,vs,res=(800,480),scale=1.):
    f=V+"/tmp_%d.bin"%os.getpid(); P=dump(objs,f); c=(P.reshape(-1,3).min(0)+P.reshape(-1,3).max(0))/2; hl=P[...,1].max(); I=[]
    for v in vs:
        d,r,fo=VW[v] if isinstance(v,str) else v[:3]; at=np.array(v[3]) if not isinstance(v,str) and len(v)>3 else c; d=np.array(d,float); d/=np.linalg.norm(d); e=at+d*r*scale; o=V+"/tmp_%d.ppm"%os.getpid(); subprocess.check_call([V+"/pv",f,o,str(res[0]),str(res[1])]+["%.4f"%q for q in (*e,*at)]+[str(fo),"%.2f"%hl]); I.append(Image.open(o).convert("RGB").copy())
    os.remove(f); os.remove(o); return I
def sheet(I,out,cols=2):
    w,h=I[0].size; r=(len(I)+cols-1)//cols; S=Image.new("RGB",(w*cols,h*r)); [S.paste(i,(k%cols*w,k//cols*h)) for k,i in enumerate(I)]; S.save(out,quality=90)
if __name__=="__main__":
    out,names=sys.argv[1],sys.argv[2].split(","); lod=int(sys.argv[3]) if len(sys.argv)>3 else 0; vs=sys.argv[4].split(",") if len(sys.argv)>4 else ["q34","rear","side","front"]; I=[]
    a=sys.argv; sys.argv=[a[0],"--",V+"/mdl"]; import importlib; mod=importlib.import_module(os.environ.get("MOD","street_cars")); T=dict(mod.T)
    for n in names:
        t=time.time(); L.Q=lod; [setattr(m,"Q",lod) for m in (sys.modules["street_lib"],)]; r=T[n]["fn"](); r=r if isinstance(r,(list,tuple)) else [r]; o=[x.obj(n) if isinstance(x,L.B) else x for x in r]; k=sum(sum(len(f)-2 for f in q.data.f) for q in o); print(n,"lod",lod,"tris",[sum(len(f)-2 for f in q.data.f) for q in o],"%.1fs"%(time.time()-t),flush=True)
        P=np.array(sum([[tuple(p) for p in q.data.v] for q in o],[])); print("  box",P.min(0).round(2),P.max(0).round(2)); sc=float(os.environ.get("SC",0)) or max(1,np.ptp(P[:,1])/4.8); I+=look(o,vs,scale=sc)
    sheet(I,out,int(os.environ.get("COLS",2)))
