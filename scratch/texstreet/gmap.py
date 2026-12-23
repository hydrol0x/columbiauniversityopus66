"""gmap.py OUT x0 y0 x1 y1 ppm name[,name] : plan of ground kinds"""
import struct,numpy as np,cv2,sys
d=open('/home/user/columbiauniversityopus66/assets/world/ground.bin','rb').read(); p=0; G={}
n=struct.unpack_from('<i',d,p)[0]; p+=4
for k in range(n):
    q=d[p]; nm=d[p+1:p+1+q].decode(); p+=1+q; t=struct.unpack_from('<i',d,p)[0]; p+=4; G[nm]=np.frombuffer(d,np.float32,t*9,p).reshape(-1,3,3); p+=t*36
if __name__=='__main__':
    x0,y0,x1,y1,m=map(float,sys.argv[2:7]); im=np.full((int((y1-y0)*m),int((x1-x0)*m),3),40,np.uint8); C={'road':(70,60,60),'sidewalk':(150,150,150),'brick':(60,60,170),'hex':(140,110,90),'concrete':(0,220,255),'panel':(220,220,220),'yard':(120,200,120),'plaza':(200,80,200),'flagstone':(255,120,0),'granite':(200,160,160),'limestone':(160,220,250),'lawn':(40,140,40),'ivy':(30,100,30),'gravel':(0,120,255),'pinkgranite':(180,120,255),'palestone':(190,230,240),'bluestone':(255,60,60),'courtbrick':(30,30,220),'curb':(255,255,255)}
    for nm,a in G.items():
        if nm in('crosswalk','paint','median','parkgrass','water') : continue
        for t in a:
            q=((t[:,:2]-[x0,y0])*m); 
            if q.max(0).min()<0 or q[:,0].min()>im.shape[1] or q[:,1].min()>im.shape[0]: continue
            q[:,1]=im.shape[0]-q[:,1]; cv2.fillConvexPoly(im,np.round(q).astype(np.int32),C.get(nm,(0,0,0)))
    for x in range(int(x0//20*20),int(x1),20): cv2.putText(im,str(x),(int((x-x0)*m),12),0,.35,(255,255,255),1); cv2.line(im,(int((x-x0)*m),0),(int((x-x0)*m),im.shape[0]),(90,90,90),1)
    for y in range(int(y0//20*20),int(y1),20): cv2.putText(im,str(y),(2,int(im.shape[0]-(y-y0)*m)-2),0,.35,(255,255,255),1); cv2.line(im,(0,int(im.shape[0]-(y-y0)*m)),(im.shape[1],int(im.shape[0]-(y-y0)*m)),(90,90,90),1)
    cv2.imwrite(sys.argv[1],im)
    a=G['concrete'].mean(1); 
    c={}
    for x,y,z in a: c.setdefault((int(x//10*10),int(y//10*10)),0); c[(int(x//10*10),int(y//10*10))]+=1
    print(sorted(c.items()))
