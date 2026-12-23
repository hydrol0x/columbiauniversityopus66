exec(open('/tmp/claude-0/s/948675706019/scratchpad/trunks/ed.py').read())
import re
p='src/tree_shapes.h'; s=open(p).read(); i=s.index('{"noP"'); i=s.index('\n     "',i)+7; j=s.index('"},',i); out=[]
for q in s[i:j].split(';'):
    v=[float(x) for x in q.split()]
    if len(v)<8: continue
    P=[v[k:k+3] for k in range(2,len(v),3)]
    if len(P)>4 and P[-1][2]>4.4: P=P[:-1]
    if out: P=[[x*.92,y*.92,z if z<.5 else .5+(z-.5)*.90] for x,y,z in P]
    out.append('%g %g '%(v[0],v[1])+' '.join('%.2f %.2f %.2f'%tuple(q) for q in P))
s=s[:i]+'; '.join(out)+';'+s[j:]; s=s.replace('"acer", 0.34f, 5.7f, 3.5f, 0.8f','"acer", 0.34f, 5.2f, 3.4f, 0.8f'); open(p,'w').write(s)
ed('src/treegrow.h',[('(.46f * left + .22f)','(.55f * left + .26f)'),('.27f, .135f, .085f,','.27f, .135f, .100f,'),('{198, 172, 164}, {146, 120, 116}','{208, 194, 188}, {152, 130, 126}'),('{184, 162, 156}, {152, 122, 120}','{196, 176, 170}, {128, 98, 100}')])
ed('src/trees.cpp',[('float inner = clampf(.55f + .45f *','float inner = clampf(.68f + .32f *'),('.35f * clampf(1 - p.z / h.base, 0, 1), .55f, 1)','.25f * clampf(1 - p.z / h.base, 0, 1), .68f, 1)'),
('kin("acer") ? .70f : .85f : .95f','kin("acer") ? .92f : .85f : .95f'),('(deep && kin("acer") ? .62f : 1.f)','(deep && kin("acer") ? .70f : 1.f)'),
('deep ? Tint{b, uint8_t(b * .74f), uint8_t(b * .97f)}','deep ? Tint{b, uint8_t(b * (kin("acer") ? .64f : .74f)), uint8_t(b * (kin("acer") ? .84f : .97f))}')])
ed('src/area_conifers.cpp',[('C3{.56f, .54f, .46f}','C3{.48f, .52f, .42f}')])
