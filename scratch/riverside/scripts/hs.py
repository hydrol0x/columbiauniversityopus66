import numpy as np,cv2
Z=np.load('raw/dem05.npy');D=np.load('raw/dsm05.npy')
def shade(Z,x0,y0,x1,y1,s=1.6,cont=2,g=50):
    i0,i1=int((y0+720)*2),int((y1+720)*2);j0,j1=int((x0+660)*2),int((x1+660)*2)
    z=np.nan_to_num(Z[i0:i1,j0:j1],nan=0.)[::-1];gy,gx=np.gradient(z,.5);n=1/np.sqrt(1+gx*gx+gy*gy);h=np.clip((-gx*-.55+ -(-gy)*-.0+ .0)*n*.6+n*.75+(gy*.4)*n*.5,0,1)
    I=(h*235).astype(np.uint8);I=cv2.resize(I,None,fx=s,fy=s,interpolation=cv2.INTER_LINEAR);z2=cv2.resize(z,None,fx=s,fy=s)
    I=cv2.cvtColor(I,cv2.COLOR_GRAY2BGR);q=np.floor(z2/cont);e=(q[1:,1:]!=q[:-1,1:])|(q[1:,1:]!=q[1:,:-1]);I[1:,1:][e]=(I[1:,1:][e]*.5+np.array([60,120,0])*.5).astype(np.uint8)
    for x in range(int(np.ceil(x0/g)*g),int(x1),g): cv2.line(I,(int((x-x0)*2*s),0),(int((x-x0)*2*s),I.shape[0]),(0,200,255),1);cv2.putText(I,str(x),(int((x-x0)*2*s)+2,12),0,.42,(0,0,255),1)
    for y in range(int(np.ceil(y0/g)*g),int(y1),g): cv2.line(I,(0,int((y1-y)*2*s)),(I.shape[1],int((y1-y)*2*s)),(255,200,0),1);cv2.putText(I,str(y),(2,int((y1-y)*2*s)-3),0,.42,(255,0,0),1)
    # spot heights
    for y in range(int(np.ceil(y0/25)*25),int(y1),25):
        for x in range(int(np.ceil(x0/20)*20),int(x1),20):
            v=Z[int((y+720)*2),int((x+660)*2)]
            if v==v and v>1: cv2.putText(I,f'{v:.1f}',(int((x-x0)*2*s)+2,int((y1-y)*2*s)+10),0,.32,(0,0,160),1)
    return I
if __name__=='__main__':
    for i,(a,b) in enumerate([(-700,-350),(-350,0),(0,350),(350,700)]): cv2.imwrite(f'tmp/h{i}.jpg',shade(Z,-660,a,-290,b),[1,90])
