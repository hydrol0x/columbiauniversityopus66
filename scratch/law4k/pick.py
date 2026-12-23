# pick.py film:sec u,v ... : world position and normal of what OUR picture shows at those 1920x1080 pixels; crop saved with CROP=x0,y0,x1,y1,out  (uses video_match)
import sys,os
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/law4k'); import film as F; v=F.v; import numpy as np,cv2
f,s=F.view(sys.argv[1]); r=F.shot(f,s,1920,1080); c=F.cam(f,s); F.size(1920,1080)
for q in sys.argv[2:]:
    U,V=map(float,q.split(',')); P=v.unproject(np.array([[U,V]]),np.array([r.z[int(V),int(U)]]),c)[0]; n=r.id[int(V),int(U),1:].astype(float)/127.5-1; print(q,P.round(2),n.round(2),r.id[int(V),int(U),0],r.rgb[int(V),int(U)][::-1])
