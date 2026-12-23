from ov import *
XB,XG,YG,NP=-69.75,-99.30,-196.30,17; pw=(XB-XG)/NP
rail=lambda k,x:41.05+2.72*k+.055*(x+84)
c=poses('tour')['1986']; print(c)
x=XB-15*pw
for k in range(5):
    for d in(-.95,0): print(k,d,round(rail(k,x)+d,2),proj('tour','1986',(x,YG,rail(k,x)+d))[0].round())
# film column A
for y in (1313,1015,598,437,188,95): print(y, on('tour','1986',1000+745*1.4947,y*1.4947,1,YG))
