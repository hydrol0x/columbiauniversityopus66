import sys,json,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F, video_match as v
MP=json.load(open(S+'halls/mypose.json')); f,s=F.view(sys.argv[1]); P={**F.poses(f),**(MP if f=='tour' else {})}; F.size(3840,2160); e=v.Engine('/tmp/what',tex=512,frames=2); r=e.shot('s',P[s],'overcast'); e.close()
for a in sys.argv[2:]:
    u,w=map(float,a.split(',')); z=float(r.z[int(w),int(u)]); print(a,'mat',r.id[int(w),int(u),0],'depth %.2f'%z,v.unproject(np.array([[u,w]]),np.array([z]),P[s])[0].round(2))
