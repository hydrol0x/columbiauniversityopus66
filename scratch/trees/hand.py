import cv2,numpy as np,sys
a=cv2.imread(sys.argv[1]).astype(float); lin=lambda c:(c/255.)**2.2
def m(r,c,b): x0,x1,y0,y1=b; return np.median(a[r*360+y0:r*360+y1,c*640+x0:c*640+x1].reshape(-1,3),0)[::-1]
T=[('46 big',0,0,(200,245,140,280),(202,235,217,275),(270,330,100,118),(243,343,92,112)),
('46 small',0,0,(440,450,133,217),(433,448,125,233),(270,330,100,118),(243,343,92,112)),
('928 mid',2,2,(322,333,140,273),(322,336,215,273),(258,275,215,248),(218,235,223,248)),
('928 left',2,2,(55,73,207,286),(53,70,215,290),(258,275,215,248),(218,235,223,248)),
('1402 right',3,2,(540,556,197,330),(533,553,263,338),(467,500,263,290),(480,520,240,290)),
('1402 left',3,2,(4,40,80,163),(35,93,163,280),(467,500,263,290),(480,520,240,290)),
('1510',4,0,(293,305,170,303),(289,305,170,328),(17,50,120,153),(60,90,110,140))]
Q=[]
for n,r,c,ft,rt,fs,rs in T:
    A,B,C,D=m(r,c,ft),m(r,c+1,rt),m(r,c,fs),m(r,c+1,rs); q=(lin(A)/lin(C))/(lin(B)/lin(D)); Q.append(q); print('%-11s trunk film %s render %s | stone film %s render %s | needed factor %s'%(n,A.astype(int),B.astype(int),C.astype(int),D.astype(int),q.round(2)))
print('median factor',np.median(Q,0).round(2),'geometric mean',np.exp(np.log(Q).mean(0)).round(2))
