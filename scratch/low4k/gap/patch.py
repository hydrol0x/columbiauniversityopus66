p='src/main.cpp'; s=open(p).read(); a='longStones(w.st);'; assert s.count(a)==1
s=s.replace(a,a+''' if (const char* dp = getenv("LOWDUMP")) { FILE* o = fopen(dp, "wb"); auto put = [&](vec3 A, vec3 B, vec3 C, int t) { vec3 c = (A + B + C) * (1 / 3.f); if (std::fabs(c.x) > 46 || c.y < -50 || c.y > 50 || c.z < 40) return; float f[9] = {A.x, A.y, A.z, B.x, B.y, B.z, C.x, C.y, C.z}; fwrite(f, 4, 9, o); fwrite(&t, 4, 1, o); };
        for (size_t i = 0; i + 2 < w.st.i.size(); i += 3) { auto& a0 = w.st.v[w.st.i[i]]; put(a0.p, w.st.v[w.st.i[i + 1]].p, w.st.v[w.st.i[i + 2]].p, a0.mat); }
        std::string nm; for (size_t k = 0; k < w.protos.size(); k++) { nm += w.protos[k].name + "\\n"; if (w.protos[k].tree || w.protos[k].foliage) continue; auto& M = w.protos[k].lod[0]; for (auto& q : w.inst[k]) if (std::fabs(q.p.x) < 46 && q.p.y > -50 && q.p.y < 50) for (size_t i = 0; i + 2 < M.i.size(); i += 3) put(instXf(q, M.v[M.i[i]]), instXf(q, M.v[M.i[i + 1]]), instXf(q, M.v[M.i[i + 2]]), M.v[M.i[i]].mat | int(k + 1) << 8); }
        fclose(o); o = fopen((std::string(dp) + ".names").c_str(), "w"); fputs(nm.c_str(), o); fclose(o); exit(0); }  /*TMPDUMP*/''')
open(p,'w').write(s)
