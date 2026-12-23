import cv2,sys,numpy as np,os
V='/mnt/user-data/uploads/628b29af-b16c-4952-9b55-f7d5546a920e/columbiatour.mp4'
out,a,b,step=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4])   # label seconds
os.makedirs(out,exist_ok=True); fps=29.97; n0=int((a+1)*fps); n1=int((b+1)*fps); c=cv2.VideoCapture(V); c.set(cv2.CAP_PROP_POS_FRAMES,n0)
key={int((s+1)*fps):s for s in range(int(a),int(b)+1,2) if s%2==0}; buf=[]; n=n0
def flush():
    if not buf: return
    k=[x for x in buf if x[0] in key]; x=k[0] if k else max(buf,key=lambda q:q[2]); cv2.imwrite(f'{out}/n{x[0]:06d}.png',x[1])
while n<=n1:
    ok,im=c.read()
    if not ok: break
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); buf.append((n,im,cv2.Laplacian(g,cv2.CV_32F).var())); n+=1
    if len(buf)==step: flush(); buf=[]
flush(); print(len(os.listdir(out)))
