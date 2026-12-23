# g.py OUT VIEW [U V W H [scale]]  undistorted film with a pixel grid of the 3840x2160 picture
import sys; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import numpy as np,cv2; pass
from film import *
def pic(q):
    f,s=q.split(':'); s=str(int(s)//2*2); lens(f); return film(f,s)
if __name__=='__main__':
    o,q=sys.argv[1:3]; i=pic(q); a=[float(t) for t in sys.argv[3:]]; U,V,w,h=(a+[1920,1080,3840,2160][len(a):])[:4]; sc=a[4] if len(a)>4 else 1900/w; x0,y0=int(U-w/2),int(V-h/2); M=cv2.getRotationMatrix2D((0,0),0,1)
    p=np.zeros((int(h),int(w),3),np.uint8); xa,ya,xb,yb=max(0,x0),max(0,y0),min(3840,int(x0+w)),min(2160,int(y0+h)); p[ya-y0:yb-y0,xa-x0:xb-x0]=i[ya:yb,xa:xb]; p=cv2.resize(p,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC if sc>1 else cv2.INTER_AREA)
    st=100 if w>1500 else 50 if w>700 else 20
    for g in range(int(np.ceil(x0/st)*st),int(x0+w),st): c=int((g-x0)*sc); cv2.line(p,(c,0),(c,p.shape[0]),(0,255,255) if g%(st*5)==0 else (120,160,160),1); cv2.putText(p,str(g),(c+2,12),0,.42,(0,255,0),1)
    for g in range(int(np.ceil(y0/st)*st),int(y0+h),st): c=int((g-y0)*sc); cv2.line(p,(0,c),(p.shape[1],c),(0,255,255) if g%(st*5)==0 else (120,160,160),1); cv2.putText(p,str(g),(2,c-2),0,.42,(0,255,0),1)
    cv2.imwrite(o,p,[1,92])
