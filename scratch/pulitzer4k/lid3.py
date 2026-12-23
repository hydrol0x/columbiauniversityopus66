import numpy as np,cv2
from lid import sec,Q,x,y,z
A=[]
for n,s,h,a in (('A',(x>-92.3)&(x<-79.6),y,(-141,-136,57,62)),('B',(x>-92.3)&(x<-79.6),y,(-141,-136,41,49)),('C',(x>-97)&(x<-75.5),y,(-122.5,-118.5,57,62)),('D',(x>-97)&(x<-75.5),y,(-122.5,-118.5,43,49)),
  ('E',((abs(x+113.6)<1.9)|(abs(x+105.)<1.9)|(abs(x+67.7)<1.9)|(abs(x+59.1)<1.9)),y,(-122.5,-118.5,43,49)),('F',((abs(x+109.3)<1.2)|(abs(x+100.8)<1.2)|(abs(x+72)<1.2)|(abs(x+63.4)<1.2)),y,(-122.5,-118.5,43,49)),('G',(y>-135)&(y<-123),x,(-119.5,-116,43,49)),('H',(x>-117)&(x<-99),y,(-122,-119,65.5,69)),('I',(x>-117)&(x<-99),y,(-138.7,-136,65.5,69))):
    sec('rf/z.png',s,h,z,*a,mm=8); i=cv2.imread('rf/z.png'); cv2.putText(i,n,(20,40),0,1,(0,150,0),2); A.append(i)
h=max(i.shape[0] for i in A); r=[]
for g in (A[:3],A[3:6],A[6:]): 
    m=max(i.shape[0] for i in g); r.append(np.hstack([cv2.copyMakeBorder(i,0,m-i.shape[0],0,8,cv2.BORDER_CONSTANT,value=(0,0,0)) for i in g]))
w=max(i.shape[1] for i in r); cv2.imwrite('rf/secs.png',np.vstack([cv2.copyMakeBorder(i,0,8,0,w-i.shape[1],cv2.BORDER_CONSTANT) for i in r]))
