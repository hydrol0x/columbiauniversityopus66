import json,cv2,numpy as np,sys
S='/tmp/claude-0/s/948675706019/scratchpad/'; L=json.load(open(S+'ownphotos/list.json')); R=[]
W=int(sys.argv[2])
for i in map(int,sys.argv[3:]):
    m=cv2.imread(S+'ownphotos/img/'+L[i][1]); h,w=m.shape[:2]; m=cv2.resize(m,(W,int(h*W/w)),interpolation=cv2.INTER_AREA); H=m.shape[0]
    for k in range(1,20):
        c=(255,255,255) if k%2==0 else (140,140,140)
        cv2.line(m,(W*k//20,0),(W*k//20,H),c,1); cv2.line(m,(0,H*k//20),(W,H*k//20),c,1)
        if k%2==0: cv2.putText(m,str(k*5),(W*k//20+2,10),0,.38,(0,255,255),1); cv2.putText(m,str(k*5),(2,H*k//20-2),0,.38,(0,255,255),1)
    cv2.putText(m,str(i)+' '+L[i][0][5:10],(8,H-8),0,.7,(0,255,255),2); R.append(m)
H=max(r.shape[0] for r in R); R=[cv2.copyMakeBorder(r,0,H-r.shape[0],0,0,cv2.BORDER_CONSTANT) for r in R]
if len(R)%2: R.append(np.zeros_like(R[0]))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[k:k+2]) for k in range(0,len(R),2)]),[1,88])
