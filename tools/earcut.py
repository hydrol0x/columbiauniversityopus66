"""Polygon triangulation with holes: thin wrapper over mapbox_earcut."""
import numpy as np, mapbox_earcut as me
def triangulate(p):
    rings = [np.array(r.coords)[:-1, :2] for r in [p.exterior, *p.interiors]]
    V = np.concatenate(rings); T = me.triangulate_float64(V, np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1, 3)
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    s = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    T[s < 0] = T[s < 0][:, ::-1]                      # counter-clockwise, facing up
    return V, T[np.abs(s) > 1e-7]
