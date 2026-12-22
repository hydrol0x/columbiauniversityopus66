"""solve.py FILM:SEC x y z yaw pitch : camera of a film frame, focal length free"""
import sys,os,json,numpy as np,cv2,math
S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); sys.path.insert(0,os.getcwd()+'/tools')
import video_match as v, filmcam as fc
v.R=os.getcwd()
args=sys.argv[1:]; eng=v.Engine('/tmp/cs%d'%os.getpid(),tex=512,frames=2); out={}
while args:
    q=args.pop(0); f,s=q.split(':'); st=[float(a) for a in args[:5]]; args=args[5:]
    img0=cv2.resize(cv2.imread(f'{S}refvid/{f}/f_{int(s)//2+1:04d}.jpg',cv2.IMREAD_REDUCED_COLOR_4),(640,360),interpolation=cv2.INTER_AREA); v.W,v.H=640,360
    best=None; cam=np.array([*st[:5],float(os.environ.get("FOV0","36")),0.])
    for rd in range(4):
        w=eng.shot('n',cam,'overcast'); a=w.rgb; b=img0
        p,u,_=v.match(a,b)
        xi,yi=np.clip(p.astype(int),0,[639,359]).T; z=w.z[yi,xi]; g=(z>.6)&(z<260); P=v.unproject(p[g],z[g].astype(float),fc.degs(w.cam)); U=u[g]; r=None
        for fov in np.geomspace(cam[5]*.7,cam[5]*1.4,17):
            try: h=fc.pnp(P,U,fov)
            except Exception as e: h=None
            if h is None: continue
            c,n=h
            if r is None or n>r[1]: r=(c,n)
        print(q,rd,'matches',g.sum(),'best',None if r is None else (np.round(r[0],2).tolist(),r[1]),flush=True)
        if r is None: break
        cam=r[0]
        if best is None or r[1]>best[1]: best=r
    if best:
        out[q]=[float(t) for t in best[0]]; w=eng.shot('n',best[0],'overcast'); cv2.imwrite(S+'compsci/sv_%s.jpg'%q.replace(':','_'),np.hstack([img0,w.rgb,cv2.addWeighted(img0,.5,w.rgb,.5,0)]))
eng.close(); F=S+'compsci/cams.json'; D=json.load(open(F)) if os.path.exists(F) else {}; D.update(out); json.dump(D,open(F,'w')); print(json.dumps(out))
