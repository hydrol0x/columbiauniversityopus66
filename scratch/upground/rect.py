# rect.py OUT ppm size sec,U,V ... : ground patches square on (green ticks 1 m)
import sys; from hs import *
ppm=float(sys.argv[2]); M=float(sys.argv[3]); o=[]; n=int(ppm*M)
for a in sys.argv[4:]:
    s,U,V=a.split(','); x,y,z,c=foot(int(s),float(U),float(V)); g=(np.arange(n)-n/2)/ppm; X,Y=np.meshgrid(x+g,y-g); D=np.stack([X-c[0],Y-c[1],np.full_like(X,z-c[2])],-1)@v.basis(c[3],c[4],c[6]).T
    p=cv2.remap(und(img(int(s))),(1920+D[...,0]/D[...,2]*v.focal(c[5])).astype(np.float32),(1080+D[...,1]/D[...,2]*v.focal(c[5])).astype(np.float32),cv2.INTER_CUBIC)
    for k in range(int(M)+1): t=int(n/2+(k-int(M/2))*ppm); cv2.line(p,(t,0),(t,14),(0,255,0),2); cv2.line(p,(0,t),(14,t),(0,255,0),2)
    cv2.putText(p,'%s  h %.2f'%(s,c[2]-z),(20,34),0,.8,(0,255,255),2); o.append(p)
while len(o)%3: o.append(o[-1]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[i:i+3]) for i in range(0,len(o),3)]),[1,90])
