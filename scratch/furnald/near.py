import numpy as np,math,re
from scipy.optimize import least_squares
exec(open('recam.py').read().split("def pts(o)")[0])
src=open('ba2.py').read()
W14=[]  # E1 windows of 1914 as in ba2
ctr={1:-154.54,2:-151.66,3:-149.78,4:-146.90}
P=[];U=[]
for c,(a,b,cc,d) in {1:((740,815),(730,805),(752,828),(748,822)),2:((933,1010),(926,1007),(946,1021),(940,1018)),3:((1065,1142),(1062,1140),(1070,1146),(1066,1144)),4:((1262,1340),(1262,1340),(1267,1342),(1264,1341))}.items():
    for (l,r),v,z in ((a,245,51.6),(b,379,49.59),(cc,62,54.53),(d,181,52.62)):
        for q,s in ((l,-.565),(r,.565)): P.append((-99.05,ctr[c]+s,z)); U.append((q/4,v/4))
for c,(a,b) in {1:(695,782),2:(907,990),3:(1042,1130)}.items():
    for q,s in ((a,-.565),(b,.565)): P+= [(-98.87,ctr[c]+s,45.27),(-98.87,ctr[c]+s,43.72)]; U+=[(q/4,674/4),(q/4,785/4)]
P=np.array(P);U=np.array(U)
def res(c,wn=3.):
    r=((pj(c,P)[0]-U)*.35).ravel().tolist()
    q,_=pj(c,np.array([(-94.11,-145.92,41.99)])); r+=list((q[0]-(349.5,228))*wn)
    for y,z,row,px in ((-145.9,40.70,360,408),(-145.9,40.70,340,396.5),(-146.41,40.55,350,362),(-146.41,40.55,300,345)):
        xs=np.linspace(-95,-82,400); I,d=pj(c,np.c_[xs,np.full(400,y),np.full(400,z)]); ok=d>.5; k=np.argsort(I[ok,1]); r.append((np.interp(row,I[ok,1][k],I[ok,0][k])-px)*wn)
    r.append(c[5]*3); return np.array(r)
c0=[-80.63,-146.6,42.1,181.6,8,0]
for w in (0.01,3.):
    s=least_squares(lambda c:res(c,w),c0,loss='soft_l1',x_scale=[.1,.1,.1,.5,.5,.5]); r=s.fun; print(w,np.round(s.x,3),'win med',round(float(np.median(np.abs(res(s.x,w)[:len(P)*2])/.35)),2),'near',np.round(res(s.x,1)[len(P)*2:],1))
