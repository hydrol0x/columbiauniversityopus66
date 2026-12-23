# raw.py OUT WIDTH COLS SEC,U,V,W[,H] ... film only cut-outs in one sheet
import sys,cv2,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); a=sys.argv[1:]; sys.argv=['film.py','raw']
import film as f
W=int(a[1]); c=int(a[2]); w=W//c; L=[]
for q in a[3:]:
    t=q.split(','); F,s=t[0].split(':') if ':' in t[0] else ('tour',t[0]); s=str(int(s)//2*2); f.lens(F); U,V,ww=[int(x) for x in t[1:4]]; h=int(t[4]) if len(t)>4 else ww*3//4; u=f.film(F,s); x=min(max(0,U-ww//2),3840-ww); y=min(max(0,V-h//2),2160-h); p=cv2.resize(u[y:y+h,x:x+ww],(w,h*w//ww),interpolation=cv2.INTER_AREA if ww>w else cv2.INTER_CUBIC); cv2.putText(p,q,(6,20),0,.6,(0,0,0),4); cv2.putText(p,q,(6,20),0,.6,(0,255,255),1); L.append(p)
R=[]
for i in range(0,len(L),c):
    r=L[i:i+c]; h=max(q.shape[0] for q in r); r=[cv2.copyMakeBorder(q,0,h-q.shape[0],0,0,0) for q in r]
    while len(r)<c: r.append(np.zeros_like(r[0]))
    R.append(np.hstack(r))
cv2.imwrite(a[0],np.vstack(R),[1,90])
