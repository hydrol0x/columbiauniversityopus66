# farc.py DIR...: brick pattern contrast in the far windows, per size band (pixels), film and ours
import cv2,numpy as np,sys; S='/tmp/claude-0/s/948675706019/scratchpad/texbrick/'
W=[('tour_1058',(1430,1250,150,70),(1440,1250,130,60),'Philosophy'),('tour_1058',(1190,1240,70,150),(1190,1240,70,150),'Philosophy L'),('kid_1060',(620,780,90,120),(660,790,90,110),'dorm sun'),('drone2_0332',(290,470,200,240),(300,470,200,240),'Schapiro'),('tour_0900',(2700,1440,130,180),(2700,1440,130,180),'porch'),('tour_0334',(3470,1140,100,90),(3480,1180,90,100),'NWC')]
def st(i,w):
    x,y,a,b=w; p=(i[y:y+b,x:x+a]/255.)**2.2; L=p@np.array([.07,.72,.21]); m=cv2.GaussianBlur(L,(0,0),12); r=[]
    for s0,s1 in ((.0,1.),(1.,2.),(2.,4.),(4.,8.)): A=cv2.GaussianBlur(L,(0,0),s0) if s0 else L; r.append(((A-cv2.GaussianBlur(L,(0,0),s1))/m).std()*100)
    c=np.median(p.reshape(-1,3),0); d=(L/m-1); return r,c[::-1],np.percentile(d,[5,95])*100
for n,a,b,t in W:
    f=cv2.imread(f'{S}g0/{n}_film.jpg').astype(float); r,c,q=st(f,a); print(f'{t:13} film  ',' '.join('%5.1f'%v for v in r),' p5/95 %4.0f %4.0f'%tuple(q),' r/g %.2f b/g %.2f'%(c[0]/c[1],c[2]/c[1]))
    for d in sys.argv[1:]: r,c,q=st(cv2.imread(f'{S}{d}/{n}.jpg').astype(float),b); print(f'{"":13} {d:6}',' '.join('%5.1f'%v for v in r),' p5/95 %4.0f %4.0f'%tuple(q),' r/g %.2f b/g %.2f'%(c[0]/c[1],c[2]/c[1]))
