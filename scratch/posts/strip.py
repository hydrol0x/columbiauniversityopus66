# strip.py OUT ppm x0 y0 x1 y1 [x0 y0 x1 y1 ...]: aerial strips stacked, contrast stretched
import sys,cv2,subprocess,numpy as np
o,p=sys.argv[1],sys.argv[2]; a=sys.argv[3:]; R=[]
for i in range(0,len(a),4):
    subprocess.run(['python3','oc.py',o]+a[i:i+4]+[p],cwd='/tmp/claude-0/s/948675706019/scratchpad',stdout=subprocess.DEVNULL); q=cv2.imread(o); g=cv2.GaussianBlur(q.astype(np.float32),(0,0),3*float(p)); q=np.clip(110+(q-g)*1.5,0,255).astype(np.uint8); cv2.putText(q,'x%s y%s..%s'%(a[i],a[i+1],a[i+3]),(60,24),0,.6,(0,255,255),1)
    x0,y0,x1,y1=map(float,a[i:i+4])
    for x in range(int(np.ceil(x0/2)*2),int(x1)+1,2): cv2.line(q,(int((x-x0)*float(p)),q.shape[0]-8),(int((x-x0)*float(p)),q.shape[0]),(0,255,0),1)
    for y in range(int(np.ceil(y0/2)*2),int(y1)+1,2): cv2.line(q,(0,int((y1-y)*float(p))),(8,int((y1-y)*float(p))),(0,255,0),1)
    R.append(q)
v='v' if R[0].shape[1]>R[0].shape[0] else 'h'
if v=='v': W=max(r.shape[1] for r in R); I=np.vstack([cv2.copyMakeBorder(r,0,5,0,W-r.shape[1],0) for r in R])
else: H=max(r.shape[0] for r in R); I=np.hstack([cv2.copyMakeBorder(r,0,H-r.shape[0],0,5,0) for r in R])
cv2.imwrite(o,I,[1,92]); print(I.shape)
