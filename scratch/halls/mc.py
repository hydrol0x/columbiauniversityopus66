"""mc.py OUTDIR SPEC...: many film|ours crops and flats with one engine. SPEC = name=film:sec,U,V,W[,H]  or  name=F:film:sec,U,V,M[,mm]  or P:film:sec (whole picture 1920x1080 above/below)"""
import sys,os,numpy as np,cv2
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F, video_match as v
import json
MP=json.load(open('/tmp/claude-0/s/948675706019/scratchpad/halls/mypose.json')); _p=F.poses
F.poses=lambda f:{**_p(f),**(MP if f=='tour' else {})}
D=sys.argv[1]; os.makedirs(D,exist_ok=True); e=None; cache={}
def eng(): return v.Engine('/tmp/mc%d'%os.getpid(),tex=int(os.environ.get('TEX','2048')),frames=int(os.environ.get('FR','14')))
def shot(f,s):
    global e
    if (f,s) in cache: return cache[f,s]
    F.size(3840,2160); F.lens(f); e=e or eng(); r=e.shot('s',F.cam(f,s),F.preset(f,s)); cache.clear(); cache[f,s]=r; return r
class R: pass
def fshot(f,s,w,h,*a): return shot(f,s)
F.shot=fshot
for q in sorted(sys.argv[2:],key=lambda t:t.split('=')[1].replace('F:','').replace('P:','').split(',')[0]):
    n,t=q.split('='); o=f'{D}/{n}.jpg'
    try:
        if t.startswith('F:'): a=t[2:].split(','); F.flat(o,a[0],float(a[1]),float(a[2]),float(a[3]),*(float(x) for x in a[4:5])); continue
        whole=t.startswith('P:'); a=(t[2:] if whole else t).split(','); f,s=F.view(a[0]); u=F.film(f,s); r=shot(f,s).rgb
        if whole: p=np.vstack([cv2.resize(i,(1920,1080),interpolation=cv2.INTER_AREA) for i in (u,r)])
        else:
            U,V,w=[int(float(x)) for x in a[1:4]]; h=int(float(a[4])) if len(a)>4 else w*3//4; x=min(max(0,U-w//2),3840-w); y=min(max(0,V-h//2),max(0,2160-h)); k=960/w if w<=1900 else 1; p=[cv2.resize(i[y:y+h,x:x+w],None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC) for i in (u,r)]; p=np.hstack(p) if w<=1900 else np.vstack(p)
        cv2.putText(p,t,(8,26),0,.7,(0,0,0),4); cv2.putText(p,t,(8,26),0,.7,(0,255,255),1); cv2.imwrite(o,p,[1,92])
    except SystemExit as x: print(n,x)
if e: e.close()
print(len(sys.argv)-2,'done')
