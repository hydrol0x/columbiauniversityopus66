"""rs.py NAME W H spec... : render on the machine, compose here. spec: second, or name=x,y,z,yaw,pitch,fov[,roll][@image.jpg]"""
import sys,json,subprocess,cv2,numpy as np,os
S='/tmp/claude-0/s/948675706019/scratchpad/'; W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0'; sys.path[:0]=[W+'/tools']
import video_match as v
P=json.load(open(W+'/poses_mine.json')); T_=json.load(open(S+'refvid/tour.poses.json')); T_.update(P); P=T_; nm,w,h=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); L=[]; ref={}
for q in sys.argv[4:]:
    q,_,r=q.partition('@'); n,_,c=q.partition('=')
    if c: c=[float(a) for a in c.split(',')]; c+=[0.]*(7-len(c)); pre='overcast'
    else: c=P[n]; pre=v.light(int(n)); r='film'
    L.append('%s %s '%(nm+'_'+n,pre)+' '.join('%.4f'%a for a in c)); ref[n]=(r,c)
open(S+'st/%s.txt'%nm,'w').write('\n'.join(L)+'\n'); os.makedirs(S+'st/r',exist_ok=True)
r=subprocess.run([S+'slot','xvfb-run','-a','-s','-screen 0 1280x800x24','./build/morningside','--tex','2048','--shots',S+'st/%s.txt'%nm,S+'st/r','--size',str(w),str(h),'--frames','16'],cwd=W,capture_output=True,text=True); print((r.stdout+r.stderr)[-300:])

def film4(n,fov,w,h):
    im=cv2.imread(S+'refvid/tour/f_%04d.jpg'%(int(n)//2+1)); k=im.shape[1]/640.; f=v.focal(fov); y,x=np.mgrid[0:h*2,0:w*2].astype(np.float32); sc=320./w; p=np.stack([(x*sc-320+.5*sc)/f,(y*sc-180+.5*sc)/f],-1); q=v.distort(p,v.K1)*f; o=cv2.remap(im,((q[...,0]+320)*k-.5).astype(np.float32),((q[...,1]+180)*k-.5).astype(np.float32),cv2.INTER_LINEAR); return cv2.resize(o,(w,h),interpolation=cv2.INTER_AREA)
cap=None; hh=360*w//640
for n,(r,c) in ref.items():
    f=S+'st/r/%s_%s'%(nm,n); f=[f+e for e in ('.png','.jpg','.ppm','.bmp','.tga') if os.path.exists(f+e)]
    if not f: print('missing',n); continue
    im=cv2.imread(f[0]); 
    if r=='film':
        u=film4(n,c[5],w,h)
    elif r: u=cv2.resize(cv2.imread(r),(w,h),interpolation=cv2.INTER_AREA)
    else: u=None
    cv2.imwrite(S+'st/%s_%s.jpg'%(nm,n),np.hstack([u,im]) if u is not None else im)
