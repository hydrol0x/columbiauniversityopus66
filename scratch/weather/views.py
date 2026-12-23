"""video_match user. views.py OUT FRAMES view,u,v,w,h ... : [film | ours] crops of the 4K pictures, one jpg per view, OUT_k.jpg; with OUT starting with ba_ : film | before (NOWEATHER) | after"""
import sys,os,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v
out,fr=sys.argv[1],int(sys.argv[2]); BA=os.path.basename(out).startswith('ba_'); Q=[q.split(',') for q in sys.argv[3:]]; R={}; D=S+'weather/dry3/'; os.makedirs(D,exist_ok=True); C=lambda a:D+'_'.join(a).replace(':','-')+'.jpg'
for dry in ((1,0) if BA else (0,)):
    if dry: os.environ['NOWEATHER']='1'
    else: os.environ.pop('NOWEATHER',None)
    for t in (True,False):
        q2=[(k,q) for k,q in enumerate(Q) if q[0].startswith('tour')==t and not (dry and os.path.exists(C(q)))]
        if not q2: continue
        F.size(3840,2160); F.filmcam('tour' if t else 'x'); e=v.Engine(os.environ.get('TMPDIR','/tmp')+'/v%d'%os.getpid(),tex=2048,frames=fr)
        for k,a in q2:
            f,s=F.view(a[0]); U,V,w,h=map(int,a[1:5]); F.size(3840,2160); x,y=min(max(0,U-w//2),3840-w),min(max(0,V-h//2),2160-h); r=e.shot('s',F.cam(f,s),F.preset(f,s)); os.remove(f'{e.out}/s.msr'); R[k,dry]=r.rgb[y:y+h,x:x+w].copy(); R[k,2]=F.film(f,s)[y:y+h,x:x+w].copy()
            if dry: cv2.imwrite(C(a),R[k,1],[1,96])
            if dry==0:
                if BA and (k,1) not in R: R[k,1]=cv2.imread(C(a))
                l=[R[k,2]]+([R[k,1]] if BA else [])+[R[k,0]]; z=2 if w<700 else 1; l=[cv2.resize(i,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC) for i in l]; g=np.zeros((8,l[0].shape[1],3),'u1') if w>h*1.2 else np.zeros((l[0].shape[0],8,3),'u1'); m=[]
                for i in l: m+=[i,g]
                cv2.imwrite(f'{out}_{k}.jpg',(np.vstack if w>h*1.2 else np.hstack)(m[:-1]),[1,92])
        e.close()
