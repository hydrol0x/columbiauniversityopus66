# phot.py OUT_PREFIX PRESETS(comma) [plaza corner]   renders at the owner's two photographs; uses video_match and build/morningside
import sys,os,json,cv2,numpy as np
D='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,D); a=sys.argv[1:]; sys.argv=sys.argv[:1]
import film as F; v=F.v; v.R=os.getcwd(); F.size(2000,1125); C=json.load(open(D+'noco4k/phcams.json'))
EE={}
def eng(n):
    os.environ['NEARM']='48' if n=='corner' else '.15'
    if n not in EE: EE[n]=v.Engine('/tmp/phot%d'%os.getpid()+n,tex=1024,frames=12)
    return EE[n]

for n in (a[2:] or ['plaza','corner']):
    e=eng(n)
    p=cv2.imread(D+'noco4k/up/'+{'plaza':'noco_plaza_autumn.jpg','corner':'noco_corner_from_above.jpg'}[n])
    for q in a[1].split(','): r=e.shot('s'+n,C[n],q).rgb; cv2.imwrite(f'{a[0]}_{n}_{q}.jpg',r,[1,94]); cv2.imwrite(f'{a[0]}_{n}_{q}_pair.jpg',np.vstack([p,r]),[1,92])
for e in EE.values(): e.close()
