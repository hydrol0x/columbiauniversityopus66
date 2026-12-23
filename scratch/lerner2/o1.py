from ov import *
XB,XG,YG,NP=-69.75,-99.30,-196.30,17; pw=(XB-XG)/NP
rail=lambda k,x:41.05+2.72*k+.055*(x+84); ztop=lambda x:52.85+.076*(x+99.3)
def lat(o):
    for i in range(NP+1): x=XB-i*pw; o.line((x,YG,38.5),(x,YG,ztop(x)),(0,0,255) if i%5 else (0,255,0),1)
    for k in range(5):
        for d in(0,-.95): o.line((XB,YG,rail(k,XB)+d),(XG,YG,rail(k,XG)+d),(255,0,255) if d else (0,200,255),1)
    o.line((XB,YG,ztop(XB)),(XG,YG,ztop(XG)),(255,255,0),1)
if __name__=='__main__':
    o=Ov('drone2',566); lat(o); o.save(S+'lerner2/o566.jpg',(1380,950,1420,1150)); o=Ov('drone2',566); o.save(S+'lerner2/o566r.jpg',(1380,950,1420,1150))
