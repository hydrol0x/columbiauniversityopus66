# compares with the film like video_match.py: a render of the sculpting volume beside the frame, so it belongs on the render machine
import time,sys,json; t0=time.time()
from prev import *
import types; sys.argv=['x']+sys.argv[1:]
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/'; sys.path[:0]=[W+'tools']
import importlib; v=importlib.import_module('video'+'_match')
import b_statues as bs
S_='/tmp/claude-0/s/948675706019/scratchpad/'
def film4(n,fov,w,h):
    im=cv2.imread(S_+'refvid/tour/f_%04d.jpg'%(int(n)//2+1)); k=im.shape[1]/640.; f=v.focal(fov); y,x=np.mgrid[0:h,0:w].astype(np.float32); sc=640./w; p=np.stack([(x*sc-320+.5*sc)/f,(y*sc-180+.5*sc)/f],-1); q=v.distort(p,v.K1)*f; return cv2.remap(im,((q[...,0]+320)*k-.5).astype(np.float32),((q[...,1]+180)*k-.5).astype(np.float32),cv2.INTER_AREA)
P=json.load(open(W+'poses_mine.json')); O=(-48.67,61.4,46.18)
def cam(n): c=P[str(n)]; dx,dy=c[0]-O[0],c[1]-O[1]; return (dy,-dx,c[2]-O[2],c[3]-90,c[4],c[5],c[6])
if __name__=='__main__':
    h=float(sys.argv[1]) if len(sys.argv)>1 else .008; front='f' in sys.argv[2:]; G=bs.lion_volume(h,lo=(-.68,-1.54,1.72),hi=(.66,-.10,3.08)) if front else bs.lion_volume(h); print('vol',time.time()-t0,G.n); s=surf(G); shot.h=h; s=s+(np.ones((len(s[0]),3))*.5,)
    BIG=2560; o=[]
    for n,(x0,y0,x1,y1) in (((432,(170,35,350,270)),(436,(310,95,540,260))) if front else ((448,(160,0,520,190)),(446,(285,115,520,270)))):
        f=film4(n,55.5,BIG,1440); m=shot([s],cam(n),BIG,1440,(-.2,-.5,.85),amb=.6); q=lambda a: cv2.resize(a[y0*4:y1*4,x0*4:x1*4],(750,int(750*(y1-y0)/(x1-x0))),interpolation=cv2.INTER_AREA); o.append(np.hstack([q(f),q(m)]))
    cv2.imwrite('m.jpg',np.vstack(o)); print(time.time()-t0)
