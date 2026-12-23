import sys,os,re,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F, video_match as v
W,H=1200,675; F.size(W,H); v.FOV,v.K1,v.K2=55.5,0,0; c=[float(q) for q in sys.argv[1].split(',')]+[0]
e=v.Engine('/tmp/pf%d'%os.getpid(),tex=512,frames=1); r=e.shot('s',c,'overcast'); e.close()
en=re.search(r'enum[^{]*\{([^}]*M_COUNT)',open('src/world.h').read(),re.S); en=re.sub(r'//[^\n]*','',en.group(1)); en=[x.strip() for x in en.split(',') if x.strip()]
for q in sys.argv[2:]:
    U,V=map(float,q.split(',')); i=r.id[int(V),int(U)]; P=v.unproject(np.array([[U,V]]),np.array([r.z[int(V),int(U)]]),c)[0]; print(q,en[i[0]] if i[0]<len(en) else i[0],P.round(2),(i[1:].astype(float)/127.5-1).round(1))
