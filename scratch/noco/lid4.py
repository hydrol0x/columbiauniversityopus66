import numpy as np,cv2
p=np.load('pts.npy'); x,y,z=p[:,0],p[:,1],p[:,2]
def fac(m,u,d,u0,u1,d0,d1,out,flip=False,z0=36,z1=107,s=14):
    W,H=int((u1-u0)*s),int((z1-z0)*s); im=np.zeros((H,W,3),np.uint8); c=cv2.applyColorMap((np.clip((d[m]-d0)/(d1-d0),0,1)*255).astype(np.uint8).reshape(-1,1),cv2.COLORMAP_TURBO).reshape(-1,3)
    U=((u1-u[m]) if flip else (u[m]-u0))*s; V=(z1-z[m])*s
    for a,b,q in zip(U.astype(int),V.astype(int),c): cv2.circle(im,(int(a),int(b)),1,q.tolist(),-1)
    for g in range(int(np.ceil(z0/5))*5,int(z1)+1,5): cv2.putText(im,str(g),(0,int((z1-g)*s)),0,.4,(255,255,255),1); cv2.line(im,(0,int((z1-g)*s)),(W,int((z1-g)*s)),(90,90,90),1)
    for g in range(int(np.ceil(u0/5))*5,int(u1)+1,5): q=int(((u1-g) if flip else (g-u0))*s); cv2.putText(im,str(g),(q,10),0,.4,(255,255,255),1); cv2.line(im,(q,0),(q,H),(90,90,90),1)
    cv2.imwrite(out,im)
fac((x>-98.7)&(x<-96.5),y,x,138,200,-98.6,-96.8,'le.png')
fac((x<-117.2)&(x>-119),y,-x,138,201,117.3,118.4,'lw.png',True)
fac((y>198.4)&(y<200.3)&(x>-119)&(x<-97),x,y,-119,-96,198.6,200,'ln.png',True)
fac((y<140.0)&(y>138.2)&(x>-119)&(x<-96),x,-y,-119,-96,-140,-138.4,'ls.png')
a,b=cv2.imread('ln.png'),cv2.imread('ls.png'); cv2.imwrite('lns.png',cv2.hconcat([a,b]))
