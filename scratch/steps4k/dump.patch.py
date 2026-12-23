import sys
p='src/main.cpp'; s=open(p).read(); mark='/*DUMPTMP*/'
if sys.argv[1]=='on' and mark not in s:
    k='    if (!walkFile.empty()) { buildAll(a.w, city);'
    d=k+''' /*DUMPTMP*/ if (walkFile.rfind("dump:", 0) == 0) { World& w = a.w; FILE* o = fopen(walkFile.c_str() + 5, "wb"); auto in = [](vec3 p) { return p.x > -128 && p.x < 126 && p.y > -127 && p.y < -36; };
        for (size_t k = 0; k < w.protos.size(); k++) for (auto& q : w.inst[k]) if (in(q.p)) fprintf(o, "I %s %.3f %.3f %.3f %.3f\\n", w.protos[k].name.c_str(), q.p.x, q.p.y, q.p.z, w.groundZ(q.p.x, q.p.y));
        for (auto& v : w.st.v) if (in(v.p)) { float g = w.groundZ(v.p.x, v.p.y); if (v.p.z < g + 1.7f) fprintf(o, "V %d %.3f %.3f %.3f %.3f\\n", int(v.mat), v.p.x, v.p.y, v.p.z, g); }
        for (auto& l : w.lights) if (in(l.p)) fprintf(o, "L light %.3f %.3f %.3f %.3f\\n", l.p.x, l.p.y, l.p.z, w.groundZ(l.p.x, l.p.y)); fclose(o); return 0; } /*DUMPTMP*/'''
    assert k in s; s=s.replace(k,d)
elif sys.argv[1]=='off':
    a=s.find(mark); b=s.rfind(mark)+len(mark)
    if a>0: s=s[:a-1]+s[b:]
open(p,'w').write(s)
