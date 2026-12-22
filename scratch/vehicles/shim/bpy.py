# stand-in for Blender's module: keeps meshes as arrays, enough for street_lib / street_body / street_cars
import types, os
class Mat:
    def __init__(s, n): s.name=n; s.use_nodes=False; s.node_tree=None; s.diffuse_color=None; s.metallic=0; s.roughness=0
class Col(dict):
    def __init__(s, mk): super().__init__(); s.mk=mk
    def new(s, n, *a): o=s.mk(n,*a); s[n]=o; return o
    def get(s, n, d=None): return dict.get(s,n,d)
    def remove(s, o): pass
class Polys(list):
    def foreach_set(s, k, v): setattr(s, k, list(v))
class Mesh:
    def __init__(s, n): s.name=n; s.materials=[]; s.polygons=Polys(); s.ln=None
    def from_pydata(s, v, e, f): s.v=v; s.f=f
    def normals_split_custom_set(s, n): s.ln=n
class Obj:
    def __init__(s, n, d): s.name=n; s.data=d; s.type="MESH"
data=types.SimpleNamespace(meshes=Col(Mesh), materials=Col(Mat), objects=Col(Obj))
class _L:
    def link(s,o): pass
context=types.SimpleNamespace(scene=types.SimpleNamespace(collection=types.SimpleNamespace(objects=_L())), view_layer=types.SimpleNamespace(update=lambda:None))
ops=None
