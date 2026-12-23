def ed(p,reps):
    s=open(p).read()
    for a,b in reps:
        assert s.count(a)==1,(p,s.count(a),a[:110]); s=s.replace(a,b)
    open(p,'w').write(s)
ed('src/trees.cpp',[("std::vector<std::vector<int>> grid; if (bed < 0) {","const bool edge = bed < 0 || pr.size() == 3; std::vector<std::vector<int>> grid; if (edge) {"),
 ("else if (w.groundZ(p.x, p.y) > p.z + .008f) continue;      // paving lies over the grass here\n","else if (edge && !inBed(p, .16f)) continue;      // tufts of grass keep off the paving\n"),
 ("// ivy keeps behind the kerbs and does not hang over the edge of its bed:","// ivy keeps behind the kerbs, and neither it nor the grass hangs over the edge of its bed:")])
