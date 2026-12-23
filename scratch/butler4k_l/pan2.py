import sys,cv2,numpy as np; sys.path.insert(0,'.'); import orth as O
BX=lambda k:(lambda a:-a if k<0 else a)(3.798*abs(k) if abs(k)<2 else 7.506+3.616*(abs(k)-2)); XC=-.37; rows=[]
for k in (5,4,3,2,-2,-3,-4,-5,-6,-7):
    x=XC+BX(k); r=[]; acc=0; ref=None
    for f in ('A','B','C'):
        i=O.ortho(f,-211.45,x-1.4,x+1.4,49.9,50.75,230); g=cv2.cvtColor(i,6).astype(np.float32)
        if ref is None: ref=g; acc=g.copy(); continue
        (dx,dy),_=cv2.phaseCorrelate(cv2.createHanningWindow(g.shape[::-1],5)*0+ref,g); 
        if abs(dx)<40 and abs(dy)<25: g=cv2.warpAffine(g,np.float32([[1,0,-dx],[0,1,-dy]]),g.shape[::-1],borderMode=1)
        acc+=g
    a=np.clip(acc/3,0,255).astype(np.uint8); a=cv2.createCLAHE(4,(4,2)).apply(a); a=cv2.addWeighted(a,2.2,cv2.GaussianBlur(a,(0,0),7),-1.2,0); cv2.putText(a,str(k),(4,20),0,.6,255,2); rows.append(a)
h=min(a.shape[0] for a in rows); w=min(a.shape[1] for a in rows); rows=[a[:h,:w] for a in rows]; cv2.imwrite(sys.argv[1],np.hstack([np.vstack(rows[:5]),np.vstack(rows[5:])])); print(h,w)
