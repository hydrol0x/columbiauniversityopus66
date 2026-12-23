import cv2,sys,numpy as np,os
S='/tmp/claude-0/s/948675706019/scratchpad/'; F=os.environ.get('FULL',S+'full/')
# pair.py OUT SEC x0 y0 x1 y1 [SEC ...]
a=sys.argv[2:]; R=[]
for k in range(0,len(a),5):
    s=int(a[k]); x0,y0,x1,y1=map(int,a[k+1:k+5]); i=cv2.imread(F+f'{s:04d}.png'); r=[]
    f=640/ (x1-x0); f=min(f,460/(y1-y0))
    for j in (0,640): c=i[y0:y1,x0+j:x1+j]; r.append(cv2.resize(c,None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC))
    t=np.hstack(r); cv2.putText(t,str(s),(6,20),0,.6,(0,255,255),2); R.append(t)
w=max(t.shape[1] for t in R); R=[np.pad(t,((0,4),(0,w-t.shape[1]),(0,0))) for t in R]; cv2.imwrite(sys.argv[1],np.vstack(R),[1,93])
