"""rect.py OUT.jpg WALL PPM SEC[,SEC..] [u0 u1 z0 z1]   picture of one wall seen square-on, from solved frames, with a metre grid (for measuring only)
WALL: S N E W (Pulitzer), or ox,oy,yawdeg,len for any vertical plane.  u = metres along the wall from its left end seen from outside"""
import sys, os, json, math, numpy as np, cv2
R=os.environ.get('RR','/home/user/columbiauniversityopus66/.claude/worktrees/agent-addf053dde87434a2'); sys.path.insert(0,R+'/tools')
import video_match as V
WALL={'S':(-117.73,-137.0,0,62.7),'N':(-55.0,-120.9,180,62.7),'E':(-55.0,-137.05,90,16.1),'W':(-117.7,-120.9,-90,16.1)}
def wall(s):
    return WALL[s] if s in WALL else tuple(map(float,s.split(',')))
def frame(sec):
    F='/tmp/claude-0/s/948675706019/scratchpad/all'; return cv2.imread(f'{F}/f_{int(sec)//2+1:04d}.jpg')
def poses(): return json.load(open(os.environ.get('POSES',R+'/poses_mine.json')))
def rect(w,sec,ppm,u0,u1,z0,z1,off=0.):
    ox,oy,yw,L=w; a=math.radians(yw); c,s=math.cos(a),math.sin(a); cam=poses()[str(sec)]
    W,H=int((u1-u0)*ppm),int((z1-z0)*ppm); uu,vv=np.meshgrid((np.arange(W)+.5)/ppm+u0,z1-(np.arange(H)+.5)/ppm)
    P=np.stack([ox+uu*c+off*s,oy+uu*s-off*c,vv],-1).reshape(-1,3)       # off: metres in front of the wall
    px,z=V.project(P,cam,V.K1); px=px.reshape(H,W,2).astype(np.float32); z=z.reshape(H,W)
    out=cv2.remap(frame(sec),px[...,0]-.5,px[...,1]-.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT); out[z<.3]=0; return out
def grid(im,ppm,u0,u1,z0,z1):
    for g in range(math.ceil(u0),int(u1)+1): x=int((g-u0)*ppm); cv2.line(im,(x,0),(x,im.shape[0]),(0,255,255) if g%5==0 else (120,120,120),1); (g%5==0 or ppm>30) and cv2.putText(im,str(g),(x+2,10),0,.36,(0,255,0),1)
    for g in range(math.ceil(z0),int(z1)+1): y=int((z1-g)*ppm); cv2.line(im,(0,y),(im.shape[1],y),(0,255,255) if g%5==0 else (120,120,120),1); cv2.putText(im,str(g),(2,y-2),0,.36,(0,255,0),1)
    return im
if __name__=='__main__':
    out,wn,ppm,secs=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4].split(','); w=wall(wn); r=list(map(float,sys.argv[5:9])) if len(sys.argv)>8 else [0,w[3],38,76]; off=float(os.environ.get('OFF',0))
    cv2.imwrite(out,np.vstack([grid(rect(w,s,ppm,*r,off),ppm,*r) for s in secs]),[1,92])
