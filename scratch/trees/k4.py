"""k4.py OUTDIR [K]: our render of the 4K crops, one engine for all; writes OUTDIR/<name>.png (ours) and film/<name>.png"""
import sys,os; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F, cv2, json
T='/tmp/claude-0/s/948675706019/scratchpad/trees/k4/'; o=T+sys.argv[1]; os.makedirs(o,exist_ok=True); os.makedirs(T+'film',exist_ok=True)
V=[('276','tour:276',2450,450,1500),('288','tour:288',1500,500,1500),('46','tour:46',1300,700,1500),('336','tour:336',2700,1000,1500),('434','tour:434',2700,500,1700),('36','tour:36',700,700,1500),('216','tour:216',700,900,1400),('334','tour:334',900,900,1400),('420','tour:420',700,700,1500),('350','tour:350',500,900,1500),('370','tour:370',1100,900,1500),('438','tour:438',2600,500,1500)]
if len(sys.argv)>2: V=[q for q in V if q[0] in sys.argv[2].split(',')]
e=None
for n,q,U,W,w in V:
    f,s=F.view(q)
    if s not in F.poses(f): print(q,'no pose'); continue
    h=w*3//4; x=min(max(0,U-w//2),3840-w); y=min(max(0,W-h//2),2160-h); u=F.film(f,s)[y:y+h,x:x+w]; cv2.imwrite(T+f'film/{n}.png',u)
    e=e or F.v.Engine('/tmp/k4%d'%os.getpid(),tex=2048,frames=16); r=e.shot('s',F.cam(f,s),F.preset(f,s)); cv2.imwrite(f'{o}/{n}.png',r.rgb[y:y+h,x:x+w]); print(n,F.preset(f,s),flush=True)
e.close()
