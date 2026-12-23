import numpy as np,cv2,sys
P=np.load('/tmp/claude-0/s/948675706019/scratchpad/sgrounds/pts.npy',mmap_mode='r'); m=(P[:,0]>-121)&(P[:,0]<-51)&(P[:,1]>-141)&(P[:,1]<-116); Q=np.array(P[m]); np.save('lp.npy',Q); print(Q.shape)
def sec(name,sel,h,z,h0,h1,z0,z1,mm=20):
    W,H=int((h1-h0)*1000/mm),int((z1-z0)*1000/mm); I=np.full((H,W,3),255,np.uint8); u=((h[sel]-h0)*1000/mm).astype(int); v=((z1-z[sel])*1000/mm).astype(int); ok=(u>=0)&(u<W)&(v>=0)&(v<H)
    for a,b in zip(u[ok],v[ok]): cv2.circle(I,(a,b),2,(180,60,0),-1)
    for t in np.arange(np.ceil(h0*2)/2,h1,.5): x=int((t-h0)*1000/mm); cv2.line(I,(x,0),(x,H),(225,225,225),1); cv2.putText(I,'%g'%t,(x+1,10),0,.35,(0,0,255),1)
    for t in np.arange(np.ceil(z0),z1): y=int((z1-t)*1000/mm); cv2.line(I,(0,y),(W,y),(225,225,225),1); cv2.putText(I,'%g'%t,(1,y-1),0,.35,(0,0,255),1)
    cv2.imwrite(name,I)
x,y,z=Q[:,0],Q[:,1],Q[:,2]
if __name__=="__main__": sec('rf/ln1.png',(x>-117)&(x<-99.5),y,z,-126,-117,39,72); sec('rf/ln2.png',(x>-97)&(x<-75),y,z,-126,-117,39,72); sec('rf/lw.png',(y>-135)&(y<-123),x,z,-121,-111,39,72)
if __name__=="__main__": sec('rf/ls1.png',(x>-117)&(x<-99),y,z,-141,-132,39,72); sec('rf/ls2.png',(x>-97.5)&(x<-76),y,z,-141,-132,39,72); sec('rf/le.png',(y>-135)&(y<-123),x,z,-61,-51,39,72)
if __name__=="__main__": a=[cv2.imread('rf/'+n) for n in ('ls1.png','ls2.png','le.png')]; cv2.imwrite('rf/l3s.png',np.hstack(a))
