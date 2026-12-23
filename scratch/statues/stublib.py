"""lets the sculpting volume of tools/blender/sculptlib.py run outside Blender (numpy only) for fitting and measuring"""
import sys,types
for m in ('bpy','bmesh','mathutils','mathutils.bvhtree'): sys.modules.setdefault(m,types.ModuleType(m))
mx=types.ModuleType('mexport'); mx.OUT='/tmp'; mx.mat=mx.export=mx.preview=mx.reset=lambda *a,**k: None; sys.modules['mexport']=mx
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/tools/blender')
from sculptlib import *
import sculptlib as sl
class PF(Grid):
    """the same volume sampled at a list of points"""
    def __init__(s,P): P=np.asarray(P,np.float32); s.P=(P[:,0],P[:,1],P[:,2]); s.h=.004; s.f=np.full(len(P),10.,np.float32); s.M=None; s.n=None; s.lo=P.min(0)
    def win(s,lo,hi,pad): return (slice(None),),s.P
    def tube(s,pts,rad,k=.02,cut=False,flat=None,sp=0,seg_k=0.):
        q=s.sc(); p=np.asarray(pts,float); r=np.broadcast_to(np.asarray(rad,float),(len(p),))
        if sp: c=spline(np.column_stack([p,r]),sp); p,r=c[:,:3],np.maximum(c[:,3],1e-4)
        p=s.tr(p); r=r*q; fl=None if flat is None else (unit(flat[0]) if s.M is None else s.M[0]@unit(flat[0]),flat[1]); kk=k*q; D=np.full(len(s.f),10.,np.float32)
        for i in range(len(p)-1): D=smin(D,d_seg(s.P,p[i],p[i+1],r[i],r[i+1],fl).astype(np.float32),seg_k*q)
        s.f=-smin(-s.f,D,kk) if cut else smin(s.f,D,kk)
