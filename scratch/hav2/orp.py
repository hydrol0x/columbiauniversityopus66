# orp.py VIEW NAME,ax,val,h0,h1,z0,z1,mm ... : film | ours square on a plane (video_match, morningside)
import sys,os; a=sys.argv; sys.argv=['x']; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/hav2'); import ort,cv2,numpy as np
F=ort.F; q=a[1]; f,s=F.view(q); F.size(3840,2160); e=F.v.Engine('/tmp/orp%d'%os.getpid(),tex=512 if os.environ.get('T') else 2048,frames=int(os.environ.get('FR',14))); o=e.shot('s',F.cam(f,s),F.preset(f,s)).rgb; e.close()
for t in a[2:]:
    n,ax,*r=t.split(','); r=list(map(float,r)); l=[ort.ort(q,ax,*r[:-1],mm=r[-1],grid=0,shot=k) for k in (None,o)]; cv2.imwrite('/tmp/claude-0/s/948675706019/scratchpad/hav2/c/'+n+'.jpg',np.hstack([l[0],np.zeros((l[0].shape[0],8,3),np.uint8),l[1]]),[1,92])
