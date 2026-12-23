import sys; sys.path.insert(0,'.'); import fx,numpy as np,cv2,json; F=fx.F; v=F.v
from scipy.optimize import least_squares
def cal(q,X,U,s=(1.5,1.5,.6,.5,.5,1.,.6)):
    f,t=F.view(q); c0=np.array(F.cam(f,t),float); X=np.array(X,float); U=np.array(U,float); s=np.array(s)
    r=lambda d:np.concatenate([(v.project(X,c0+d*s)[0]-U).ravel()/1.0,d*.6])
    o=least_squares(r,np.zeros(7)); c=c0+o.x*s; e=(v.project(X,c)[0]-U); print(q,'was',c0.round(2),'now',c.round(2)); print(e.round(1).tolist()); D=json.load(open('cams.json')); D[q]=c.tolist(); json.dump(D,open('cams.json','w'))
f=lambda x,y:(1990+x/8,1170+y/8)
# 1070: raised N corner, lower end edge, small block edge, podium S corner under the parapet, podium N top corner, ledge N end top, Mudd tower NE edge
cal('oct23:1070',[(117.95,168.05,54.82),(117.95,171.05,52.4),(117.95,173.3,49.5),(118.6,173.3,45.6),(118.7,199.1,47.15),(112.2,195.9,56.6),(118.35,173.3,46.2)],[f(447,212),f(499,700),f(534,1000),f(633,1500),f(1030,1248),f(228,60),f(578,1437)])
