import numpy as np,cv2
p=np.load('pts.npy'); x,y,z=p[:,0],p[:,1],p[:,2]
def fac(m,u,d,u0,u1,d0,d1,flip,z0,z1,s):
    W,H=int((u1-u0)*s),int((z1-z0)*s); im=np.zeros((H+30,W,3),np.uint8); q=np.clip((d[m]-d0)/(d1-d0),0,1); o=np.argsort(-d[m]); c=cv2.applyColorMap((q*255).astype(np.uint8).reshape(-1,1),cv2.COLORMAP_TURBO).reshape(-1,3)
    U=((u1-u[m]) if flip else (u[m]-u0))*s; V=(z1-z[m])*s
    for g in range(int(np.ceil(z0)),int(z1)+1): cv2.line(im,(0,int((z1-g)*s)),(W,int((z1-g)*s)),(70,70,70),1); cv2.putText(im,str(g),(0,int((z1-g)*s)),0,.4,(255,255,255),1)
    for g in range(int(np.ceil(u0/5))*5,int(u1)+1,5): k=int(((u1-g) if flip else (g-u0))*s); cv2.putText(im,str(g),(k,10),0,.4,(255,255,255),1); cv2.line(im,(k,0),(k,H),(70,70,70),1)
    for k in o: cv2.circle(im,(int(U[k]),int(V[k])),2,c[k].tolist(),-1)
    for k in range(11): cv2.rectangle(im,(k*60,H+4),(k*60+55,H+28),cv2.applyColorMap(np.uint8([[int(k*25.5)]]),cv2.COLORMAP_TURBO)[0,0].tolist(),-1); cv2.putText(im,'%.1f'%(d0+(d1-d0)*k/10),(k*60+4,H+20),0,.45,(255,255,255),1)
    return im
# depth = distance inside the face plane, metres (negative = proud)
cv2.imwrite('bw.png',fac((x>-119.3)&(x<-110)&(y>138)&(y<201)&(z>35.8)&(z<62),y,x+118.0,138,201,-1.2,4,True,35.5,62,24))
cv2.imwrite('bn.png',fac((y>192)&(y<201.2)&(x>-120)&(x<-96)&(z>35.8)&(z<62),x,199.5-y,-120,-95,-1.2,4,True,35.5,62,30))
cv2.imwrite('be.png',fac((x>-105)&(x<-95.5)&(y>138)&(y<186)&(z>45.8)&(z<62),y,-97.2-x,138,186,-1.2,6,False,45.5,62,30))
