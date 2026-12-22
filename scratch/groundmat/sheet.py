import sys,cv2,numpy as np,os
S='/tmp/claude-0/s/948675706019/scratchpad/';o=sys.argv[1];c=int(sys.argv[2]);w=int(sys.argv[3]);r=[]
for n in sys.argv[4:]:
    p=n if os.path.exists(n) else next((q for q in (S+f'groundmat/prev/{n}.jpg',S+f'prev/{n}.jpg') if os.path.exists(q)),None)
    im=cv2.imread(p) if p else None;t=np.zeros((w,w,3),np.uint8)
    if im is not None: im=cv2.resize(im,(w,round(w*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA)[:w];t[:im.shape[0]]=im
    cv2.rectangle(t,(0,0),(w,16),(0,0,0),-1);cv2.putText(t,os.path.basename(n).replace('acg_','').replace('.jpg','')[-30:],(2,12),0,.4,(0,255,255),1);r.append(t)
while len(r)%c:r.append(np.zeros((w,w,3),np.uint8))
cv2.imwrite(o,np.vstack([np.hstack(r[i:i+c]) for i in range(0,len(r),c)]),[1,88])
