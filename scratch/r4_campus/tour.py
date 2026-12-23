"""tour.py OUTDIR STEP [SEC...]: film above ours (video_match engine), 1280x720 pairs in OUTDIR plus sheets of 12. Scores go to OUTDIR/score.txt"""
import sys,os; __import__('importlib.util') and (__import__('importlib').util.find_spec('onnxruntime') or sys.path.append('/tmp/claude-0/s/948675706019/scratchpad/r4_campus/stub')); sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F,cv2,numpy as np
v=F.v; FILM=os.environ.get('FILM','tour'); out=sys.argv[1]; step=int(sys.argv[2]); os.makedirs(out,exist_ok=True); P=F.poses(FILM); ks=[k for k in sorted(map(int,P)) if FILM=='tour' or 'drone' in FILM or (-240<P[str(k)][0]<125 and -270<P[str(k)][1]<205)]; 
if len(sys.argv)>3: sel=[int(a) for a in sys.argv[3:]]
else:
    sel=[]; 
    for k in ks:
        if not sel or k-sel[-1]>=step: sel.append(k)
F.lens(FILM); F.size(1280,720); e=v.Engine('/tmp/r4c%d'%os.getpid(),tex=1024,frames=8); row=[]; T=[]
for s in sel:
    s=str(s)
    if s not in P: print('no pose',s); continue
    u=cv2.resize(F.film(FILM,s),(1280,720),interpolation=cv2.INTER_AREA); F.size(1280,720); r=e.shot('s',P[s],F.preset(FILM,s)).rgb
    h=lambda i:cv2.resize(i,(640,360),interpolation=cv2.INTER_AREA); F.size(640,360); c,g,_,_=v.score(h(u),h(r)); F.size(1280,720); T.append((s,c,g)); p=np.vstack([u,r]); cv2.imwrite(f'{out}/{int(s):04d}.jpg',p,[1,90]); q=cv2.resize(p,(480,540),interpolation=cv2.INTER_AREA); cv2.putText(q,f'{s} {c:.0f} {g:.2f}',(6,20),0,.6,(0,0,0),4); cv2.putText(q,f'{s} {c:.0f} {g:.2f}',(6,20),0,.6,(0,255,255),1); row.append(q)
e.close(); open(f'{out}/score.txt','w').write(''.join('%s %.2f %.3f\n'%t for t in T)+'mean %.2f %.3f\n'%(np.mean([t[1] for t in T]),np.mean([t[2] for t in T]))); print('mean',len(T),np.mean([t[1] for t in T]),np.mean([t[2] for t in T]))
for k in range(0,len(row),12):
    q=row[k:k+12]; q+= [np.zeros_like(q[0])]*(-len(q)%4); cv2.imwrite(f'{out}/sheet_{k//12:02d}.jpg',np.vstack([np.hstack(q[i:i+4]) for i in range(0,len(q),4)]),[1,90])
