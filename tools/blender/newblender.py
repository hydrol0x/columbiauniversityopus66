"""Blender 4.1 and later have no auto smooth of meshes any more, which the libraries here set: import this first and they work with the package `bpy` of PyPI too (tried with 5.3.1 and numpy 2)."""
import bpy, numpy as np
if not hasattr(bpy.types.Mesh, "use_auto_smooth"):
    bpy.types.Mesh.use_auto_smooth = bpy.props.BoolProperty(); bpy.types.Mesh.auto_smooth_angle = bpy.props.FloatProperty(update=lambda me, c: me.set_sharp_from_angle(angle=me["auto_smooth_angle"] if "auto_smooth_angle" in me else .52))
    if not hasattr(bpy.types.Mesh, "calc_normals_split"): bpy.types.Mesh.calc_normals_split = lambda me: None
