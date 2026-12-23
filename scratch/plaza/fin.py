# fin.py NAME BEFOREDIR AFTERDIR VIEW x y w h : film | before | after at the same crop
import cv2,sys,numpy as np
O='/tmp/claude-0/s/948675706019/scratchpad/plaza/'; n,b,a,v=sys.argv[1:5]; x,y,w,h=map(int,sys.argv[5:9]); v=v.replace(':','_'); s=1000/w; R=[]
for d,l in (('film','film'),(b,'before'),(a,'after')):
    p=cv2.resize(cv2.imread(O+d+'/'+v+'.jpg')[y:y+h,x:x+w],None,fx=s,fy=s,interpolation=cv2.INTER_AREA); cv2.putText(p,l+' '+v,(8,26),0,.8,(0,0,0),4); cv2.putText(p,l+' '+v,(8,26),0,.8,(0,255,255),2); R.append(p)
cv2.imwrite(O+'final_'+n+'.jpg',np.hstack(R),[1,90])
