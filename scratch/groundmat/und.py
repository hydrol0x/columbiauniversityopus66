import cv2,numpy as np,math,sys
W,H=640,360;FOV,K1,K2=55.5,-.08,.01;f=H/2/math.tan(math.radians(FOV)/2)
def und(s,S=1):
    im=cv2.imread(f'/tmp/claude-0/s/948675706019/scratchpad/all/f_{s//2+1:04d}.jpg');y,x=np.mgrid[0:H*S,0:W*S].astype(np.float32);x=(x+.5)/S;y=(y+.5)/S;p=np.stack([(x-W/2)/f,(y-H/2)/f],-1);r=(p**2).sum(-1,keepdims=True);q=p*(1+K1*r+K2*r*r)*f
    return cv2.remap(im,(q[...,0]+W/2-.5).astype(np.float32),(q[...,1]+H/2-.5).astype(np.float32),cv2.INTER_CUBIC)
if __name__=='__main__':
    for s in map(int,sys.argv[1:]):
        im=und(s,3)
        for k in range(0,640,40): cv2.line(im,(k*3,0),(k*3,1080),(0,255,255) if k%200==0 else (90,90,90),1);cv2.putText(im,str(k),(k*3+2,12),0,.4,(0,255,255),1)
        for k in range(0,360,40): cv2.line(im,(0,k*3),(1920,k*3),(90,90,90),1);cv2.putText(im,str(k),(2,k*3+12),0,.4,(0,255,255),1)
        cv2.imwrite(f'u{s}.jpg',im)
