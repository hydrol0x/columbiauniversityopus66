import sys
p='src/props.cpp'; s=open(p).read(); A='void buildProps(World& w) { campusProps(w); streets(w); roofs(w); runOwn(w, 1); }'
B='''void buildProps(World& w) { campusProps(w); streets(w); roofs(w); runOwn(w, 1);
/*TEMPDUMP*/ if (const char* f = getenv("DUMPPOSTS")) { FILE* o = fopen(f, "w"); for (size_t i = 0; i < w.inst.size(); i++) for (auto& n : w.inst[i]) { const std::string& s = w.protos[i].name; bool k = false; for (const char* q : {"lamp", "post", "phone", "pole", "stand", "sign", "bollard", "hydrant", "signal", "meter", "rack", "flag", "bus_", "kiosk", "blade", "spot", "light", "mailbox", "bench", "trash", "sig_"}) k |= s.find(q) != std::string::npos; if (k) fprintf(o, "%s %.3f %.3f %.3f %.4f %.3f %d\\n", s.c_str(), n.p.x, n.p.y, n.p.z, n.yaw, n.scale, int(w.protos[i].lod[0].i.size() / 3)); } for (auto& l : w.lights) fprintf(o, "LIGHT %.2f %.2f %.2f %.0f %.0f\\n", l.p.x, l.p.y, l.p.z, l.lumens, l.radius); fclose(o); exit(0); }
}'''
if sys.argv[1]=='on' and A in s: s=s.replace(A,B)
elif sys.argv[1]=='off' and B in s: s=s.replace(B,A)
else: print('nothing')
open(p,'w').write(s)
