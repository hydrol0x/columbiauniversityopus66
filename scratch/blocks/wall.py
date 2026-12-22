# wall.py OUT VIEW ax,ay bx,by z0 z1 MM [DIR]: film (above) and our render from DIR (below) seen square on to the wall a->b (left->right as seen), metre grid
import sys,os,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path[:0]=[S,os.getcwd()+'/tools']
import film as F, video_match as v
o,q=sys.argv[1:3]; a=np.array(list(map(float,sys.argv[3].split(',')))); b=np.array(list(map(float,sys.argv[4].split(',')))); z0,z1,mm=map(float,sys.argv[5:8])
f,s=F.view(q); c=F.cam(f,s); I=[F.film(f,s)]; F.size(3840,2160)
if len(sys.argv)>8: I.append(cv2.imread(f"{sys.argv[8]}/{q.replace(':','_')}.jpg"))
L=np.linalg.norm(b-a); W,H=int(L*1000/mm),int((z1-z0)*1000/mm); X,Y=np.meshgrid(np.arange(W)/W,np.arange(H)*mm/1000); P=np.stack([a[0]+(b[0]-a[0])*X,a[1]+(b[1]-a[1])*X,z1-Y],-1).reshape(-1,3); uv,z=v.project(P,c); m=(uv.reshape(H,W,2)-.5).astype(np.float32); O=[]
for i in I:
    g=cv2.remap(i,m[...,0],m[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
    for k in range(int(L)+1): x=int(k*1000/mm); cv2.line(g,(x,0),(x,30 if k%5==0 else 14),(0,255,255),2); (k%5==0) and cv2.putText(g,str(k),(x+4,28),0,.7,(0,255,255),2)
    for k in range(int(np.ceil(z0)),int(z1)+1): y=int((z1-k)*1000/mm); cv2.line(g,(0,y),(34 if k%5==0 else 14,y),(0,255,255),2); (k%5==0) and cv2.putText(g,str(k),(36,y+8),0,.7,(0,255,255),2)
    O.append(g)
cv2.imwrite(o,np.vstack(O),[1,92]); print(o,O[0].shape,'px/m',round(v.focal(c[5])/np.linalg.norm(P.mean(0)-np.array(c[:3]))))
