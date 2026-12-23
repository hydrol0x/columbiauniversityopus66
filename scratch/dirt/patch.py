p='src/bench.cpp'; s=open(p).read()
a='    if (const char* e = getenv("QUICK")) {'; assert s.count(a)==1
b='''    if (getenv("SILTAB")) { const float z = r.slR.z; for (int p = 0; p < NP; p++) { light(kPlaces[p].light); std::vector<float> on, off, df; for (int q = 0; q < 14; q++) for (int h = 0; h < 2; h++) { const bool w = (q + h) & 1; r.slR.z = w ? z : 0; Meter::Run t; gMeter.time = true; play(p, &t, 4, 16, 20); gMeter.time = false; float v = 0; for (auto& g : t.pass) if (g.name == "static") v = pick(g.gpu, .3f); (w ? on : off).push_back(v); }
        for (size_t q = 0; q < on.size(); q++) df.push_back(on[q] - off[q]); auto md = [](std::vector<float> v) { std::sort(v.begin(), v.end()); return v[v.size() / 2]; }; auto mn = [](std::vector<float>& v) { return *std::min_element(v.begin(), v.end()); }; say("SILT %-13s with %.3f without %.3f ms | smallest %.3f %.3f | median of the differences %+.3f\\n", kPlaces[p].n, md(on), md(off), mn(on), mn(off), md(df)); } r.slR.z = z; return 0; }
'''
s=s.replace(a,b+a); open(p,'w').write('#include <algorithm>\n#include <map>\n#include <memory>\n#include <string>\n#include <vector>\n#include <functional>\n#define private public\n'+s)
