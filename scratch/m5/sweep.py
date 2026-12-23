import sys,os,cv2,numpy as np
sys.argv=['x','','',''];exec(open('/tmp/claude-0/s/948675706019/scratchpad/m5/cmp.py').read().split('for v in views')[0])
P='/tmp/claude-0/s/948675706019/scratchpad/m5/'
import glob
V=['cwalk','lawn','paul','above']; D=P+'G'; from collections import defaultdict
ks=sorted({os.path.basename(f).split('_')[1] for f in glob.glob(P+'H/*.png')})
for m in ('rest','walk','turn'):
    T=defaultdict(list)
    for v in V:
        D=P+'G'; r=L(v+'_ref'); f=L(f'{v}_full_{m}'); T['native'].append((np.sqrt(((f-r)**2).mean()),ssim(f,r),sharp(f)))
        for k in ks:
            q=P+f'H/{v}_{k}_{m}.png'
            if os.path.exists(q): a=cv2.imread(q).astype(np.float32); T[k].append((np.sqrt(((a-r)**2).mean()),ssim(a,r),sharp(a)))
    print(m); [print(f'  {k:7s}',' '.join('%5.2f %.3f %4.2f |'%x for x in t),'mean %5.2f %.4f %4.2f'%tuple(np.mean(t,0))) for k,t in T.items()]
