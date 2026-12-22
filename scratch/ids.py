#!/usr/bin/env python3
# after a merge: moves every material name known to either side of the old one-line list into src/shader_ids.inc and settles that conflict in src/render.cpp
import re,os
p='src/render.cpp'; s=open(p).read(); inc='src/shader_ids.inc'; have=dict(re.findall(r'ID\((\w+), (\w+)\)',open(inc).read())) if os.path.exists(inc) else {}
def names(l): a=re.search(r'const int (.*?);\\n"',l).group(1); g=[x.split('=')[0] for x in a.split(',')]; m=[x.strip() for x in l[l.index(';\\n",')+5:l.rindex(');')].split(',')]; assert len(g)==len(m),(len(g),len(m)); return dict(zip(g,m))
for l in re.findall(r'^    char ids\[\d+\]; snprintf\(.*$',s,re.M): have={**have,**{k:v for k,v in names(l).items() if k not in have}}
new='    std::string ids = "const int "; for (auto& i : kIds) ids += std::string(&i == kIds ? "" : ",") + i.n + "=" + std::to_string(i.m); ids += ";\\n";\n'
def f(m):
    a,b=m.group(1),m.group(2)
    if 'ids' not in a+b or a.count('\n')>1 or b.count('\n')>1: return m.group(0)
    return new
s=re.sub(r'<<<<<<< [^\n]*\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n',f,s,flags=re.S); s=re.sub(r'^    char ids\[\d+\]; snprintf\(.*\n',lambda m:new,s,flags=re.M)
if 'kIds[]' not in s:
    k=s.index('Renderer::Prog Renderer::build('); s=s[:k]+'static const struct { const char* n; int m; } kIds[] = {          // material numbers the shaders ask for by name\n#define ID(name, mat) {#name, mat},\n#include "shader_ids.inc"\n#undef ID\n};\n'+s[k:]
open(p,'w').write(s); open(inc,'w').write(''.join(f'ID({k}, {v})\n' for k,v in have.items())); print(len(have),'names;','CONFLICTS LEFT' if '<<<<<<<' in s else 'ok')
