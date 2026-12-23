import sys; sys.argv=['x']; exec(open('south.py').read().split("if __name__=='__main__'")[0])
import cv2
img=cv2.imread('ph/3c18690u.tif',0).astype(np.float32)
for t0,t1 in ((13.6,13.0),(11.2,10.5),(6.8,6.2),(2.5,1.9),(31.1,30.1),(26.2,25.2),(20.0,19.2),(15.2,14.2)):
    Z=np.arange(60.2,67.0,.02); A=np.linspace(XM-t0,XM-t1,20); uv=P(c,np.array([[a,S['ys'],z] for z in Z for a in A])).astype(np.float32); I=cv2.remap(img,uv[:,0].reshape(len(Z),-1),uv[:,1].reshape(len(Z),-1),cv2.INTER_CUBIC).mean(1); 
    b=cv2.GaussianBlur(I.reshape(-1,1),(1,71),0).ravel(); d=I-b; k=[i for i in range(3,len(Z)-3) if d[i]==d[i-3:i+4].min() and d[i]<-2.5]; print(t0,t1,np.round(Z[k],2).tolist(), 'diff',np.round(np.diff(Z[k]),2).tolist())
