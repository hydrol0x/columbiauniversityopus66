# look.py OUT.jpg W H PRESET x,y,z,tx,ty,tz,fov ...   own cameras, several in one run, stacked in a grid of two columns
# uses video_match and the renderer of build/morningside
import sys,os,math,numpy as np,cv2
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); a=sys.argv[1:]; sys.argv=sys.argv[:1]
import film as F; v=F.v
W,H=int(a[1]),int(a[2]); F.size(W,H); v.R=os.getcwd(); e=v.Engine('/tmp/look%d'%os.getpid(),tex=1024,frames=10); r=[]
for i,q in enumerate(a[4:]):
    if ':' in q: f,s=F.view(q); c=F.cam(f,s)
    else:
        x,y,z,X,Y,Z,fov=map(float,q.split(',')); d=np.array([X-x,Y-y,Z-z]); c=[x,y,z,math.degrees(math.atan2(d[1],d[0])),math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),fov,0]
    r.append(e.shot('s%d'%i,c,a[3]).rgb)
e.close()
if len(r)%2 and len(r)>1: r.append(np.zeros_like(r[0]))
o=np.vstack([np.hstack(r[i:i+2]) for i in range(0,len(r),2)]); cv2.imwrite(a[0],o,[1,92]); print(o.shape)
