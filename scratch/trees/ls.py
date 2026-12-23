"""ls.py OUT.jpg DIRS(film,b0,n1) NAMES... [w=960] [crop=x,y,w,h]: rows of pictures"""
import sys,cv2,numpy as np
T='/tmp/claude-0/s/948675706019/scratchpad/trees/lf/'; a=sys.argv[1:]; W=960; C=None
for q in list(a):
    if q.startswith('w='): W=int(q[2:]); a.remove(q)
    if q.startswith('crop='): C=[int(x) for x in q[5:].split(',')]; a.remove(q)
R=[]
for n in a[2:]:
    r=[]
    for d in a[1].split(','):
        i=cv2.imread(T+d+'/'+n+'.jpg')
        if i is None: continue
        if C: i=i[C[1]:C[1]+C[3],C[0]:C[0]+C[2]]
        r.append(cv2.resize(i,(W,int(W*i.shape[0]/i.shape[1])),interpolation=cv2.INTER_AREA if i.shape[1]>W else cv2.INTER_CUBIC))
    R.append(np.hstack(r))
m=max(r.shape[1] for r in R); cv2.imwrite(a[0],np.vstack([np.pad(r,((0,0),(0,m-r.shape[1]),(0,0))) for r in R]),[1,90])
