# (video_match) shim.py : brick far away, from solved cameras of the walk: what turning by a third of a pixel changes (shimmer), pattern contrast and hue, by distance
import sys,os,numpy as np,cv2; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v; t=sys.argv[1]
F.lens('tour'); F.size(1920,1080); e=v.Engine('/tmp/shim%d'%os.getpid(),tex=2048,frames=14); ids=[l.split('(')[1].split(')')[0].split(',') for l in open(v.R+'/src/shader_ids.inc') if l.startswith('ID(')]
P=F.poses('tour'); lum=np.array([.07,.72,.21]); D={}
import re
en=re.search(r'enum Mat[^{]*\{(.*?)\}',open(v.R+'/src/world.h').read(),re.S).group(1); en=[x.split('=')[0].strip() for x in re.sub(r'//[^\n]*','',en).replace('\n',' ').split(',')]; B={en.index(k)+1:k[8:] for k in ('M_BRICK_HALL','M_BRICK_CHAPEL','M_BRICK_RED','M_BRICK_BUFF')}
for s in sys.argv[2:]:
    c=P[s]; a=e.shot('a',c,F.preset('tour',s)); c2=list(c); f=v.focal(c[5]); c2[3]+=np.degrees(.37/f); c2[4]+=np.degrees(.29/f); b=e.shot('b',c2,F.preset('tour',s)); X,Y=[((i.rgb.astype(float)/255)**2.2) for i in (a,b)]; LA,LB=X@lum,Y@lum; loc=cv2.GaussianBlur(LA,(0,0),6)
    for m,nm in B.items():
        k=cv2.erode((a.id[...,0]==m).astype(np.uint8),np.ones((9,9)))>0
        for z0,z1 in ((5,12),(12,25),(25,45),(45,70),(70,130)):
            q=k&(a.z>z0)&(a.z<=z1)
            if q.sum()<1500: continue
            D.setdefault((nm,z0,z1),[]).append((q.sum(),*X[q].sum(0)[::-1],np.abs(LA-LB)[q].sum()/ (loc[q].mean()),((LA/loc-1)[q]**2).sum()))
for k in sorted(D): r=np.array(D[k]); n=r[:,0].sum(); c=r[:,1:4].sum(0); print(t,'%-7s %3d-%3d m'%k,'%7d px'%n,'rg %.2f bg %.2f'%(c[0]/c[1],c[2]/c[1]),'shimmer %.4f'%(r[:,4].sum()/n),'contrast %.3f'%np.sqrt(r[:,5].sum()/n))
e.close()
