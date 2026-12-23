"""ov.py OUT SEC F x0,y0,x1,y1 'x,y,z x,y,z;...' colours: overlay 3D polylines on a frame crop"""
import sys,json,numpy as np,cv2
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a3012a63aedbac5f7/tools')
import video_match as V
P=json.load(open('poses_dodge.json'))
def fr(sec): return cv2.imread(f'/tmp/claude-0/s/948675706019/scratchpad/all/f_{int(sec)//2+1:04d}.jpg')
def ov(sec,F,box,lines):
    im=fr(sec); x0,y0,x1,y1=box; c=cv2.resize(im[y0:y1,x0:x1],None,fx=F,fy=F,interpolation=cv2.INTER_CUBIC)
    for col,pts in lines:
        pts=np.array(pts,float); q=[]
        for a,b in zip(pts[:-1],pts[1:]): q+= [a+(b-a)*t for t in np.linspace(0,1,40,endpoint=False)]
        q.append(pts[-1]); px,z=V.project(np.array(q),P[str(sec)],V.K1); k=[(int((u-x0)*F),int((v-y0)*F)) if zz>.3 else None for (u,v),zz in zip(px,z)]
        for a,b in zip(k[:-1],k[1:]):
            if a and b: cv2.line(c,a,b,col,1,cv2.LINE_AA)
    return c
