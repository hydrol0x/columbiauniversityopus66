import cv2,numpy as np,sys,subprocess
O='/tmp/claude-0/s/948675706019/scratchpad/plaza/'
def go(view,ax,v,a0,a1,z0,z1,ppm,d=''):
    subprocess.run(['python3',O+'rect.py',O+'zz.jpg',view,ax,str(v),str(a0),str(a1),str(z0),str(z1),str(ppm)]+([d] if d else [])); im=cv2.imread(O+'zz.jpg').astype(float).mean(2); im=im[:, im.shape[1]//4:3*im.shape[1]//4]; p=im.mean(1); s=np.convolve(p,np.ones(41)/41,'same'); q=p-s
    m=[i for i in range(3,len(q)-3) if q[i]==q[i-3:i+4].min() and q[i]<-3]; z=[round(z1-i/ppm,2) for i in m]; print(view,v,d,z,'steps',[round(z[i]-z[i+1],2) for i in range(len(z)-1)])
for d in ('','p2'):
    go('tour:194','x',-55.33,-73.0,-71.7,49,68,60,d); go('tour:194','x',-55.33,-88.3,-86.9,49,68,60,d)
    go('tour:22','y',-88.58,-117.6,-116.3,48,69,60,d); go('tour:22','x',-118,-87.3,-88.4,48,69,60,d); go('drone2:202','y',-71.45,-117.6,-116.3,47.5,67,60,d)
