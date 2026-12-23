# pick.py VIEW U,V ... : what our render shows at these 4K pixels (refined cameras)
import sys,os,json,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F, video_match as v
B=json.load(open(F.S+'sipa4k/ba.json'))['c']; f,s=F.view(sys.argv[1]); k=f+':'+s; c=B.get(k) or F.cam(f,s); F.size(3840,2160)
e=v.Engine('/tmp/pick%d'%os.getpid(),tex=512,frames=1); r=e.shot('s',c,'overcast'); e.close()
names=[l.split('(')[1].split(',')[0] for l in open('src/shader_ids.inc') if l.startswith('ID(')]; ids=[l.split(',')[1].split(')')[0].strip() for l in open('src/shader_ids.inc') if l.startswith('ID(')]
import re; en=re.search(r'enum[^{]*\{([^}]*M_COUNT)',open('src/world.h').read(),re.S); en=re.sub(r'//[^\n]*','',en.group(1)); en=[x.strip() for x in en.split(',') if x.strip()]
for q in sys.argv[2:]:
    U,V=map(float,q.split(',')); i=r.id[int(V),int(U)]; P=v.unproject(np.array([[U,V]]),np.array([r.z[int(V),int(U)]]),c)[0]; print(q,en[i[0]] if i[0]<len(en) else i[0],P.round(2),(i[1:].astype(float)/127.5-1).round(1))
