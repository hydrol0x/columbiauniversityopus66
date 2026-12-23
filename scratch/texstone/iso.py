import bench as b,numpy as np,cv2
W=640; fov=2*np.degrees(np.arctan(W/2/2100.)); B=(1,2,4,8,16)
def m(Q,ss=2):
    c=b.shade(None,Q,(3.,-7.,1.7),90,0,w=W,h=360,ss=ss,fov=fov); l=np.log(np.maximum(c[...,1],0)**(1/2.2)+.01); q=[cv2.GaussianBlur(l,(0,0),a)-cv2.GaussianBlur(l,(0,0),2*a) for a in B]; return np.median([[float(t[y:y+100,x:x+100].std()) for t in q] for y in range(20,220,50) for x in range(20,500,60)],0).round(4)
print('no joints        ',m(b.wall('M_LIMESTONE',ch=0,h=12,w=40))); print('joints 62        ',m(b.wall('M_LIMESTONE',ch=62,h=12,w=40)))
P,tm,E,A,N=b.CACHE[None]; i=4
import moderngl
A0=b.layers
flat=np.zeros((b.SZ,b.SZ,4),'f2'); n=np.zeros((b.SZ,b.SZ,4),'u1')
z=np.frombuffer(N.read(),'u1').reshape(5,b.SZ,b.SZ,4); y=np.frombuffer(A.read(),'f2').reshape(5,b.SZ,b.SZ,4); print('layer 0 normal mean',z[0].mean((0,1)),'albedo std',np.log(y[0,...,1].astype('f4')+1e-4).std())
n[...]=z[0].mean((0,1)).round(); N.write(n.tobytes(),viewport=(0,0,0,b.SZ,b.SZ,1)); N.build_mipmaps(); print('flat relief      ',m(b.wall('M_LIMESTONE',ch=0,h=12,w=40)))
flat[...]=y[0].astype('f4').mean((0,1)); A.write(flat.tobytes(),viewport=(0,0,0,b.SZ,b.SZ,1)); A.build_mipmaps(); print('flat both        ',m(b.wall('M_LIMESTONE',ch=0,h=12,w=40)))
