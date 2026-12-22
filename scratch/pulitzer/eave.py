import json,math,numpy as np,cv2,sys
from cmp import basis,frame,WT
Po=json.load(open(WT+'poses_mine.json'))
def ray(sec,u,v):      # undistorted 640x360 px
    c=Po[str(sec)]; f=180/math.tan(math.radians(c[5])/2); d=np.array([(u-320)/f,(v-180)/f,1])@basis(c[3],c[4],c[6]); return np.array(c[:3]),d
def at_y(sec,u,v,y): p,d=ray(sec,u,v); t=(y-p[1])/d[1]; return p+d*t
def prof(sec,u,v0,v1):
    im=cv2.cvtColor(frame(sec,Po[str(sec)][5]),cv2.COLOR_BGR2RGB); return [(v/2,tuple(int(q) for q in im[v,int(u*2)-1:int(u*2)+2].mean(0))) for v in range(int(v0*2),int(v1*2))]
if __name__=='__main__':
    for u in (290,250,210,180): print(1800,u,[(v,c) for v,c in prof(1800,u,90,112)])
    for u in (175,300,420): print(1924,u,[(v,c) for v,c in prof(1924,u,8,50)][::1])
