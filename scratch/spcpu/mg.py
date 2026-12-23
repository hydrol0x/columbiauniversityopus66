import re
p='src/render.cpp'; s=open(p).read()
parts=re.split(r'<<<<<<< [^\n]*\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n',s,flags=re.S)
assert len(parts)==10
o1,t1,o2,t2,o3,t3=parts[1],parts[2],parts[4],parts[5],parts[7],parts[8]
def still(x):
    x=re.sub(r'glBufferData\(((?:GL_ARRAY_BUFFER|GL_ELEMENT_ARRAY_BUFFER), .*?), GL_STATIC_DRAW\)',r'stillBuffer(\1)',x)
    return x
t2=still(t2)
# models: from ours
ours=[l for l in o2.split('\n')]
need=[l for l in ours if 'std::vector<uint8_t> need' in l][0]; vp=[l for l in ours if 'glGenVertexArrays(1, &vaoP)' in l][0]
tl=t2.split('\n'); tl=[need if 'std::vector<uint32_t> pi; pg.assign' in l else vp if 'glGenVertexArrays(1, &vaoP)' in l else l for l in tl]
t2='\n'.join(tl)
s=parts[0]+o1+t1+parts[3]+t2+parts[6]+t3+parts[9]
i=s.find('    { size_t u = 0, uv = 0'); j=s.index('\n',i); s=s[:i]+s[j+1:]
s=s.replace('''    fprintf(stderr, "%zu prototypes, %zu instances, %zu lights\\n", w.protos''','''    fprintf(stderr, "static %zu tris, %zu verts, %zu chunks; %zu prototypes, %zu instances, %zu lights\\n", nt, m.v.size(), chunks.size(), w.protos''')
open(p,'w').write(s)
