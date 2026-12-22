import sys;sys.path.insert(0,'riverside/scripts')
from ov import *
A=np.load('riverside/raw/pts.npy',mmap_mode='r');H=np.load('riverside/raw/hag.npy',mmap_mode='r');Pt=[]
for a in range(0,len(A),4000000):
    q=np.array(A[a:a+4000000]);h=np.array(H[a:a+4000000]);m=(q[:,0]>-520)&(q[:,0]<-335)&(h>.27)&(h<1.05)&(q[:,3]!=7);Pt.append(np.c_[q[m][:,:2],h[m]])
Pt=np.concatenate(Pt);np.save('riverside/raw/seat.npy',Pt.astype(np.float32));out=[]
for b in[(-484,-138,-464,-98),(-484,-98,-464,-58),(-360,-320,-385+45,-280),(-365,-60,-345,-20)]:
    v=V(*b,22,5);u=V(*b,22,5);m=(Pt[:,0]>b[0])&(Pt[:,0]<b[2])&(Pt[:,1]>b[1])&(Pt[:,1]<b[3])
    for x,y,h in Pt[m]: u.pt(x,y,(0,255,255) if h<.6 else (0,128,255),2)
    v.save('riverside/tmp/_1.png');u.save('riverside/tmp/_2.png');out+=[cv2.imread('riverside/tmp/_1.png'),cv2.imread('riverside/tmp/_2.png')]
h=min(o.shape[0] for o in out);cv2.imwrite('riverside/tmp/a.jpg',np.hstack([o[:h] for o in out]))
