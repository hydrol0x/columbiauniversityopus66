# crp.py OUT n:x0,y0,x1,y1 ... : photo over ours, same crop, from the last pairs render
import sys,json,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; J=json.load(open(S+'ownphotos/list.json')); R=[]
for a in sys.argv[2:]:
    n,b=a.split(':'); b=list(map(float,b.split(',')))
    for m in (cv2.imread(S+'ownphotos/img/'+J[int(n)][1]),cv2.imread(S+'seasons/cam/p%s.jpg'%n)):
        h,w=m.shape[:2]; H=w*9/16; o=(h-H)/2 if h<w else 0; o=min(o,0) if h<H else 0
        c=m[int(h*b[1]/100):int(h*b[3]/100),int(w*b[0]/100):int(w*b[2]/100)]; R.append(cv2.resize(c,(1500,int(c.shape[0]*1500/c.shape[1])),interpolation=cv2.INTER_AREA if c.shape[1]>1500 else cv2.INTER_CUBIC))
cv2.imwrite(sys.argv[1],np.vstack(R))
