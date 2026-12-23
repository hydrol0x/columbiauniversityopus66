"""video_match user. views.py OUT T FRAMES view,u,v,w,h ... : [film | ours] crops of the 4K pictures, one jpg per view, OUT_k.jpg; NOFILM=1 only ours; env as film.py"""
import sys,os,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v
out,fr=sys.argv[1],int(sys.argv[2]); e=None; last=None
Q=sys.argv[3:]
for k,q in enumerate(Q):
    a=q.split(','); f,s=F.view(a[0]); U,V,w,h=map(int,a[1:5]); F.size(3840,2160); t=f=='tour'
    if e is None or last!=t:
        if e: e.close()
        F.filmcam(f); last=t; e=v.Engine(os.environ.get('TMPDIR','/tmp')+'/v%d'%os.getpid(),tex=2048,frames=fr)
    x,y=min(max(0,U-w//2),3840-w),min(max(0,V-h//2),2160-h); r=e.shot('s',F.cam(f,s),F.preset(f,s)); os.remove(f'{e.out}/s.msr'); o=r.rgb[y:y+h,x:x+w]; u=F.film(f,s)[y:y+h,x:x+w]; z=max(1,round(900/w)) if w<900 else 1; o,u=[cv2.resize(i,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC) for i in (o,u)]
    cv2.imwrite(f'{out}_{k}.jpg',o if os.environ.get('NOFILM') else np.vstack([u,o]) if w>h*1.2 else np.hstack([u,o]),[1,92])
e.close()
