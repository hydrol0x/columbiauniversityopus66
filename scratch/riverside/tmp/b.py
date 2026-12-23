import sys;sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/riverside/scripts')
from ov import *
A=np.load('riverside/raw/pts.npy',mmap_mode='r');H=np.load('riverside/raw/hag.npy')
def low(x0,y0,x1,y1,ppm=16,res=.2):
    m=(A[:,0]>x0)&(A[:,0]<x1)&(A[:,1]>y0)&(A[:,1]<y1)&(A[:,3]!=7);a=np.array(A[m]);h=H[m]
    w,hh=int((x1-x0)/res),int((y1-y0)/res)
    j=((a[:,0]-x0)/res).astype(int).clip(0,w-1);i=((y1-a[:,1])/res).astype(int).clip(0,hh-1)
    I=np.zeros((hh,w,3),np.float32)
    def ras(lo,hi):
        R=np.zeros((hh,w),np.float32);k=(h>lo)&(h<=hi);np.add.at(R,(i[k],j[k]),1);return R
    I[...,1]=np.clip(ras(.3,1.15)*110,0,255)   # benches green
    I[...,2]=np.clip(ras(1.4,3.4)*90,0,255)      # posts/trunks red
    I[...,0]=np.clip(ras(3.6,5.2)*60,0,255)       # lamp heads blue
    I=cv2.resize(I,(int((x1-x0)*ppm),int((y1-y0)*ppm)),interpolation=cv2.INTER_NEAREST).astype(np.uint8)
    return I
if __name__=='__main__':
    x0,y0,x1,y1,ppm=map(float,sys.argv[1:6]);I=low(x0,y0,x1,y1,ppm)
    v=V(x0,y0,x1,y1,ppm,10,I)
    for n,c in (('sidewalk',(255,160,60)),('retaining',(0,255,255)),('roadbed',(120,120,255))):
        for g,p in layer(n):
            if g.intersects(box(x0,y0,x1,y1)): v.line(g,c)
    v.save(sys.argv[6])
