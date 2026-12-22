import cv2,sys,numpy as np
V='/mnt/user-data/uploads/628b29af-b16c-4952-9b55-f7d5546a920e/columbiatour.mp4'
S='/tmp/claude-0/s/948675706019/scratchpad/'
c=cv2.VideoCapture(V); a,b=float(sys.argv[1]),float(sys.argv[2]); fps=29.97
n0=int(a*fps); c.set(cv2.CAP_PROP_POS_FRAMES,n0); F={}
n=n0
while n<=int(b*fps):
    ok,im=c.read()
    if not ok: break
    F[n]=im; n+=1
print(c.get(cv2.CAP_PROP_POS_MSEC),n)
sm={k:cv2.resize(v,(160,90),interpolation=cv2.INTER_AREA).astype(np.float32) for k,v in F.items()}
for s in range(int(np.ceil(a/2)*2),int(b)+1,2):
    im=cv2.imread(S+'all/f_%04d.jpg'%(s//2+1)); g=cv2.resize(im,(160,90),interpolation=cv2.INTER_AREA).astype(np.float32)
    d=sorted((np.abs(g-v).mean(),k) for k,v in sm.items())[:2]; print(s,[(round(float(e),2),k,round(k/fps,2)) for e,k in d])
