# (video_match) dv.py OUTDIR : relief variants of the brick shader, same cameras
import sys,os,re,subprocess,numpy as np,cv2; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v
o=sys.argv[1]; which=sys.argv[2].split(',') if len(sys.argv)>2 else None; os.makedirs(o,exist_ok=True); p=v.R+'/shaders/facade.glsl'; T=open(p).read()
V=dict(now=(1,0,0,0),d16=(1.6,0,0,0),d25=(2.5,0,0,0),units=(1,.3,.035,0),sky=(1,0,0,1),best=(1,.3,.035,1))
if which==['main']: V={'main':None}
P=F.poses('tour')['900']; Q={'porch':(P,'tour',3840,2160,(2580,1100,840,700)),'rake':([60.6,63.05,48.35,-172,-5,55.5,0],None,3840,2160,None),'face':([59.6,64.6,48.4,-90,0,55.5,0],None,1920,1080,None),'far':([60,84,48.4,-90,4,55.5,0],None,1920,1080,None),'sun':([60.6,63.05,48.35,-172,-5,55.5,0],None,1920,1080,None)}
F.lens('tour')
for k,c in V.items():
    if which and k not in which: continue
    if c: open(p,'w').write(re.sub(r'const float BK_DEPTH = .*?;','const float BK_DEPTH = %.4f, BK_BACK = %.4f, BK_TILT = %.4f, BK_SKY = %.4f;'%c,T))
    for wh in ((3840,2160),(1920,1080)):
        F.size(*wh); e=v.Engine('/tmp/dv%d'%os.getpid(),tex=2048,frames=16)
        for q,(cam,f,w,h,cr) in Q.items():
            if (w,h)!=wh: continue
            r=e.shot(q,cam,'clear' if q=='sun' else 'overcast' if f is None else F.preset('tour','900')).rgb
            if cr: r=r[cr[1]:cr[1]+cr[3],cr[0]:cr[0]+cr[2]]
            cv2.imwrite(f'{o}/{q}_{k}.png',r)
        e.close()
    print(k,flush=True)
open(p,'w').write(T)
