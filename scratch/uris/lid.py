import numpy as np, cv2
S='/tmp/claude-0/s/948675706019/scratchpad/'
A=np.load(S+'uppercampus/pts.npy',mmap_mode='r'); m=(A[:,0]>-55)&(A[:,0]<55)&(A[:,1]>30)&(A[:,1]<165); P=np.array(A[m]); np.save('p.npy',P); print(P.shape)
def pr(n,x0,x1,y0,y1,z0=0,z1=200):
    m=(P[:,0]>x0)&(P[:,0]<x1)&(P[:,1]>y0)&(P[:,1]<y1)&(P[:,2]>z0)&(P[:,2]<z1); q=P[m]; h,e=np.histogram(q[:,2],np.arange(45,95,.1)); o=np.argsort(-h)[:8]; print(n,m.sum(),' '.join('%.1f:%d'%(e[i],h[i]) for i in sorted(o) if h[i]>2),'max %.2f'%(q[:,2].max() if m.sum() else 0))
pr('S block S parapet',-23,23,69.3,70.6,55); pr('S block W parapet',-25,-23.6,71,75,55); pr('E parapet',23.5,25,71,75,55); pr('S roof',-12,12,72,75,55)
pr('W ph',-20,-17,77,82,55); pr('E ph',17,20,77,82,55)
pr('W wing roof',-33,-26,80,115,55); pr('W wing edge',-35.3,-33.8,80,115,55); pr('E wing roof',26,34,80,115,55); pr('E wing edge',34.3,35.8,80,115,55)
pr('tower front parapet',-22,22,84.2,85.4,55); pr('tower roof',-22,22,87,89,55); pr('tower back edge',-22,22,102.3,103.6,55); pr('tower W edge',-25.2,-24.2,87,101,55); pr('E edge',24.6,25.6,87,101,55)
pr('cooling W',-19,-14,94,100,55); pr('cooling 2',-12,-4,94,100,55); pr('centre',-2.5,3,95,102,55); pr('cool3',5,12,94,100,55); pr('cool4',14.5,19,94,100,55); pr('frame S',-19,19,89.6,90.6,55); pr('frame N',-19,19,101.5,102.6,55)
pr('N link',-19,19,105,115,50); pr('N link edge',-19,19,115.3,116.5,50); pr('N low',-23,23,118,122.5,50); pr('ring roof',-15,15,130,145,50); pr('NW core',-24,-21,101,104,50)
def img(ch,out,x0,x1,y0,y1,ppm,z0,z1):
    m=(P[:,0]>x0)&(P[:,0]<x1)&(P[:,1]>y0)&(P[:,1]<y1)&(P[:,2]>z0)&(P[:,2]<z1); q=P[m]; w,h=int((x1-x0)*ppm),int((y1-y0)*ppm); I=np.zeros((h,w),np.float32); o=np.argsort(q[:,2]); q=q[o]; I[((y1-q[:,1])*ppm).astype(int).clip(0,h-1),((q[:,0]-x0)*ppm).astype(int).clip(0,w-1)]=(q[:,2]-z0)/(z1-z0)*235+20; I=cv2.dilate(I,np.ones((2,2)));C=cv2.applyColorMap(I.astype(np.uint8),cv2.COLORMAP_TURBO); C[I==0]=0
    for g in range(int(np.ceil(x0/5))*5,int(x1)+1,5): cv2.line(C,(int((g-x0)*ppm),0),(int((g-x0)*ppm),h),(90,90,90),1); cv2.putText(C,str(g),(int((g-x0)*ppm)+2,10),0,.4,(255,255,255),1)
    for g in range(int(np.ceil(y0/5))*5,int(y1)+1,5): cv2.line(C,(0,int((y1-g)*ppm)),(w,int((y1-g)*ppm)),(90,90,90),1); cv2.putText(C,str(g),(2,int((y1-g)*ppm)-2),0,.4,(255,255,255),1)
    cv2.imwrite(out,C)
img(2,'lz.jpg',-45,45,60,155,14,45,92)
