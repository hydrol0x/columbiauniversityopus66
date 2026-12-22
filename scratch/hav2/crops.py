# several cut-outs in one go: crops.py OUTDIR KIND,NAME,VIEW,U,V,W[,H] ...   (video_match, morningside)
import sys,os; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/hav2'); import f2,film as F,cv2,numpy as np
C={}; e=None
def shot(f,s,w,h,tex=2048,frames=14):
    global e
    k=(f,s)
    if k not in C: F.size(w,h); e=e or F.v.Engine('/tmp/crops%d'%os.getpid(),tex=512 if os.environ.get('T') else tex,frames=int(os.environ.get('FR',frames))); C[k]=e.shot('s',F.cam(f,s),F.preset(f,s))
    return C[k]
F.shot=shot; O=sys.argv[1]; os.makedirs(O,exist_ok=True)
for a in sys.argv[2:]:
    p=a.split(','); k=p.pop(0); p[0]=O+'/'+p[0]+'.jpg'
    try: F.main([k,*p])
    except BaseException as x: print('!',a,repr(x)[:200])
if e: e.close()
