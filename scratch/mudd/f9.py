import sys,json,os,math,numpy as np; sys.path.insert(0,'tools'); import video_match as V
from scipy.optimize import least_squares
f=V.focal(55.5); mx=lambda k:74.67+3.357*(k-10.5)
L=[((195.38,46.2),(940,478),(1536,770)),((198.2,47.30),(897,480),(846,863))]
LED=((196.0,50.2),(935,437),(1345,20))
# upper windows: sill 51.45 bottoms etc  (far edge corners): (x,z,u,v)
W=[]
def res(p,lines,pts):
    c=[42.0+p[0],p[1],p[2],p[3],p[4],55.5,p[5]]; r=[]
    for (y,z),A,B in lines:
        A=np.array(A)/2.4;B=np.array(B)/2.4; n=np.array([A[1]-B[1],B[0]-A[0]]); n/=np.linalg.norm(n)
        q,_=V.project(np.array([[c[0]+4,y,z],[c[0]+25,y,z]]),c); r+=((q-A)@n).tolist()
    if pts: q,_=V.project(np.array([[a,b,d] for a,b,d,_,_ in pts],float),c); r+=(q-np.array([[u/2.4,v/2.4] for *_,u,v in pts])).ravel().tolist()
    r+=[(c[2]-47.85)*3,p[5]*.3]
    return np.array(r)
pts=[(112.28,195.38,46.2,940,478)]
for led in (0,1):
    s=least_squares(res,[0,198,47.8,10,2.2,0],args=(L+([LED] if led else []),pts),loss='soft_l1',f_scale=2); c=[42.0+s.x[0],s.x[1],s.x[2],s.x[3],s.x[4],55.5,s.x[5]]; print(led,np.round(c,2),np.round(s.fun,1))
    def hit(u,v,y):
        d=np.array([(u/2.4-320)/f,(v/2.4-180)/f,1])@V.basis(c[3],c[4],c[6]); t=(y-c[1])/d[1]; p=np.array(c[:3])+d*t; return round(p[0],2),round(p[2],2)
    for n,u,v,y in [('wide far bot',1340,632,195.38),('wide near bot',1470,688,195.38),('wide near top glass',1455,180,195.2),('panel near',1455,60,195.2),('transom far',1345,350,195.2),('door far bot',1187,592,195.38),('door near bot',1230,610,195.38),('door transom',1190,397,195.3),('door head',1190,310,195.3),('w4 far bot',1113,545,195.38),('w4 near',1135,557,195.38),('w5 far',1070,520,195.38),('w5 near',1080,530,195.38),('lamp',1187,263,195.5),('ledge at 1345',1345,20,195.38),('ledge',1050,320,195.38),('uw sill A far',1100,215,195.38),('uw A near',1118,195,195.38),('uw B far',1175,125,195.38),('uw B near',1213,95,195.38),('floodlamp',1455,250,195.7)]: print(n,hit(u,v,y),end=' | ')
    print()
print([round(mx(k),2) for k in range(8)])
