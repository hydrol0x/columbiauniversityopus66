import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/lewisohn')
from cam import *
# uz.py OUT SEC x0 y0 w h scale tick : undistorted frame crop with grid in 640x360 pixel units
def uz(out,sec,x0,y0,w,h,s,t=10):
    im=undistort(frame(sec),4); im=im[int(y0*4):int((y0+h)*4),int(x0*4):int((x0+w)*4)]; im=cv2.resize(im,(int(w*s),int(h*s)),interpolation=cv2.INTER_CUBIC); im=cv2.convertScaleAbs(im,alpha=1.25,beta=8)
    for g in range(int(x0//t+1)*t,int(x0+w),t): X=int((g-x0)*s); cv2.line(im,(X,0),(X,im.shape[0]),(60,60,255) if g%(5*t)==0 else (255,170,120),1); cv2.putText(im,str(g),(X+2,10),0,.38,(0,0,255),1)
    for g in range(int(y0//t+1)*t,int(y0+h),t): Y=int((g-y0)*s); cv2.line(im,(0,Y),(im.shape[1],Y),(60,60,255) if g%(5*t)==0 else (255,170,120),1); cv2.putText(im,str(g),(1,Y+11),0,.38,(0,0,255),1)
    cv2.imwrite(out,im)
if __name__=='__main__': a=sys.argv; uz(a[1],int(a[2]),*[float(v) for v in a[3:8]],int(a[8]) if len(a)>8 else 10)
