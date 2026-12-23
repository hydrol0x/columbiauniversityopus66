# wall.py OUT VIEW VARIANT... : the hung wall square on, film | variants
import sys,cv2,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/glass2'); a=sys.argv[1:]; sys.argv=[sys.argv[0]]
import stat_ as T
o,q=a[:2]; T.pm=28; r=[T.rect(T.F.film(*T.F.view(q)),q,3840)]
for v in a[2:]:
    f,s=q.split(':'); im=cv2.imread(T.S+v+f'/{f}_{int(s):04d}.png'); r.append(T.rect(im,q,1920))
cv2.imwrite(o,np.hstack([np.hstack([i,np.zeros((i.shape[0],6,3),np.uint8)]) for i in r]),[1,92])
