# rawsheet.py OUT cols cellw "sec u v w" ...: film only, in 4K, no renderer
import sys,cv2,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as F
o,c,cw=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); T=[]; D={}
F.lens('tour')
for a in sys.argv[4:]:
    s,U,V,W=a.split(); U,V,W=int(U),int(V),int(W); H=W*3//4
    if s not in D: D={s:F.film('tour',s)}
    i=D[s]; x=max(0,min(i.shape[1]-W,U-W//2)); y=max(0,min(i.shape[0]-H,V-H//2)); t=cv2.resize(i[y:y+H,x:x+W],(cw,cw*3//4),interpolation=cv2.INTER_CUBIC if cw>W else cv2.INTER_AREA); cv2.putText(t,a,(8,26),0,.7,(0,255,255),2); T.append(t)
while len(T)%c: T.append(np.zeros_like(T[0]))
cv2.imwrite(o,np.vstack([np.hstack(T[k:k+c]) for k in range(0,len(T),c)]),[1,92])
