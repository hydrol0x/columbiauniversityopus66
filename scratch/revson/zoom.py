# zoom.py OUT SEC x0 y0 x1 y1 scale : crop of the undistorted frame (640x360 px coords) with a labelled grid
import sys; sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a00b9457db546b606/tools')
from video_match import *
S='/tmp/claude-0/s/948675706019/scratchpad/'
def zoom(s,x0,y0,x1,y1,sc,grid=10):
    im=undistort(cv2.imread(S+'all/f_%04d.jpg'%(int(s)//2+1)),FOV,K1)[y0:y1,x0:x1]; im=cv2.resize(im,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC)
    if grid:
        for g in range((x0+grid-1)//grid*grid,x1,grid): cv2.line(im,(int((g-x0)*sc),0),(int((g-x0)*sc),6),(0,255,255),1); cv2.putText(im,str(g),(int((g-x0)*sc)+1,16),0,.35,(0,255,255),1)
        for g in range((y0+grid-1)//grid*grid,y1,grid): cv2.line(im,(0,int((g-y0)*sc)),(6,int((g-y0)*sc)),(0,255,255),1); cv2.putText(im,str(g),(8,int((g-y0)*sc)+4),0,.35,(0,255,255),1)
    return im
if __name__=='__main__':
    a=sys.argv; cv2.imwrite(a[1],zoom(a[2],*map(int,a[3:7]),float(a[7]),int(a[8]) if len(a)>8 else 20))
