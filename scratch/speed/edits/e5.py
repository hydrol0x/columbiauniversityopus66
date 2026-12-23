exec(open('/tmp/claude-0/s/948675706019/scratchpad/speed/edits/e1.py').read().split("edit('src")[0])
s=open('src/render.cpp').read(); a=s.index('    // every cell is halved until its pieces are small'); b=s.index('    });\n',a)+8
s=s[:a]+'''    // Every cell is cut into short runs, so that little is drawn that no pixel shows. The triangles keep their order: far away, surfaces a few centimetres apart have the same depth, and what is drawn later wins.
    for (size_t t = 0; t < nt; t++) if (!t || key[t].first != key[t - 1].first) cell.push_back(t);
    cell.push_back(nt); std::vector<uint8_t> cut(nt, 0);
    parallelFor(int(cell.size()) - 1, [&](int q) {
        const float room = key[cell[q]].first >> 40 ? 10.f : 60.f; vec3 lo, hi; size_t from = 0; float first = 0; auto longest = [](vec3 a, vec3 b) { vec3 e = b - a; return std::max(e.x, std::max(e.y, e.z)); };
        for (size_t t = cell[q]; t < cell[q + 1]; t++) { vec3 a = m.v[m.i[size_t(key[t].second) * 3]].p, b = m.v[m.i[size_t(key[t].second) * 3 + 1]].p, c = m.v[m.i[size_t(key[t].second) * 3 + 2]].p, l = vmin(a, vmin(b, c)), h = vmax(a, vmax(b, c)); const size_t n = t - from;
            if (t == cell[q] || n >= 2048 || (n >= 64 && longest(vmin(lo, l), vmax(hi, h)) > std::max(room, first * 1.3f))) { cut[t] = 1; from = t; lo = l; hi = h; first = longest(l, h); } else { lo = vmin(lo, l); hi = vmax(hi, h); if (n < 64) first = longest(lo, hi); } }
    });
'''+s[b:]
open('src/render.cpp','w').write(s)
s=open('src/render.cpp').read(); a=s.index('std::vector<std::pair<float, const Chunk*>> vis;'); b=s.index('if (gMeter.on) gMeter.cull += nowSeconds() - tc;',a)
s=s[:a]+'''std::vector<std::pair<float, int>> vis; if (occOn) occ.look(cam.p); for (size_t q = 0; q < cells.size(); q++) { auto& c = cells[q]; if (seen(pl, c.lo, c.hi) && !(occOn && occ.hidden(c.lo, c.hi))) vis.push_back({boxDist(cam.p, c.lo, c.hi), int(q)}); } std::sort(vis.begin(), vis.end());      // the horizon is asked for whole cells: a small piece can lie behind a building and still be seen through its panes
    '''+s[b:]
open('src/render.cpp','w').write(s)
edit('src/render.cpp',[
("for (auto& v : vis) { const int k = v.first < 45 ? 0 : v.first < 90 ? 1 : 2; if (k != now) { drawRuns(); now = k; Prog& p = pStat[idPass][k]; glUseProgram(p.id); surface(p, cam); } addRun(*v.second); stats[0] += int(v.second->count / 3); } drawRuns(); tick(\"static\");",
 "for (auto& v : vis) for (int q = cells[v.second].first; q < cells[v.second].last; q++) { auto& c = chunks[q]; if (!seen(pl, c.lo, c.hi)) continue; const float d = boxDist(cam.p, c.lo, c.hi); const int k = d < 45 ? 0 : d < 90 ? 1 : 2; if (k != now) { drawRuns(); now = k; Prog& p = pStat[idPass][k]; glUseProgram(p.id); surface(p, cam); } addRun(c); stats[0] += int(c.count / 3); } drawRuns(); tick(\"static\");"),
("cells.assign(cell.size() - 1, {{1e9f, 1e9f, 1e9f}, {-1e9f, -1e9f, -1e9f}, 0}); for (auto& c : chunks) { cells[c.cell].lo = vmin(cells[c.cell].lo, c.lo); cells[c.cell].hi = vmax(cells[c.cell].hi, c.hi); }",
 "cells.assign(cell.size() - 1, {{1e9f, 1e9f, 1e9f}, {-1e9f, -1e9f, -1e9f}, int(chunks.size()), 0}); for (size_t q = 0; q < chunks.size(); q++) { auto& c = chunks[q]; auto& o = cells[c.cell]; o.lo = vmin(o.lo, c.lo); o.hi = vmax(o.hi, c.hi); o.first = std::min(o.first, int(q)); o.last = int(q) + 1; }"),
])
edit('src/render.h',[("struct Cell { vec3 lo, hi; int hidden; };","struct Cell { vec3 lo, hi; int first, last; /* its pieces */ };")])
