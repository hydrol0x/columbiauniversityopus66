import cv2,numpy as np,math,sys
S='/tmp/claude-0/s/948675706019/scratchpad'
W,H=640,360; F=H/2/math.tan(math.radians(55.5)/2); K1,K2=-.08,.01
def und(sec,x0=0,y0=0,x1=640,y1=360,z=3,grid=20,out=None):
    im=cv2.imread(f'{S}/all/f_%04d.jpg'%(sec//2+1)); w=int((x1-x0)*z); h=int((y1-y0)*z)
    y,x=np.mgrid[0:h,0:w].astype(np.float64); p=np.stack([(x/z+x0-W/2)/F,(y/z+y0-H/2)/F],-1); r2=(p**2).sum(-1,keepdims=True); q=p*(1+K1*r2+K2*r2*r2)*F
    r=cv2.remap(im,(q[...,0]+W/2-.5).astype(np.float32),(q[...,1]+H/2-.5).astype(np.float32),cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_CONSTANT)
    r=cv2.convertScaleAbs(r,alpha=1.25,beta=8)
    if grid:
        for g in range(math.ceil(x0/grid)*grid,x1,grid): X=int((g-x0)*z); cv2.line(r,(X,0),(X,h),(0,200,255) if g%100==0 else (120,120,120),1); cv2.putText(r,str(g),(X+2,10),0,.38,(0,255,255),1)
        for g in range(math.ceil(y0/grid)*grid,y1,grid): Y=int((g-y0)*z); cv2.line(r,(0,Y),(w,Y),(0,200,255) if g%100==0 else (120,120,120),1); cv2.putText(r,str(g),(2,Y-2),0,.38,(0,255,255),1)
    cv2.imwrite(out or f'{S}/furnald/u/{sec}.jpg',r,[1,92])
if __name__=='__main__':
    a=sys.argv; v=list(map(float,a[1:])); und(int(v[0]),*(map(int,v[1:5]) if len(v)>4 else ()),**({'z':v[5]} if len(v)>5 else {}))
