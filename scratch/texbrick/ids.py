# (video_match) material ids for every solved tour camera at 160 x 90
import sys,numpy as np; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v
P=F.poses('tour'); ks=[k for k in P if int(k)<2012]; F.lens('tour'); F.size(640,360); e=v.Engine('/tmp/idbrick',tex=256,frames=1); D=np.zeros((len(ks),90,160,4),np.uint8)
for i,s in enumerate(ks): r=e.shot('s',P[s]); D[i]=r.id[2::4,2::4]; print(s,end=' ',flush=True) if i%100==0 else 0
import os; os.makedirs(os.path.dirname(sys.argv[1]),exist_ok=True); e.close(); np.savez_compressed(sys.argv[1],s=np.array([int(k) for k in ks]),id=D); print('ok',D.shape)
