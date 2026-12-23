import sys,cv2,numpy as np,os
S='/tmp/claude-0/s/948675706019/scratchpad/upground/'
def g(t,half,dirs=('p0','../upground_p1')):
    for d in dirs:
        f=f'{S}{d}/tour_{int(t):04d}.jpg'
        if os.path.exists(f): i=cv2.imread(f); h=i.shape[0]//2; return i[:h] if half==0 else i[h:]
    return np.zeros((1080,1920,3),np.uint8)
o=sys.argv[1]; ts=sys.argv[2:]; mode=os.environ.get('M','film'); R=[]
if mode=='film':
    im=[cv2.resize(g(t,0),(960,540),interpolation=cv2.INTER_AREA) for t in ts]
    while len(im)%2: im.append(im[-1]*0)
    R=[np.hstack(im[k:k+2]) for k in range(0,len(im),2)]
else: R=[np.hstack([cv2.resize(g(t,k),(960,540),interpolation=cv2.INTER_AREA) for k in (0,1)]) for t in ts]
cv2.imwrite(o,np.vstack(R),[1,88])
