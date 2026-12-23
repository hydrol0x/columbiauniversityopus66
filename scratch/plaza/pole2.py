import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/plaza'); import tr, numpy as np, film as F, video_match as v
def cam(view):
    f,s=F.view(view); F.size(3840,2160); c=F.cam(f,s); B=v.basis(c[3],c[4],c[6]); fo=v.focal(c[5])
    pr=lambda p:(lambda d:np.array([v.W/2+fo*d[0]/d[2],v.H/2+fo*d[1]/d[2]]))((np.asarray(p,float)-np.array(c[:3]))@np.linalg.inv(B))
    return c,pr
c,pr=cam('tour:286'); X=(41.5,-46.4); print('cam',np.round(c[:3],2),'azimuth of camera from pole',np.degrees(np.arctan2(c[1]-X[1],c[0]-X[0])))
for a,h in ((.901,.985),(.901,.49),(.843,1.22),(1.47,.44)):
    R=a/np.cos(np.pi/8); print(a,h,[np.round(pr((X[0]+R*np.cos(t),X[1]+R*np.sin(t),46.37+h))).astype(int).tolist() for t in np.radians(np.arange(112.5,290,45))])
from scipy.optimize import least_squares
c,pr=cam('feb21:344'); x,y,th=-41.5,-46.29,-.028; T=np.array([[1180,1555],[1377,1575],[1712,1562],[1930,1542]],float)
def cor(a,h,th=th): R=a/np.cos(np.pi/8); return np.array([pr((x+R*np.cos(th+t),y+R*np.sin(th+t),46.37+h)) for t in np.radians([-67.5,-22.5,22.5,67.5])])
s=least_squares(lambda p:(cor(*p)-T).ravel(),[1.45,.4]); print('bench a h',s.x,np.round(s.fun.reshape(4,2),1).tolist())
D=np.array([[1310+75/3,1300+690/3],[1310+420/3,1300+715/3]]); 
for h in (.49,.45,.42,.40,.38,.36): print(h,np.round(cor(.901,h)).tolist())
print('die bottom seen',D.tolist())
def face(px):  # point on the east face of the die
    f,s_=F.view('feb21:344'); c=F.cam(f,s_); B=v.basis(c[3],c[4],c[6]); fo=v.focal(c[5]); d=np.array([(px[0]-v.W/2)/fo,(px[1]-v.H/2)/fo,1])@B; o=np.array(c[:3]); n=np.array([np.cos(th),np.sin(th),0]); t=(.901-np.dot(o-np.array([x,y,0]),n))/np.dot(d,n); q=o+d*t; return round(float((q[0]-x)*-np.sin(th)+(q[1]-y)*np.cos(th)),3),round(float(q[2]-46.37),3)
P=lambda u,w:(1310+u/3,1300+w/3)
for n,q in (('outer TL',(463,305)),('outer TR',(980,295)),('outer BL',(463,712)),('inner TL',(500,345)),('inner TR',(950,335)),('l1 L',(628,410)),('l1 R',(822,408)),('l2 L',(527,460)),('l2 R',(925,452)),('l3',(725,490)),('l4 L',(562,525)),('l4 R',(887,517)),('l5 L',(555,572)),('l5 R',(893,565)),('l6 L',(520,612)),('l6 R',(925,602)),('plaqueT L',(640,72)),('plaque T R',(795,70)),('plaque BL',(640,243)),('plaque mid',(715,155))): print(n,face(P(*q)))
