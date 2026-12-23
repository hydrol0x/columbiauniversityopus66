import sys,pickle,cv2; from ln import *
def oc(t,c,x0,y0,x1,y1,ppm,z):
    i=cv2.imread(f'/tmp/claude-0/s/948675706019/scratchpad/refvid/tour/f_{t//2+1:04d}.jpg'); W=int((x1-x0)*ppm); H=int((y1-y0)*ppm); X,Y=np.meshgrid(x0+(np.arange(W)+.5)/ppm,y1-(np.arange(H)+.5)/ppm); q=np.stack([X,Y,X*0+z],-1); u=P(c,q); B=np.array(v.basis(c[3],c[4],c[5])); dep=((q-np.array(c[:3]))@B.T)[...,2]; u[dep<.2]=-9; o=cv2.remap(i,u[...,0].astype(np.float32),u[...,1].astype(np.float32),cv2.INTER_LINEAR)
    for x in range(int(x0)+1,int(x1)+1): cv2.line(o,(int((x-x0)*ppm),0),(int((x-x0)*ppm),6),(0,255,255),1); cv2.putText(o,str(x),(int((x-x0)*ppm)+2,16),0,.4,(0,255,255),1)
    for y in range(int(y0)+1,int(y1)+1): cv2.line(o,(0,int((y1-y)*ppm)),(6,int((y1-y)*ppm)),(0,255,255),1); cv2.putText(o,str(y),(8,int((y1-y)*ppm)+4),0,.4,(0,255,255),1)
    return o
if __name__=='__main__':
    a=pickle.load(open('c880.pkl','rb')); b=pickle.load(open('c884.pkl','rb'))
    cv2.imwrite('o.jpg',np.vstack([oc(880,a,55,11,73,17,75,46.19),oc(880,a,55,11,73,17,75,45.9),oc(884,b,55,11,73,17,75,46.19)]))
