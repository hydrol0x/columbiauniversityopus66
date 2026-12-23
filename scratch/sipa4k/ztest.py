import sys,os,numpy as np,re
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F, video_match as v
F.size(1920,1080); v.FOV,v.K1,v.K2=90,0,0
e=v.Engine('/tmp/zt%d'%os.getpid(),tex=256,frames=1)
en=re.search(r'enum[^{]*\{([^}]*M_COUNT)',open('src/world.h').read(),re.S); en=re.sub(r'//[^\n]*','',en.group(1)); en=[x.strip() for x in en.split(',') if x.strip()]
for y in (-66,-40,-18):
    c=[134,y,46.8,90,-89.9,110,0]; r=e.shot('s',c,'overcast'); u=np.arange(0,1920,6)+.5; px=np.stack([u,np.full(len(u),540.5)],1); z=r.z[540,u.astype(int)]; P=v.unproject(px,z.astype(float),c); last=None
    out=[]
    for p,i in zip(P,r.id[540,u.astype(int),0]):
        if i!=last: out.append('%s@%.2f,%.2f'%(en[i][2:],p[0],p[2])); last=i
    print(y,' '.join(out))
e.close()
