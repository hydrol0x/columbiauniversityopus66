from pnp import *
f=1280/908; h=1280/960
def g(k,z,*p): c=load(k); return [tuple(round(float(q),2) for q in on(a,c,2,z)[:2]) for a in p]
print('1962 kerb corner,far', g(1962,40.35,(590*f,480*f),(400*f,508*f),(0,368*f),(350*f,352*f),(250*f,345*f)),'2nd path N edge',g(1962,40.3,(720*f,415*f),(440*f,372*f),(560*f,392*f)))
print('1960 hoops', g(1960,40.35,(0,450*h),(300*h,470*h),(332*h,500*h),(330*h,540*h)),'bins top z41.2', g(1960,41.2,(285*h,475*h),(255*h,498*h),(215*h,540*h)),'fence/rails',g(1960,40.3,(770*h,485*h),(867*h,528*h)))
print('1966 kerb',g(1966,40.2,(370*h,520*h),(0,520*h),(388*h,400*h)))
import cv2
a=cv2.imread('aerial.jpg'); k=16
c=a[int(10*k):int(60*k),int(30*k):int(75*k)]; c=cv2.resize(c,None,fx=1.6,fy=1.6)
for x in range(-105,-60,5): X=int((x+105)*k*1.6); cv2.putText(c,str(x),(X,12),0,.4,(0,0,255),1); cv2.line(c,(X,0),(X,1280),(90,90,90),1)
for y in range(-200,-149,5): Y=int((-150-y)*k*1.6); cv2.putText(c,str(y),(2,Y),0,.4,(0,0,255),1); cv2.line(c,(0,Y),(1200,Y),(90,90,90),1)
print(c.shape); cv2.imwrite('z.jpg',c)
