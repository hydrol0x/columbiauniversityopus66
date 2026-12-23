# phot.py OUT_PREFIX PRESETS(comma) [plaza corner]   renders at the owner's two photographs; uses video_match and build/morningside
import sys,os,json,cv2,numpy as np
D='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,D); a=sys.argv[1:]; sys.argv=sys.argv[:1]
import film as F; v=F.v; v.R=os.getcwd(); F.size(2000,1125); C=json.load(open(D+'noco4k/phcams.json'))
EE={}
import shutil,glob      # on the rented machine: take away the copies of the owner's photographs that earlier runs of mine sent there (my folder only)
G=D+'noco4k/'
for f in glob.glob(G+'*_pair.jpg')+[G+x for x in ('v.jpg','v2.jpg','v3.jpg','v4.jpg','v5.jpg')]:
    if os.path.exists(f): os.remove(f)
if os.path.isdir(G+'up'): shutil.rmtree(G+'up')
print('photo copies left:',os.path.exists(G+'up'),len(glob.glob(G+'*_pair.jpg')))
def eng(n):
    os.environ['NEARM']='48' if n=='corner' else '.15'
    if n not in EE: EE[n]=v.Engine('/tmp/phot%d'%os.getpid()+n,tex=1024,frames=12)
    return EE[n]

for n in (a[2:] or ['plaza','corner']):
    e=eng(n)
    for q in a[1].split(','): r=e.shot('s'+n,C[n],q).rgb; cv2.imwrite(f'{a[0]}_{n}_{q}.jpg',r,[1,94])
for e in EE.values(): e.close()
