from ov import *
def L(z,d,col,x0=-117.8,x1=-55.04): return (col,[(x0,-88.85-d,z),(x1,-88.85-d,z)])
def Vv(x,d,z0,z1,col): return (col,[(x,-88.85-d,z0),(x,-88.85-d,z1)])
R,G,B,Y=(60,60,255),(60,255,60),(255,120,60),(0,255,255)
ln=[]
for d,c in ((0,G),(.6,Y),(1.0,R)): ln+= [L(46.06,d,c),L(48.1,d,c)]
for off in (2.4,7.17,11.95):
    for s in (-1,1): ln.append(Vv(-86.42+s*off,.7,48.1,58.6,B))
cv2.imwrite('o46.jpg',ov(46,4,(300,0,640,200),ln)); cv2.imwrite('o2152.jpg',ov(2152,4,(280,0,640,230),ln)); cv2.imwrite('o2120.jpg',ov(2120,4,(200,0,600,330),ln))
