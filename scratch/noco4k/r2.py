import g,cv2,numpy as np
R,G,B,Y,C,M=g.R,g.G,g.B,g.Y,g.C,g.M
for n,q,U,V in (('v.jpg','drone2:110',1800,250),('v2.jpg','drone2:108',1900,300),('v3.jpg','drone2:112',1900,300)):
    p=g.v.project(np.array([[-117.9,139.63,105.4],[-98,139.63,105.4],[-117.9,199,105.4]]),g.cam(q)); print(q,np.round(p[0]),p[1])
    c=p[0][0] if p[1][0]>0 else np.array([U,V])
    L=[]
    for z,col in ((104.49,R),(105.39,Y),(105.8,G)): L+=[((-117.9,139.63,z),(-117.9,186.3,z),col,'%.2f'%z),((-117.9,139.63,z),(-98,139.63,z),col,'')]
    for x,y,z,col in ((-116.4,141.0,107.55,C),(-116.3,142.4,109.05,M)): L+=[((x,y,z),(x,185.9,z),col,'%.2f'%z),((x,y,z),(-101.3,y,z),col,''),((x,y,105.1),(x,y,z),col,'')]
    g.lines(n,q,c[0]+300,c[1],2000,1000,L,1)
