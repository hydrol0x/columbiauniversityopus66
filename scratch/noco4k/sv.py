import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/noco4k')
from solve import *
XW,XE,XG,XL,YS,YN,YG,XC,GE,Z0,GH,ZT,ZR,T0,TH=-117.9,-98.0,-97.37,-98.2,139.63,199.51,138.73,-104.97,172.76,53.28,5.68,104.49,105.39,59.32,2.84
pe=1.645; c0=GE-YG-20*pe
def Y(k): return YG if k==0 else YG+c0+pe*(k-1)
q=[]; X=XG+.075
rowsL={8:40,7:150,6:265,5:378,4:490,3:603,2:718,1:833,0:950}; rowsR={9:12,8:115,7:217,6:320}
for r,y in rowsL.items(): q.append(((X,Y(0),T0+TH*r),(208,y),1))
for r,y in rowsR.items(): q.append(((X,Y(21),T0+TH*r),(1532,y),1))
xs=[209,263,330,397,465,531,599,666,731,796,860,924,987,1049,1110,1172,1232,1293,1354,1414,1474,1532]
for k,x in enumerate(xs):
    yy=150+(217-150)*(x-209)/(1532-209); q.append(((X,Y(k),T0+TH*7),(x,yy),.6))
P=[a for a,_,_ in q]; uv=[(420+b[0]/2,b[1]/2) for _,b,_ in q]
if __name__=='__main__':
    c,r=solve(P,uv,[-35,115,48.6,150,10,45,0],2000,1125,w=[a for *_,a in q]); print('plaza',np.round(c,3),'rms',np.sqrt((r**2).mean()),r.max())
    json.dump(list(map(float,c)),open('/tmp/claude-0/s/948675706019/scratchpad/noco4k/cam_plaza.json','w'))
    PV=[YS,147.25,153.78,160.44,167.0]; Q=[]
    A=lambda x,y:(60+x/3,120+y/3); B=lambda x,y:(160+x/3.4,660+y/3.4)
    for r,y in ((8,522),(7,803),(6,1083),(5,1358),(4,1642)): Q.append(((XW,YS,Z0+GH*r),A({8:1212,7:1232,6:1235,5:1240,4:1243}[r],y)))
    for r,y in ((3,335),(2,650),(1,970),(0,1300)): Q.append(((XW,YS,Z0+GH*r),B({3:1080,2:1082,1:1084,0:1080}[r],y)))
    for k,x,y in ((1,868,800),(2,548,805),(3,228,812)): Q.append(((XW,PV[k],Z0+GH*7),A(x,y)))
    for k,x,y in ((1,672,650),(2,305,660)): Q.append(((XW,PV[k],Z0+GH*2),B(x,y)))
    for k,x,y in ((1,860,520),(2,540,522)): Q.append(((XW,PV[k],Z0+GH*8),A(x,y)))
    PS=[XW,-110.89,-104.82]
    Q.append(((PS[1],YS,Z0+GH*7),A(1343,850)))
    Q.append(((PS[1],YS,Z0+GH*8),A(1337,590)))
    Q.append(((XG,YG,99.1+.26),A(1562,680))); Q.append(((XC,YG,99.36),A(1440,640)))
    c,r=solve([a for a,_ in Q],[b for _,b in Q],[-160,130,82,30,0,45,0],2000,1125); print('corner',np.round(c,3),'rms',np.sqrt((r**2).mean()),np.round(r,1))
    json.dump(list(map(float,c)),open('/tmp/claude-0/s/948675706019/scratchpad/noco4k/cam_corner.json','w'))
