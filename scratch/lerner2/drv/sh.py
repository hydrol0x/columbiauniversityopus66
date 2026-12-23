# sh.py OUT.jpg WIDTH DIR[,DIR2] VIEW ... : local sheet film | dir1 | dir2 (names without film: only ours)
import sys,cv2,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F
w=int(sys.argv[2]); D=sys.argv[3].split(','); R=[]
for q in sys.argv[4:]:
    I=[]
    if ':' in q: f,s=F.view(q); I.append(F.film(f,s)); n='%s_%04d'%(f,int(s))
    else: n=q
    for d in D: I.append(cv2.imread('%s/%s.jpg'%(d,n)))
    I=[cv2.resize(i,(w,w*9//16),interpolation=3) if i is not None else np.zeros((w*9//16,w,3),np.uint8) for i in I]; cv2.putText(I[0],q,(8,26),0,.9,(0,255,255),2); R.append(np.hstack(I))
m=max(r.shape[1] for r in R); cv2.imwrite(sys.argv[1],np.vstack([np.pad(r,((0,0),(0,m-r.shape[1]),(0,0))) for r in R]),[1,88])
