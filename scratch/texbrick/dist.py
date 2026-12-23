# (video_match) dist.py OUTDIR TAG : one hall wall and one red wall from 2 to 60 m: mean colour, pattern contrast, and what a move of a third of a pixel changes (shimmer)
import sys,os,numpy as np,cv2; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v
o,t=sys.argv[1:3]; os.makedirs(o,exist_ok=True); F.lens('tour'); F.size(1920,1080); e=v.Engine('/tmp/dist%d'%os.getpid(),tex=2048,frames=14)
W={'hall':((58.2,64.6),(0,1),52.5,-90)}
def lin(i): return (i/255.)**2.2
P=F.poses('tour')
for nm,(p,n,z,yaw) in {'chapel':((59.6,62.0),(0,1),50.5,-90)}.items():
    for d in (3,8,15,30,45,60):
        c=[p[0],p[1]+d,z,yaw,0,55.5,0]; a=e.shot('a',c,'overcast'); s=.33*d/v.focal(55.5); c2=list(c); c2[0]+=s; c2[2]+=s*.7; b=e.shot('b',c2,'overcast'); w=slice(500,580),slice(920,1000)
        A,B=lin(a.rgb.astype(float)),lin(b.rgb.astype(float)); ids=a.id[w][...,0]; k=np.bincount(ids.ravel()).argmax(); m=ids==k; X=A[w][m]; print(t,nm,d,'m mat',k,'%.2f'%m.mean(),'mean rgb',X.mean(0)[::-1].round(4),'r/g %.2f b/g %.2f'%(X.mean(0)[2]/X.mean(0)[1],X.mean(0)[0]/X.mean(0)[1]),'contrast %.3f'%((A[w]@[.07,.72,.21])[m].std()/(A[w]@[.07,.72,.21])[m].mean()),'shimmer %.4f'%(np.abs((A[w]-B[w])@[.07,.72,.21])[m].mean()/(A[w]@[.07,.72,.21])[m].mean()),flush=True); cv2.imwrite(f'{o}/{t}_{nm}_{d}.jpg',a.rgb[400:680,740:1180])
e.close()
