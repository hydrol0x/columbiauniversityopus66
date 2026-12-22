"""Raised bronze letters by the southwest corner of Furnald Hall:  blender -b --python tools/blender/b_furnald.py -- assets/models
Size and place read from a street photograph of April 2024 solved on the hall's window grid: .69 m wide, capitals .11 m."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mexport as mx, glyphs
v, t, e = glyphs.text_mesh("FURNALD", os.path.join(mx.ROOT, "tools/fonts/Cinzel-SemiBold.ttf"), 1.18, 2); lo, hi = v.min(0), v.max(0); q = (v - (lo + hi) / 2) * [.69, .112] / (hi - lo)
mx.reset(); o = glyphs.slab("txt_furnald", [(q.tolist(), t, e)], .036); o.data.materials.append(mx.mat("BRONZE", (96, 88, 74)))
mx.export("txt_furnald", [o], lods=(1,), dist=(70,), collide=False, shadow=False, ao=.05, ground=False)
