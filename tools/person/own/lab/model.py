# side A's own class for GNM (finer ears and all), the picture places, and what I need of it
import sys, os, numpy as np, pickle
from gl import *
sys.path.insert(0,L+'A/tools/person')
import gnm as A
_g=None
def G():
    global _g
    if _g is None:
        f=L+'w/gnm_f.pkl'
        if os.path.exists(f):
            _g=A.Gnm.__new__(A.Gnm); _g.__dict__.update(pickle.load(open(f,'rb'))); _g.B=np.load(L+'w/gnm_B.npy',mmap_mode='r'); _g.E=np.load(L+'w/gnm_E.npy',mmap_mode='r')
        else:
            _g=A.Gnm(L+'gnm/gnm_head_v3.npz'); np.save(L+'w/gnm_B.npy',_g.B.astype('f4')); np.save(L+'w/gnm_E.npy',_g.E.astype('f4')); d={k:v for k,v in _g.__dict__.items() if k not in ('B','E')}; pickle.dump(d,open(f+'.%d'%os.getpid(),'wb')); os.replace(f+'.%d'%os.getpid(),f)
        _g.look={}
    return _g
VS2='''#version 330
in vec2 u; in vec3 b; in float t; out vec3 B; flat out float I; void main(){ B=b; I=t; gl_Position=vec4(u*2.-1.,0.,1.); }'''
FS2='''#version 330
in vec3 B; flat in float I; out vec4 o; void main(){ o=vec4(B.xy,I+1.,1.); }'''
def sheet(size):
    """every pixel of the picture: which triangle of the model's skin and where in it (row 0: v = 0)"""
    f=L+'w/sheet%d.npz'%size
    if os.path.exists(f): z=np.load(f); return z['tri'],z['b']
    g=G(); m=g.on('skin'); ids=np.nonzero(m)[0]; U=A.warp(g.U)[m].astype('f4'); n=len(ids); d=np.concatenate([U.reshape(-1,2),np.tile(np.eye(3,dtype='f4'),(n,1)),np.repeat(np.arange(n),3)[:,None].astype('f4')],1).astype('f4'); c=ctx(); p=c.program(vertex_shader=VS2,fragment_shader=FS2); vb=c.buffer(d.tobytes()); va=c.vertex_array(p,[(vb,'2f 3f 1f','u','b','t')]); rb=c.renderbuffer((size,size),4,dtype='f4'); fb=c.framebuffer([rb]); fb.use(); fb.clear(0,0,0,0); c.disable(moderngl.DEPTH_TEST); c.disable(moderngl.CULL_FACE)
    for dx in range(-1,2):      # a pixel over the edges
        pass
    va.render(); a=np.frombuffer(fb.read(components=4,dtype='f4'),'f4').reshape(size,size,4); tri=np.where(a[...,2]>0,ids[np.clip(a[...,2].astype(int)-1,0,n-1)],-1).astype(np.int32); b=np.stack([a[...,0],a[...,1],1-a[...,0]-a[...,1]],-1).astype('f4'); np.savez(f,tri=tri,b=b); return tri,b
if __name__=='__main__':
    tri,b=sheet(2048); print((tri>=0).mean()); g=G(); print(len(g.V),len(g.T),g.n0)
