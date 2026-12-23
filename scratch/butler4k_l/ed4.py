p='tools/blender/b_butler_carved.py'; s=open(p).read()
i=s.index('def orient(o):'); j=s.index('def one(n, f, dist')
s=s[:i]+'''def orient(o):
    """give every surface its outside: neighbours are first made to agree across their common edge, then rays from the faces of each piece vote; where both sides are open the front of the wall (-y) and the top win"""
    import bmesh; from mathutils import Vector; from mathutils.bvhtree import BVHTree
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bvh = BVHTree.FromBMesh(bm); F = bm.faces; ids = {}; E = {}; D = [Vector(d) for d in DIRS]; rs = np.random.RandomState(1)
    key = [ids.setdefault(tuple(round(c, 5) for c in v.co), len(ids)) for v in bm.verts]; loops = [[key[v.index] for v in f.verts] for f in F]
    for i, L in enumerate(loops):
        for a, b in zip(L, L[1:] + L[:1]):
            if a != b: E.setdefault((min(a, b), max(a, b)), []).append((i, a < b))
    nb = [[] for _ in F]
    for q in E.values():
        if len(q) == 2 and q[0][0] != q[1][0]: (i, u), (k, v) = q; same = u != v; nb[i].append((k, same)); nb[k].append((i, same))
    sg = [0] * len(F); flip = []
    for f0 in range(len(F)):
        if sg[f0]: continue
        sg[f0] = 1; isle = [f0]; k = 0
        while k < len(isle):
            for g, same in nb[isle[k]]:
                if not sg[g]: sg[g] = sg[isle[k]] * (1 if same else -1); isle.append(g)
            k += 1
        w = np.array([F[f].calc_area() for f in isle]) + 1e-12; vote = 0.
        for k in rs.choice(len(isle), min(len(isle), 90), p=w / w.sum()):
            f = F[isle[k]]; c = f.calc_center_median(); n = f.normal * sg[isle[k]]
            for d in D:
                g = n.dot(d)
                if abs(g) > .12 and bvh.ray_cast(c + d * 2e-4, d, 50.)[0] is None: vote += (1 if g > 0 else -1) * (1. if d.y < -.05 else .35)
            vote += .6 * (-n.y) + .1 * n.z
        flip += [F[f] for f in isle if sg[f] * (1 if vote >= 0 else -1) < 0]
    if flip: bmesh.ops.reverse_faces(bm, faces=flip); bm.to_mesh(o.data)
    print(o.name, "turned", len(flip), "of", len(F), "faces"); bm.free(); return o
'''+s[j:]
# caps for the open undersides and backs that can be seen from the air
open(p,'w').write(s)
